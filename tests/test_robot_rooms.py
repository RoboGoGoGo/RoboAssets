"""Check support, clearances and the entire straight path to each charge dock."""

from collections import Counter
from itertools import combinations
from math import pi

import numpy as np
import pytest

import roboassets as ra
from roboassets.flooring import FLOORS
from roboassets.robot_rooms import APPROACHES, ROOMS
from roboassets.robots import CLEANING, DOCKS, SERVICE, dock_robot, drive, wheel_angles
from roboassets.solids import detailed


def _places(key):
    models = {**FLOORS, **DOCKS, **CLEANING, **SERVICE}
    count = Counter()
    for name, x, y, z, turns in ROOMS[key]:
        asset = models[name].build(name) if name in models else ra.load(name)
        count[name] += 1
        instance = name if count[name] == 1 else f"{name}_{count[name]}"
        yield ra.Place(
            instance,
            detailed(asset) if asset.movable else asset,
            (x / 1000, y / 1000, z / 1000),
            turns * pi / 2,
        )


def _boxes(place):
    r = place.root[:3, :3]
    parts = [p for p in place.asset.parts if p.visible or p.collision and not place.asset.movable]
    return np.array([r @ p.center + place.center for p in parts]), np.array(
        [abs(r) @ p.half for p in parts]
    )


def _overlap(a, b):
    x, h = a
    y, j = b
    return h[:, None] + j - abs(x[:, None] - y)


@pytest.mark.parametrize("key", ROOMS)
def test_supported_room(key):
    places = tuple(_places(key))
    floor = places[0]
    assert floor.asset.name in FLOORS
    assert floor.bounds[1, 2] == pytest.approx(0)
    shapes = {p.name: _boxes(p) for p in places}
    assert len(shapes) == len(places)
    for p in places[1:]:
        assert np.all(p.bounds[0] >= floor.bounds[0] - 1e-9), p.name
        assert np.all(p.bounds[1, :2] <= floor.bounds[1, :2] + 1e-9), p.name
    supported = {floor.name}
    for left, right in combinations(shapes, 2):
        overlap = _overlap(shapes[left], shapes[right])
        assert not (overlap > 1e-8).all(2).any(), (left, right)
        contact = (overlap[:, :, :2] > 1e-8).all(2) & (abs(overlap[:, :, 2]) <= 1e-8)
        if contact.any():
            x, y = shapes[left][0][:, None, 2], shapes[right][0][:, 2]
            if np.any(contact & (x > y)):
                supported.add(left)
            if np.any(contact & (x < y)):
                supported.add(right)
    assert not shapes.keys() - supported


@pytest.mark.parametrize("key", APPROACHES)
def test_clear_docking_lane(key):
    # A straight translation along one room axis sweeps each box exactly into
    # the union of its start and end extents. Include the payload and overhangs.
    places = {p.name: p for p in _places(key)}
    for unit, dock, payload in APPROACHES[key]:
        robot = places[unit]
        goal = dock_robot(robot, places[dock])
        delta = np.subtract(goal.center, robot.center)
        assert np.count_nonzero(abs(delta) > 1e-9) == 1
        angles = wheel_angles(robot.asset, -np.linalg.norm(delta))
        np.testing.assert_allclose(drive(robot, *angles).root, goal.root, atol=1e-9)
        for name in (unit, *payload):
            x, h = _boxes(places[name])
            swept = x + delta / 2, h + abs(delta) / 2
            for other in places.keys() - {unit, *payload}:
                assert not (_overlap(swept, _boxes(places[other])) > 1e-8).all(2).any(), (
                    name,
                    other,
                )
