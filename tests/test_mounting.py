"""Fitting a hand to a wrist must preserve whole meshes and every fingertip path."""

import numpy as np
import pytest

from roboassets import construction as c
from roboassets.robots import HANDS, load_robot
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
