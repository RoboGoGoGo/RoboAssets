"""The mobile tool can reach, close, lift and retract through its working stroke."""

from itertools import pairwise

import numpy as np
import pytest

import roboassets as ra
from roboassets.robots import drive, load_robot, wheel_angles


def test_drive_and_camera():
    picker = load_robot("shelf_picker_robot")
    asset = picker.asset
    base = ra.Place("base", asset)
    sites = picker.interaction_points()
    for hand in ("left", "right"):
        wheel = next(j for j in picker.joints if j.name == hand + "_wheel")
        np.testing.assert_allclose(sites[hand + "_axle"], wheel.origin)
        # The contact point of a forward-rolling wheel moves backward locally.
        tangent = np.cross(wheel.axis, [0, 0, -wheel.origin[2]])
        np.testing.assert_allclose(tangent, [0, 0.086, 0.0])
    moved = drive(base, *wheel_angles(asset, 0.86))
    np.testing.assert_allclose(moved.center, [0, -0.86, 0])
    scanned = picker.interaction_points(picker.poses["scan"])
    assert scanned["camera"][2] < sites["camera"][2]
    assert scanned["camera"][0] < 0
    assert scanned["tool_camera"][2] - sites["tool_camera"][2] == pytest.approx(0.185)


def test_picking_path():
    mj = pytest.importorskip("mujoco")
    picker = load_robot("shelf_picker_robot")
    model = mj.MjModel.from_xml_string(picker.urdf().decode())
    data = mj.MjData(model)
    approach, pick, clear, carry = (picker.poses[k] for k in ("approach", "pick", "clear", "carry"))
    for pose in (approach, pick, clear, carry):
        sites = picker.interaction_points(pose)
        contacts = np.array([sites[h + "_contact"] for h in ("left", "right")])
        np.testing.assert_allclose(
            contacts.mean(axis=0),
            [
                0,
                -0.307 - pose.get("outer_slide", 0) - pose.get("inner_slide", 0),
                0.620 + pose["lift"],
            ],
            atol=1e-9,
        )
        assert np.linalg.norm(contacts[0] - contacts[1]) == pytest.approx(
            0.122 if pose is approach else 0.088
        )
    # Raise before extending. Clear the lip before retracting and lowering.
    raised = {**approach, "outer_slide": 0, "inner_slide": 0}
    retracted = {**clear, "outer_slide": 0, "inner_slide": 0}
    path = [{}, raised, approach, pick, clear, retracted, carry]
    for start, goal in pairwise(path):
        for t in np.linspace(0, 1, 33):
            for j in picker.joints:
                data.joint(j.name).qpos[0] = (1 - t) * start.get(j.name, 0) + t * goal.get(
                    j.name, 0
                )
            mj.mj_forward(model, data)
            assert not (data.contact.dist < -1e-6).any()
