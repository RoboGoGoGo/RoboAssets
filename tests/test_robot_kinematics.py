"""Independent verification of joint frames and articulated robot interchange."""

import json
from dataclasses import replace
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra
from roboassets.robots import MOUNTS, RIGS, load_robot


@pytest.fixture(params=sorted(set(RIGS).union(*(opts.values() for opts in MOUNTS.values()))))
def robot(request):
    return load_robot(request.param)


def test_robot_members_and_limits(robot):
    model = robot.asset
    assert model == ra.ggg.loads(ra.ggg.dumps(model, inline=True))
    assert model.bounds[0, 2] == pytest.approx(0)
    data = json.loads(json.dumps(robot.description(), allow_nan=False))
    assert data["name"] == model.name and data["poses"]
    for q in robot.poses.values():
        links = robot.transforms(q)
        sites = robot.site_frames(q)
        assert data["sites"].keys() == sites.keys()
        for name, site in data["sites"].items():
            position = links[site["link"]] @ np.r_[site["point"], 1]
            np.testing.assert_allclose(sites[name][:3, 3], position[:3], atol=1e-12)
    for name, point in ra.Place("arm", model).interaction_points().items():
        np.testing.assert_allclose(robot.interaction_points()[name], point)
    for j in robot.joints:
        for q in (j.lower, 0, j.upper):
            rotation = robot.transforms({j.name: q})[j.name][:3, :3]
            np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1e-10)
            assert np.linalg.det(rotation) == pytest.approx(1)
        for q in (j.lower - 0.001, j.upper + 0.001, np.nan):
            with pytest.raises(ValueError, match="limits"):
                robot.transforms({j.name: q})
    with pytest.raises(ValueError, match="Unknown"):
        robot.transforms({"not_a_joint": 0})
    first = robot.joints[0]
    with pytest.raises(ValueError, match="parent-first"):
        replace(robot, joints=(replace(first, parent=first.name),))
    link = next(j for j in robot.joints if j.members)
    with pytest.raises(ValueError, match="assigned"):
        replace(
            robot,
            joints=tuple(
                replace(j, members=j.members * 2) if j == link else j for j in robot.joints
            ),
        )
    if not model.movable:
        ra.Place("mount", model).on("top", "test", ra.load("table_tennis_ball"))


def test_robot_urdf(robot):
    root = ET.fromstring(robot.urdf())
    assert root.get("name") == robot.asset.name
    assert len(root.findall("link")) == len(robot.joints) + 1
    assert len(root.findall("joint")) == len(robot.joints)
    assert not root.findall(".//mesh")
    parts = {p.name for p in robot.asset.parts if p.visible}
    assert {e.get("name") for e in root.findall("link/visual")} == parts
    assert {e.get("name") for e in root.findall("link/collision")} == {
        "contact_" + p for p in parts
    }
    masses = [
        float(link.find("inertial/mass").get("value")) if link.find("inertial") is not None else 0.0
        for link in root.findall("link")
    ]
    np.testing.assert_allclose(masses, [robot.base_mass, *(j.mass for j in robot.joints)])


def test_load_in_robophysics(robot):
    loader = pytest.importorskip("robophysics.urdf")
    m = loader.load_urdf(ET.fromstring(robot.urdf()), approximate=True)
    assert set(m.joint_names) == {j.name for j in robot.joints}
    assert m.spheres
    for i, key in enumerate(m.joint_names):
        j = next(j for j in robot.joints if j.name == key)
        np.testing.assert_allclose(m.limits[i], [j.lower, j.upper])
        assert m.effort[i] == pytest.approx(j.effort)
        assert m.speed[i] == pytest.approx(j.speed)


def test_compare_mujoco_poses(robot):
    mj = pytest.importorskip("mujoco")
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    assert model.nq == len(robot.joints)
    data = mj.MjData(model)
    for q in ({}, *robot.poses.values()):
        for j in robot.joints:
            data.joint(j.name).qpos[0] = q.get(j.name, 0)
        mj.mj_forward(model, data)
        for name, world in robot.part_poses(q).items():
            np.testing.assert_allclose(
                data.geom("contact_" + name).xpos, world[:3, 3], atol=1e-9, err_msg=name
            )
        # Hard stops are independent. The supplied presets must also be free
        # of inter-link penetrations in the imported URDF.
        assert not [
            (model.geom(a).name, model.geom(b).name)
            for (a, b), depth in zip(data.contact.geom, data.contact.dist, strict=True)
            if depth < -1e-6
        ]


def test_scara_pick_and_release():
    robot = load_robot("scara_pick_robot")
    q = robot.poses["pick"]
    pick = robot.interaction_points(q)
    np.testing.assert_allclose(pick["left_contact"], [0.085, -0.166, 0.029])
    np.testing.assert_allclose(pick["right_contact"], [0.135, -0.166, 0.029])
    transfer = robot.interaction_points(robot.poses["transfer"])
    contacts = np.stack([transfer[k + "_contact"] for k in ("left", "right")])
    assert np.linalg.norm(contacts[1] - contacts[0]) == pytest.approx(0.05)
    np.testing.assert_allclose(contacts.mean(0)[:2], transfer["flange"][:2])
    assert abs(transfer["flange"][1] - pick["flange"][1]) > 0.15


def test_drone_rotor_sweep():
    mj = pytest.importorskip("mujoco")
    drone = load_robot("inspection_drone")
    model = mj.MjModel.from_xml_string(drone.urdf().decode())
    data = mj.MjData(model)
    for angle in np.linspace(0, 2 * np.pi, 145):
        for j in drone.joints:
            if j.name.endswith("_rotor"):
                data.joint(j.name).qpos[0] = angle
        mj.mj_forward(model, data)
        assert not (data.contact.dist < -1e-6).any(), angle


@pytest.mark.parametrize("key", [k for k, b in RIGS.items() if b.design.grams])
def test_passive_room_stance(key):
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    robot = load_robot(key)
    unit = ra.Place("robot", detailed(robot.asset), yaw=0.35)
    world = ra.make_world([unit], dt=0.002)
    start = unit.interaction_points(world)
    world.step(steps=120)
    for name, point in unit.interaction_points(world).items():
        np.testing.assert_allclose(point, start[name], atol=5e-4, err_msg=name)


def test_biped_counter_rotation():
    robot = load_robot("humanoid_robot")
    assert len(robot.joints) == 28
    pose = robot.part_poses(robot.poses["squat"])
    for side in ("left", "right"):
        foot = pose[side + "_pad"]
        # Equal and opposite hip and ankle angles keep soles level as knees flex.
        np.testing.assert_allclose(foot[:3, :3], np.eye(3), atol=1e-10)
    a, b = robot.interaction_points(), robot.interaction_points(robot.poses["wave"])
    assert b["right_hand"][2] > a["right_hand"][2] + 0.65


def test_gantry_bed_height_and_stroke():
    gantry = load_robot("cartesian_gantry_robot")
    pickup = gantry.interaction_points(gantry.poses["pickup"])["suction"]
    release = gantry.interaction_points(gantry.poses["release"])["suction"]
    np.testing.assert_allclose(pickup, [-0.264, -0.164, 0.128])
    np.testing.assert_allclose(release, [0.264, 0.104, 0.128])
    bed = next(p for p in gantry.asset.parts if p.name == "top")
    low = gantry.interaction_points({"spindle": 0.279})["suction"]
    assert low[2] == pytest.approx(bed.center[2] + bed.half[2])


def test_crawler_clears_track_hubs_and_camera_cradle():
    mj = pytest.importorskip("mujoco")
    rig = load_robot("inspection_crawler")
    model = mj.MjModel.from_xml_string(rig.urdf().decode())
    # Include neighbouring links. The flippers meet their drive axles and
    # the mast slides inside a hollow housing throughout its extension.
    model.opt.disableflags |= mj.mjtDisableBit.mjDSBL_FILTERPARENT
    data = mj.MjData(model)
    for f in np.linspace(0, 1, 101):
        for j in rig.joints:
            fraction = 1 - f if j.name == "right_flipper" else f
            data.joint(j.name).qpos[0] = j.lower + fraction * (j.upper - j.lower)
        mj.mj_forward(model, data)
        assert not (data.contact.dist < -1e-6).any(), f
    raised = rig.interaction_points(rig.poses["threshold"])
    assert min(raised[side + "_tip"][2] for side in ("left", "right")) > 0.23
    assert rig.interaction_points(rig.poses["pipe_scan"])["optical"][2] > 0.8


def test_subsea_duct_and_sampler_clearance():
    mj = pytest.importorskip("mujoco")
    rig = load_robot("inspection_rov")
    model = mj.MjModel.from_xml_string(rig.urdf().decode())
    model.opt.disableflags |= mj.mjtDisableBit.mjDSBL_FILTERPARENT
    data = mj.MjData(model)
    rotors = [j for j in rig.joints if j.name.startswith(("fore_", "aft_", "heave_"))]
    assert len(rotors) == 6
    # The canted horizontal ducts provide surge, sway and yaw. The vertical
    # pair adds heave and differential roll. No hydrodynamic model is assumed.
    axes = np.array([j.axis for j in rotors])
    anchors = np.array([j.origin for j in rotors])
    assert np.linalg.matrix_rank(np.column_stack((axes, np.cross(anchors, axes)))) == 5
    for f in np.linspace(0, 1, 181):
        for j in rig.joints:
            data.joint(j.name).qpos[0] = j.lower + (j.upper - j.lower) * f
        mj.mj_forward(model, data)
        assert not (data.contact.dist < -1e-6).any(), f
    sites = rig.interaction_points(rig.poses["sample"])
    np.testing.assert_allclose(sites["left_contact"] - sites["right_contact"], [0.032, 0, 0])


def test_survey_hexapod_tripod_support():
    robot = load_robot("survey_hexapod")
    assert len(robot.joints) == 18
    neutral = robot.interaction_points()
    feet = {site.name for site in robot.asset.sites if "step" in site.actions}
    assert len(feet) == 6
    for name in feet:
        assert neutral[name][2] == pytest.approx(0, abs=1e-10)
    planted = set()
    for pose in ("tripod_a", "tripod_b"):
        contacts = robot.interaction_points(robot.poses[pose])
        stance = {k for k in feet if abs(contacts[k][2]) < 1e-9}
        assert len(stance) == 3 and not planted & stance
        for name in stance:
            np.testing.assert_allclose(contacts[name], neutral[name])
        assert all(contacts[k][2] > 0.065 for k in feet - stance)
        # Barycentric coordinates of the chassis center in the support triangle.
        triangle = np.array([contacts[k][:2] for k in sorted(stance)])
        weights = np.linalg.solve(np.vstack((triangle.T, np.ones(3))), [0, 0, 1])
        assert min(weights) > 0.2
        planted.update(stance)
    assert planted == feet


def test_survey_hexapod_joint_clearance():
    mj = pytest.importorskip("mujoco")
    robot = load_robot("survey_hexapod")
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    model.opt.disableflags |= mj.mjtDisableBit.mjDSBL_FILTERPARENT
    data = mj.MjData(model)
    # Check the forks and drum housings even on directly adjoining links.
    for joint in robot.joints:
        for position in np.linspace(joint.lower, joint.upper, 13):
            data.joint(joint.name).qpos[0] = position
            mj.mj_forward(model, data)
            assert not (data.contact.dist < -1e-6).any(), (joint.name, position)
        data.joint(joint.name).qpos[0] = 0


def test_round_trip_source_positions(robot):
    for stop in ("lower", "upper"):
        q = {j.name: getattr(j, stop) for j in robot.joints}
        restored = robot.from_source(robot.source_positions(q))
        assert restored == pytest.approx(q)
        robot.transforms(restored)
    assert not any(robot.from_source({}).values())
    with pytest.raises(ValueError, match="Unknown"):
        robot.from_source({"not_a_joint": 0})
    j = robot.joints[0]
    for value in (j.reference + j.lower - 0.01, j.reference + j.upper + 0.01, np.nan):
        with pytest.raises(ValueError, match="limits"):
            robot.from_source({j.name: value})
