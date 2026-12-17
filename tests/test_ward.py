"""Bed clearance and floor contact for the ward equipment."""

from math import radians

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize(
    "name",
    ["manual_wheelchair", "monitor_trolley", "overbed_table", "privacy_screen"],
)
def test_four_wheels_support_equipment(name):
    model = ra.load(name, fidelity="L1")
    points = np.array(
        [p.center[:2] for p in model.parts if p.visible and abs(p.center[2] - p.half[2]) < 1e-9]
    )
    assert points.shape == (4, 2)
    # A pair on either side of the longitudinal centerline at both axles.
    front, rear = sorted(set(points[:, 1]))
    assert front < 0 < rear
    for axle in (front, rear):
        left, right = sorted(points[points[:, 1] == axle, 0])
        assert left == pytest.approx(-right)
        assert left < 0


def test_backrest_rises_above_rails_and_clears_table():
    bed = ra.load("adjustable_care_bed")
    table = ra.load("overbed_table")
    (backrest,) = bed.joints
    assert backrest.name == "backrest"
    assert backrest.travel == pytest.approx(radians(64))
    pillow = next(p for p in bed.parts if p.name == "pillow")
    # Slide the open side of the table over the foot section.
    far_edge = table.bounds[1, 1] - 0.496
    for q in np.linspace(0, backrest.travel, 65):
        pose = backrest.transform(q)
        for p in bed.parts:
            if p.link == backrest.name:
                center = pose @ np.r_[p.center, 1]
                assert center[1] - abs(pose[1, :3]) @ p.half > far_edge
    raised = backrest.transform(backrest.travel) @ np.r_[pillow.center, 1]
    assert raised[2] > 1.44
    assert raised[1] < pillow.center[1]
