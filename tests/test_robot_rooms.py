"""Check support, clearances and the entire straight path to each charge dock."""

from itertools import combinations

import numpy as np
import pytest

import roboassets as ra
from roboassets.flooring import FLOORS
from roboassets.robot_rooms import APPROACHES
from roboassets.robots import ROBOT_IDS, dock_robot, drive, wheel_angles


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
    places = ra.place_environment(key, robot="preset")
    units = [p.asset.name for p in places if p.asset.name in ROBOT_IDS]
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
    places = {p.name: p for p in ra.place_environment(key, robot="preset")}
    for unit, dock, payload in APPROACHES[key]:
        robot = places[unit]
        goal = dock_robot(robot, places[dock])
        delta = np.subtract(goal.center, robot.center)
        assert np.count_nonzero(abs(delta) > 1e-9) == 1
        angles = wheel_angles(robot.asset, -np.linalg.norm(delta))
        np.testing.assert_allclose(drive(robot, *angles).root, goal.root, atol=1e-9)
        _check_sweep(places, {unit, *payload}, delta)


@pytest.mark.parametrize(
    "room,model,pose,target,part",
    [
        ("tomato_greenhouse", "tomato_harvester", "pick", "vine_tomato", "fruit"),
        ("espresso_bar", "panda_arm", "grasp", "cortado_mug", "body_wall"),
        ("slide_assembly", "scara_pick_robot", "pick", "limit_switch_module", "grip"),
        ("drive_assembly", "six_axis_robot", "grasp", "flanged_drive_spindle", "grip"),
        ("fixture_station", "seven_axis_cobot", "center", "brass_valve_insert", "grip"),
        ("positioning_bench", "desktop_teaching_arm", "pinch", "square_dowel", "body_0"),
        ("machine_shop", "cartesian_gantry_robot", "pickup", "sealed_drive_case", "grip"),
        ("inspection_line", "delta_picker_robot", "pickup", "inspection_coupon", "body_3"),
        ("parts_stockroom", "shelf_picker_robot", "pick", "stock_cartridge", "grip"),
        ("rov_launch_bay", "inspection_rov", "sample", "sampler_test_weight", "grip"),
    ],
)
def test_tool_meets_placed_workpiece(room, model, pose, target, part):
    objects = {p.name: p for p in ra.place_environment(room, robot="preset")}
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


def _top(place, name):
    p = next(p for p in place.asset.parts if p.name == name)
    return (place.root @ np.r_[np.add(p.center, [0, 0, p.half[2]]), 1])[:3]


def test_electronics_lab_tools():
    lab = {p.name: p for p in ra.place_environment("electronics_lab", robot="preset")}
    machine = lab["bimanual_assembly_robot"]
    rig = ra.robots.load_robot(machine.asset.name)
    sites = rig.interaction_points(rig.poses["paired"])
    targets = {"board_probe": _top(lab["circuit_board_2"], "body_1")}
    for i in range(4):
        targets[f"land_{i}"] = _top(lab["inspection_coupon"], f"body_{i + 1}")
    for key, target in targets.items():
        np.testing.assert_allclose((machine.root @ np.r_[sites[key], 1])[:3], target)


def test_palletizer_pickup_and_stack():
    cell = {p.name: p for p in ra.place_environment("palletizing_cell", robot="preset")}
    machine = cell["palletizing_robot"]
    rig = ra.robots.load_robot(machine.asset.name)
    parcel = cell["large_parcel"]
    pallet = cell["two_deck_half_pallet"]
    for pose, target in (
        ("pickup", _top(parcel, "carton")),
        (
            "stack",
            np.array(
                [
                    *pallet.center[:2],
                    pallet.bounds[1, 2] + _top(parcel, "carton")[2] - parcel.center[2],
                ]
            ),
        ),
    ):
        cups = list(rig.interaction_points(rig.poses[pose]).values())
        np.testing.assert_allclose((machine.root @ np.r_[np.mean(cups, axis=0), 1])[:3], target)


def test_ward_supply_and_return():
    ward = {p.name: p for p in ra.place_environment("clinic_ward", robot="preset")}
    unit = ward["clinic_courier_robot"]
    for shelf, load in (("supply_floor", "instrument_tray_2"), ("return_floor", "wire_tote_2")):
        np.testing.assert_allclose(_top(unit, shelf), ward[load].center)
    assert 0 < ward["pulse_monitor"].center[2] - ward["instrument_tray_2"].center[2] < 0.012


def _check_sweep(places, group, delta):
    assert np.count_nonzero(abs(delta) > 1e-9) == 1
    for name in group:
        x, h = _boxes(places[name])
        swept = x + delta / 2, h + abs(delta) / 2
        for other in places.keys() - set(group):
            assert not (_overlap(swept, _boxes(places[other])) > 1e-8).all(2).any(), (name, other)


def test_loaded_wagon_lane():
    places = {p.name: p for p in ra.place_environment("tug_dispatch", robot="preset")}
    tug = places["tow_robot"]
    pin = next(p for p in tug.asset.parts if p.name == "tow_pin")
    eye = [p.center for p in places["tow_wagon"].asset.parts if p.name in {"eye_front", "eye_rear"}]
    np.testing.assert_allclose(
        np.add(tug.center, pin.center)[:2],
        np.add(places["tow_wagon"].center, np.mean(eye, axis=0))[:2],
    )
    delta = np.subtract(drive(tug, *wheel_angles(tug.asset, 1.25)).center, tug.center)
    _check_sweep(places, {"tow_robot", "tow_wagon", "order_tote", "order_tote_2"}, delta)


def test_roller_backs_into_line_and_transfers():
    from dataclasses import replace

    lane = {p.name: p for p in ra.place_environment("tote_transfer", robot="preset")}
    robot = lane["roller_transfer_robot"]
    target = lane["belt_conveyor"]
    dist = robot.center[1] - target.center[1]
    assert dist < -0.7
    goal = drive(robot, *wheel_angles(robot.asset, dist))
    delta = np.subtract(goal.center, robot.center)
    _check_sweep(lane, {robot.name, "line_tote"}, delta)
    lane[robot.name] = goal
    tote = lane["line_tote"]
    lane["line_tote"] = replace(tote, center=tuple(np.add(tote.center, delta)))
    np.testing.assert_allclose(goal.interaction_points()["handoff"], lane["line_tote"].center)
    assert _top(target, "top")[2] == pytest.approx(tote.center[2])
    _check_sweep(lane, {"line_tote"}, np.array([target.center[0] - robot.center[0], 0, 0]))


def test_every_robot_appears_in_a_finished_environment():
    assert {
        r for key in ra.ENVIRONMENTS for r in ra.environment_info(key)["robots"]
    } == ra.robots.ROBOT_IDS


def test_rooftop_flight_clearance():
    places = {p.name: p for p in ra.place_environment("rooftop_inspection", robot="preset")}
    drone = places["inspection_drone"]
    # Reserve the full disk of each propeller up through the roof skyline.
    rig = ra.robots.load_robot(drone.asset.name)
    bodies = {p.name: p for p in rig.asset.parts}
    rotors = [j for j in rig.joints if j.name.endswith("_rotor")]
    assert len(rotors) == 4
    for joint in rotors:
        radius = max(
            np.linalg.norm(
                abs(np.subtract(bodies[k].center, joint.origin))[:2] + bodies[k].half[:2]
            )
            for k in joint.members
        )
        hub = (drone.root @ np.r_[joint.origin, 1])[:3]
        for name, obj in places.items():
            if name == drone.name or obj.bounds[1, 2] <= hub[2] - 0.02:
                continue
            nearest = np.clip(hub[:2], *obj.bounds[:, :2])
            assert np.linalg.norm(hub[:2] - nearest) > radius, name
    # An open access door must also miss the condenser beside the entrance.
    access = places["roof_access"]
    (joint,) = access.asset.joints
    others = [_boxes(p) for p in places.values() if p is not access]
    parts = [p for p in access.asset.parts if p.link == joint.name]
    for angle in np.linspace(0, joint.travel, 61):
        t = access.root @ joint.transform(angle)
        r = t[:3, :3]
        leaf = (
            np.array([r @ p.center + t[:3, 3] for p in parts]),
            np.array([abs(r) @ p.half for p in parts]),
        )
        for other in others:
            assert not (_overlap(leaf, other) > 1e-8).all(2).any()


def test_pressure_dial_is_in_crawler_view():
    room = {p.name: p for p in ra.place_environment("pump_room", robot="preset")}
    machine = room["inspection_crawler"]
    rig = ra.robots.load_robot(machine.asset.name)
    q = rig.poses["read_gauge"]
    origin = (machine.root @ np.r_[rig.interaction_points(q)["optical"], 1])[:3]
    direction = (machine.root @ rig.transforms(q)["tilt"])[:3, :3] @ [0, -1, 0]
    manifold = room["valve_manifold"]
    tip = next(p for p in manifold.asset.parts if p.name == "indicator")
    target = (manifold.root @ np.r_[np.subtract(tip.center, [0, tip.half[1], 0]), 1])[:3]
    distance = np.linalg.norm(target - origin)
    np.testing.assert_allclose(origin + distance * direction, target, atol=1e-7)
    # Ray-box test on the entire open segment, including the tool trolley.
    for item in room.values():
        if item is machine:
            continue
        c, h = _boxes(item)
        a, b = (c - h - origin) / direction, (c + h - origin) / direction
        entry = np.maximum(np.minimum(a, b).max(1), 0)
        exit_at = np.minimum(np.maximum(a, b).min(1), distance)
        assert not (exit_at - entry > 1e-7).any(), item.name
