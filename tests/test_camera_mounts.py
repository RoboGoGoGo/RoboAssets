from dataclasses import asdict, replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.cameras import CameraMount, camera_mounts
from roboassets.robots import load_robot


def test_discover_and_move():
    arm = load_robot("scara_pick_robot")
    (cam,) = camera_mounts(arm.asset)
    assert CameraMount(**asdict(cam)) == cam
    assert [m.name for m in camera_mounts(load_robot("shelf_picker_robot").asset)] == [
        "front",
        "wrist",
    ]
    assert not camera_mounts(ra.load("table"))
    assert np.allclose(cam.site_frame(arm.asset), arm.site_frames()["flange"])
    assert np.allclose(
        cam.site_frame(arm.asset, robot=arm, positions={"quill": 0.1})[2, 3],
        cam.site_frame(arm.asset)[2, 3] - 0.1,
    )
    with pytest.raises(ValueError, match="Missing"):
        camera_mounts(replace(arm.asset, sites=()))
    with pytest.raises(ValueError):
        replace(cam, up=(0, 0, 0))
    with pytest.raises(ValueError):
        replace(cam, width=-1)


def test_rigid_and_articulated_origins():
    tray = ra.Place("tray", ra.load("tray_service_robot"), (1, 2, 0), yaw=1)
    (cam,) = camera_mounts(tray.asset)
    np.testing.assert_allclose(
        (tray.root @ cam.site_frame(tray.asset))[:3, 3], tray.interaction_points()["upper_tray"]
    )
    pytest.importorskip("robographics")
    arm = load_robot("scara_pick_robot")
    base = ra.Place("arm", arm.asset, (0.2, 0.3, 1), yaw=-0.25)
    view = ra.Visuals([base], label_resolution=0)
    for q in ({"wrist": 0.2, "quill": 0.1}, {}):
        view.set_robot("arm", arm, q)
        live, local = view._members[("arm", "hand")][0]
        np.testing.assert_allclose(live, base.root @ arm.transforms(q)["wrist"] @ local)


def test_independent_sensor_inventory_and_forward_axis():
    from roboassets.sensors import LidarMount, sensor_mounts

    for name, expected in {
        "scara_pick_robot": ["wrist"],
        "tray_service_robot": ["tray", "lidar"],
        "vacuum_robot": ["lidar"],
        "clinic_courier_robot": ["lidar"],
        "parcel_delivery_robot": ["left", "right", "lidar"],
        "robot_dog": ["front", "lidar"],
        "survey_hexapod": ["front", "lidar"],
        "telepresence_robot": ["front"],
        "table": [],
    }.items():
        asset = ra.load(name)
        sensors = sensor_mounts(asset)
        assert [s.name for s in sensors] == expected
        for sensor in sensors:
            if isinstance(sensor, LidarMount):
                t = sensor.site_frame(asset)
                np.testing.assert_allclose(t[:3, 0], [0, -1, 0], atol=1e-12)
                np.testing.assert_allclose(
                    t[:3, 3], next(p.center for p in asset.parts if p.name == sensor.part)
                )
    with pytest.raises(ValueError):
        LidarMount("scanner", min_range_m=50)


def test_portable_sensor_inventory():
    from roboassets.sensors import ForceMount, ImuMount, LidarMount, TactileMount, sensor_mounts

    robot = load_robot("scara_pick_robot")
    custom = replace(
        robot.asset,
        name="custom_station",
        sensors=(
            replace(robot.asset.sensors[0], site="quill", on_link=True, outputs=("rgb",)),
            ImuMount("hand"),
            LidarMount("hand", elevations_deg=(-15, 0, 15)),
            ForceMount("left_pad"),
            TactileMount("right_pad"),
        ),
    )
    loaded = ra.ggg.loads(ra.ggg.dumps(custom))
    assert loaded == custom == ra.Asset.loads(custom.dumps())
    assert sensor_mounts(replace(loaded, name="other_station")) == custom.sensors
    assert not sensor_mounts(replace(robot.asset, sensors=()))
    assert not sensor_mounts(ra.Asset.loads(replace(robot.asset, sensors=()).dumps()))
    mount = loaded.sensors[0]
    rig = replace(robot, asset=loaded)
    a = mount.site_frame(loaded, robot=rig)
    b = mount.site_frame(loaded, robot=rig, positions={"quill": 0.1})
    np.testing.assert_allclose((b - a)[:3, 3], (0, 0, -0.1), atol=1e-10)
    with pytest.raises(ValueError, match="Duplicate"):
        replace(loaded, sensors=(mount, mount))
    with pytest.raises(ValueError, match="Missing"):
        replace(loaded, sensors=(ImuMount("absent"),))
    with pytest.raises(ValueError):
        LidarMount("hand", elevations_deg=(1, 1))


def test_unregistered_joint_tree_and_instruments():
    import json

    from roboassets.robots import Robot
    from roboassets.sensors import ImuMount

    rig = load_robot("six_axis_robot")
    model = replace(rig.asset, name="lab_arm", sensors=(ImuMount("elbow", on_link=True),))
    custom = replace(rig, asset=model)
    doc = json.loads(json.dumps(custom.description()))
    restored = Robot.from_description(ra.ggg.loads(ra.ggg.dumps(model)), doc)
    assert restored == custom
    assert restored.urdf() == custom.urdf()
    doc["sites"]["flange"]["link"] = "base"
    with pytest.raises(ValueError, match="differs"):
        Robot.from_description(model, doc)
    with pytest.raises(ValueError, match="Missing sensor link"):
        replace(rig, asset=replace(model, sensors=(ImuMount("missing", on_link=True),)))


def test_mobile_panda_observations():
    robot = load_robot("mobile_panda")
    onboard, wrist = camera_mounts(robot.asset)
    assert (onboard.name, wrist.name) == ("onboard", "wrist")
    assert camera_mounts(ra.Asset.loads(robot.asset.dumps())) == (onboard, wrist)
    for q in ({}, robot.poses["grasp"], robot.poses["lift"]):
        assert onboard.on_part and onboard.site == "mount_plate"
        pose = onboard.site_frame(robot.asset, robot=robot, positions=q)
        eye = (pose @ [*onboard.eye_m, 1])[:3]
        assert eye[2] == pytest.approx(1.4375 + q.get("torso", 0))
        assert onboard.fovy_deg == 54
        flange = wrist.site_frame(robot.asset, robot=robot, positions=q)
        contacts = robot.interaction_points(q)
        mid = np.mean([contacts["left_contact"], contacts["right_contact"]], axis=0)
        target = (flange @ [*wrist.target_m, 1])[:3]
        assert np.linalg.norm(target - mid) < 0.012


def test_studio_camera_profile():
    import json
    from pathlib import Path

    from examples.export_panda_cameras import profile

    source = Path(__file__).parents[1] / "studio/data/panda-cameras.json"
    assert json.loads(source.read_text()) == profile()
