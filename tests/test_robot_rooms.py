"""Check support, clearances and the entire straight path to each charge dock."""

from itertools import combinations

import numpy as np
import pytest

import roboassets as ra
from roboassets.flooring import FLOORS
from roboassets.robot_rooms import APPROACHES
from roboassets.robots import ACCESSORIES, DOCKS, ROBOT_MODELS, dock_robot, drive, wheel_angles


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


@pytest.mark.parametrize("key", ra.ENVIRONMENTS)
def test_supported_room(key):
    places = ra.place_environment(key)
    robots = ROBOT_MODELS.keys() - DOCKS.keys() - ACCESSORIES.keys()
    units = [p.asset.name for p in places if p.asset.name in robots]
    info = ra.environment_info(key)
    assert info["robots"] == units
    assert info["description"]
    if key == "delivery_warehouse":
        assert len(units) > 1
    else:
        assert len(units) == 1, units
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
    places = {p.name: p for p in ra.place_environment(key)}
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


@pytest.mark.parametrize(
    "room,model,pose,target,part",
    [
        ("slide_assembly", "scara_pick_robot", "pick", "limit_switch_module", "grip"),
        ("drive_assembly", "six_axis_robot", "grasp", "flanged_drive_spindle", "grip"),
        ("fixture_station", "seven_axis_cobot", "center", "brass_valve_insert", "grip"),
        ("positioning_bench", "desktop_teaching_arm", "pinch", "square_dowel", "body_0"),
        ("machine_shop", "cartesian_gantry_robot", "pickup", "sealed_drive_case", "grip"),
        ("inspection_line", "delta_picker_robot", "pickup", "inspection_coupon", "body_3"),
    ],
)
def test_tool_meets_placed_workpiece(room, model, pose, target, part):
    objects = {p.name: p for p in ra.place_environment(room)}
    robot = ra.robots.load_robot(model)
    points = robot.interaction_points(robot.poses[pose])
    sites = [p for k, p in points.items() if "contact" in k or "pad_center" in k or k == "suction"]
    point = (objects[model].root @ np.r_[np.mean(sites, axis=0), 1])[:3]
    sample = objects[target]
    body = next(b for b in sample.asset.parts if b.name == part)
    center = (sample.root @ np.r_[body.center, 1])[:3]
    np.testing.assert_allclose(point[:2], center[:2], atol=1e-7)
    if "suction" in points:
        assert point[2] == pytest.approx(center[2] + body.half[2])
    else:
        assert abs(point[2] - center[2]) < body.half[2]
