"""Functional reach and contact surfaces for the manipulators."""

import numpy as np
import pytest

from roboassets.robots import load_robot


def test_cobot_radial_grip():
    arm = load_robot("seven_axis_cobot")
    assert len([j for j in arm.joints if j.kind == "revolute"]) == 7
    for key, radius in (("lower", 0.044), ("center", 0.016), ("handoff", 0.016)):
        points = arm.interaction_points(arm.poses[key])
        tips = np.array([points[f"contact_{i + 1}"] for i in range(3)])
        center = tips.mean(axis=0)
        np.testing.assert_allclose(np.linalg.norm(tips - center, axis=1), radius)
        np.testing.assert_allclose(tips[:, 2], center[2])
        np.testing.assert_allclose(center[:2], points["flange"][:2])
        if key == "handoff":
            assert center[2] > 0.35
        else:
            assert center[2] == pytest.approx(0.0436, abs=0.0001)
