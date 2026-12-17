"""Geometric compatibility between the stock-handling assets and robot tools."""

from math import pi

import numpy as np
import pytest

import roboassets as ra
from roboassets.robots import load_robot


def _parts(place):
    r = place.root[:3, :3]
    return {
        p.name: (r @ p.center + place.center, abs(r) @ p.half)
        for p in place.asset.parts
        if p.visible
    }


def _clearance(a, b):
    x, h = np.array(list(a.values())).transpose(1, 0, 2)
    y, j = np.array(list(b.values())).transpose(1, 0, 2)
    gap = (abs(x[:, None] - y) - h[:, None] - j).max(2)
    i, k = np.unravel_index(gap.argmin(), gap.shape)
    assert gap[i, k] >= -1e-8, (list(a)[i], list(b)[k], gap[i, k])


def test_pick_and_lift_cartridge():
    robot = load_robot("shelf_picker_robot")
    rack = _parts(ra.Place("rack", ra.load("indexed_stock_rack"), (0, -0.827, 0), pi))
    box = ra.load("stock_cartridge")
    grip = next(p for p in box.parts if p.name == "grip")
    top = sum(rack["tier_2"])[2]
    assert top == pytest.approx(0.98)
    pick = robot.poses["pick"]
    sites = robot.interaction_points(pick)
    assert sites["left_contact"][0] == pytest.approx(grip.half[0])
    assert sites["right_contact"][0] == pytest.approx(-grip.half[0])
    body = {p.name: p for p in robot.asset.parts if p.visible}
    for t in np.linspace(0, 4, 65):
        # Extend with open jaws, close, lift by 42 mm and retract.
        reach = min(1, t, 4 - t)
        lift = np.clip(t - 2, 0, 1) * 0.042
        close = np.clip(t - 1, 0, 1) * 0.017
        q = dict(
            pick,
            inner_slide=reach * 0.2,
            outer_slide=reach * 0.2,
            lift=pick["lift"] + lift,
            left_finger=close,
            right_finger=close,
        )
        pose = robot.part_poses(q)
        arm = {k: (v[:3, 3], abs(v[:3, :3]) @ body[k].half) for k, v in pose.items()}
        load = _parts(ra.Place("cartridge", box, (0, -0.707 + 0.4 * max(0, t - 3), top + lift), pi))
        _clearance(arm, rack)
        _clearance(arm, load)
        _clearance(load, rack)


def test_hitch_surrounds_pin_between_plates():
    tug = _parts(ra.Place("tug", ra.load("tow_robot")))
    wagon = _parts(ra.Place("cart", ra.load("tow_wagon"), (0, 1.24075, 0)))
    pin, radius = tug["tow_pin"]
    front, rear = (wagon[k] for k in ("eye_front", "eye_rear"))
    assert (front[0][1] + rear[0][1]) / 2 == pytest.approx(pin[1])
    assert front[0][1] + front[1][1] < pin[1] - radius[1]
    assert rear[0][1] - rear[1][1] > pin[1] + radius[1]
    assert (
        pin[2] - radius[2]
        < front[0][2] - front[1][2]
        < front[0][2] + front[1][2]
        < pin[2] + radius[2]
    )
    _clearance(tug, wagon)
    # Translating the wagon in either direction engages the pin.
    for offset in (-0.01, 0.01):
        moved = {key: (c + [0, offset, 0], h) for key, (c, h) in wagon.items()}
        with pytest.raises(AssertionError):
            _clearance({"pin": (pin, radius)}, moved)
