"""Fitting a hand to a wrist must preserve whole meshes and every fingertip path."""

import numpy as np
import pytest

import roboassets as ra
from roboassets import construction as c
from roboassets.robots import HANDS, MOUNTS, load_robot
from roboassets.robots.bodywork import Panel, rotation
from roboassets.robots.kinematics import robot
from roboassets.robots.mounting import DOWN, FORWARD, attach


@pytest.mark.parametrize("key", HANDS)
@pytest.mark.parametrize("axes", (DOWN, FORWARD))
def test_reorient_entire_tool(key, axes):
    hand = load_robot(key)
    wrist = attach(HANDS[key], "base", (182, -51, 442), axes, "w_")
    block = c.Block(c.steel, 100, 100, 10, name="top")
    combined = robot(
        "fixture",
        "assembly",
        10 + wrist.base_mass,
        (block, *wrist.base),
        wrist.links,
        wrist.sites,
        {},
    ).build("mounted")
    basis = np.asarray(axes)
    origin = np.array([0.182, -0.051, 0.442])
    mount = hand.interaction_points()["mount"]
    parts = {p.name: p for p in (*wrist.base, *(p for link in wrist.links for p in link[-1]))}
    for original in HANDS[key].design.members:
        actual = parts["w_tool_" + original.name]
        if isinstance(original, Panel):
            np.testing.assert_allclose(
                rotation(actual.angles), basis @ rotation(original.angles), atol=1e-12
            )
            assert actual.contour == original.contour
        np.testing.assert_allclose(actual.size, abs(basis) @ original.size)
    for q in ({}, *hand.poses.values()):
        state = {"w_" + name: value for name, value in q.items()}
        placed = combined.part_poses(state)
        for name, pose in hand.part_poses(q).items():
            np.testing.assert_allclose(
                placed["w_tool_" + name][:3, 3], origin + basis @ (pose[:3, 3] - mount), atol=1e-11
            )
        sites = combined.interaction_points(state)
        for name, point in hand.interaction_points(q).items():
            np.testing.assert_allclose(
                sites["w_" + name], origin + basis @ (point - mount), atol=1e-11
            )


@pytest.mark.parametrize("axes", (np.diag([-1, 1, 1]), np.eye(4), np.ones((3, 3))))
def test_reject_invalid_wrist_basis(axes):
    with pytest.raises(ValueError, match="right-handed"):
        attach(HANDS["dexterous_left_hand"], "base", (0, 0, 0), axes)


@pytest.mark.parametrize("arm", MOUNTS)
@pytest.mark.parametrize("tool", HANDS)
def test_change_wrist_tool(arm, tool):
    hand = load_robot(tool)
    model = load_robot(arm, hand=tool)
    key = MOUNTS[arm][tool]
    assert key == model.asset.name
    assert load_robot(key) == model
    assert ra.ggg.loads(ra.ggg.dumps(model.asset)) == ra.load(key) == model.asset
    assert (key in ra.robots.ROBOT_IDS) == (key == arm)
    assert (key in {m.name for m in ra.search(family="robot_arms")}) == (key == arm)
    if key != arm:
        assert {"reach", "present"} == model.poses.keys() - hand.poses.keys()
    assert model.joints[-len(hand.joints)].parent in {"wrist", "wrist_roll"}
    assert [a.name for a in model.joints[-len(hand.joints) :]] == [a.name for a in hand.joints]
    move = model.poses[
        "present" if key != arm else "carry" if arm == "cylindrical_robot" else "inspect"
    ]
    for label, q in hand.poses.items():
        assert model.poses[label] == q
        # Rotate the wrist and articulate the fingers at the same time.
        combined = {**move, **{j.name: q.get(j.name, 0) for j in hand.joints}}
        wrist = model.site_frames(combined)["mount"]
        mount = wrist @ np.diag([-1, 1, -1, 1]) @ np.linalg.inv(hand.site_frames()["mount"])
        sites = model.interaction_points(combined)
        for name, point in hand.interaction_points(q).items():
            np.testing.assert_allclose((mount @ np.r_[point, 1])[:3], sites[name], atol=1e-12)


def test_unknown_wrist_tool():
    with pytest.raises(ValueError, match="wrist"):
        load_robot("panda_arm", hand="three_finger_gripper")
    with pytest.raises(ValueError, match="hand"):
        load_robot("polar_loading_robot", hand="panda_arm")
    with pytest.raises(KeyError):
        ra.load("polar_loading_robot_with_panda_arm")
