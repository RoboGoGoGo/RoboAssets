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


def test_palletizer_reaches_real_carton_without_landing_on_label():
    import roboassets as ra

    arm = load_robot("palletizing_robot")
    parts = {p.name: p for p in ra.load("large_parcel").parts if p.visible}
    carton = parts["carton"]
    rollers = ra.load("roller_transfer_robot")
    deck = max(
        p.center[2] + p.half[2] for p in rollers.parts if p.round_axis == "y" and p.center[2] > 0.75
    )
    pallet = ra.load("two_deck_half_pallet")
    for pose, x, y, h in [
        ("pickup", 0.720, 0, deck),
        ("stack", -0.600, -1.480, pallet.bounds[1, 2]),
    ]:
        cups = arm.interaction_points(arm.poses[pose])
        assert len(cups) == 4
        for site, xyz in cups.items():
            p = next(p for p in arm.asset.parts if p.name == site.removesuffix("_cup"))
            center = xyz[:2] - [x, y]
            assert xyz[2] == pytest.approx(h + carton.center[2] + carton.half[2])
            assert np.all(np.abs(center) + p.half[:2] < carton.half[:2] - carton.bevel)
            for other in parts.values():
                if other != carton:
                    assert np.any(np.abs(center - other.center[:2]) > other.half[:2] + p.half[:2])


def test_teaching_arm_pinch_fits_square_dowel():
    import roboassets as ra

    arm = load_robot("desktop_teaching_arm")
    dowel = ra.load("square_dowel")
    points = arm.interaction_points(arm.poses["pinch"])
    radius = next(p.half[1] for p in arm.asset.parts if p.name == "left_pad")
    left, right = points["left_pad_center"], points["right_pad_center"]
    assert left[1] - right[1] - 2 * radius == pytest.approx(np.ptp(dowel.bounds[:, 1]))
    np.testing.assert_allclose(left[[0, 2]], right[[0, 2]])
    assert 0.016 < left[2] < dowel.bounds[1, 2] - 0.016
    raised = arm.interaction_points(arm.poses["show"])
    assert min(raised[k][2] for k in ("left_pad_center", "right_pad_center")) > dowel.bounds[1, 2]


def test_twin_arm_targets():
    import roboassets as ra

    arms = load_robot("bimanual_assembly_robot")
    unit = ra.Place("unit", arms.asset)
    board = unit.on("top", "board", ra.load("circuit_board"), offset=(-0.139, -0.148))
    sample = unit.on("top", "sample", ra.load("inspection_coupon"), offset=(0.161, -0.154))
    paired = arms.interaction_points(arms.poses["paired"])

    def face(place, id):
        part = next(p for p in place.asset.parts if p.name == id)
        return np.add(place.center, part.center) + np.array([0, 0, part.half[2]])

    np.testing.assert_allclose(paired["board_probe"], face(board, "body_1"))
    for i in range(4):
        np.testing.assert_allclose(paired[f"land_{i}"], face(sample, f"body_{i + 1}"))
    for side, other in (("probe", "land_0"), ("pick", "board_probe")):
        np.testing.assert_allclose(
            arms.interaction_points(arms.poses[side])[other], arms.interaction_points()[other]
        )
