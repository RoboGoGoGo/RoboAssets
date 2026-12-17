"""Exercise robot assets without depending on a renderer or an archive build."""

from math import pi

import numpy as np
import pytest

import roboassets as ra
from roboassets.robots import (
    ACCESSORIES,
    CLEANING,
    DELIVERY,
    DOCKS,
    SERVICE,
    WAREHOUSE,
    dock_robot,
    drive,
    wheel_angles,
)

MOBILE = {**DELIVERY, **WAREHOUSE, **SERVICE, **CLEANING}


@pytest.fixture(params=MOBILE)
def robot(request):
    key = request.param
    return MOBILE[key].build(key)


def test_robot_construction(robot):
    assert robot.movable and robot.supports_detail
    assert robot.bounds[0, 2] == pytest.approx(0)
    assert ra.Asset.loads(robot.dumps()) == robot
    assert ra.ggg.loads(ra.ggg.dumps(robot, inline=True)) == robot
    assert set(robot.affordances()) == set(MOBILE[robot.name].actions)
    place = ra.Place("test", robot)
    points = place.interaction_points()
    for side in ("left", "right"):
        tire = next(p for p in robot.parts if p.name == side + "_tire")
        np.testing.assert_allclose(points[side + "_axle"], tire.center)
    # Ensure decorative parts and wheels actually touch the rest of the machine.
    parts = [p for p in robot.parts if p.visible]
    center = np.array([p.center for p in parts])
    half = np.array([p.half for p in parts])
    connected = (abs(center[:, None] - center) <= half[:, None] + half + 1e-9).all(2)
    seen = {0}
    for _ in parts:
        seen.update(np.flatnonzero(connected[list(seen)].any(0)))
    assert not [p.name for i, p in enumerate(parts) if i not in seen]


def test_robot_kinematics(robot):
    place = ra.Place("amr", robot, (1, 2, 3), pi / 2)
    tires = place.interaction_points()
    axle = (tires["left_axle"] + tires["right_axle"]) / 2
    left, right = wheel_angles(robot, 0.65)
    assert left == right
    assert left * (axle[2] - 3) == pytest.approx(0.65)
    straight = drive(place, left, right)
    np.testing.assert_allclose(straight.center, [1.65, 2, 3])
    assert straight.name == place.name and straight.asset is robot
    # A quarter-circle to the left, radius 2 m. Endpoint tangent faces +Y.
    left, right = wheel_angles(robot, pi, pi / 2)
    assert 0 < left < right
    turn = drive(place, left, right)
    assert turn.yaw == pytest.approx(pi)
    result = turn.interaction_points()
    midpoint = (result["left_axle"] + result["right_axle"]) / 2
    np.testing.assert_allclose(midpoint, axle + [2, 2, 0])
    np.testing.assert_allclose(drive(turn, -left, -right).root, place.root, atol=1e-12)
    pivot = drive(place, *wheel_angles(robot, 0, -pi))
    np.testing.assert_allclose(pivot.interaction_points()["left_axle"], tires["right_axle"])
    np.testing.assert_allclose(drive(place, 0, 0).root, place.root)


def test_drive_rejects_bad_inputs():
    with pytest.raises(ValueError):
        wheel_angles(ra.load("toy_train"), 1)
    with pytest.raises(ValueError):
        drive(ra.Place("table", ra.table()), 1, 1)
    model = SERVICE["tray_service_robot"].build("tray_service_robot")
    for v in (np.inf, -np.inf, np.nan):
        with pytest.raises(ValueError):
            drive(ra.Place("unit", model), v, 0)
        with pytest.raises(ValueError):
            wheel_angles(model, 1, v)


def test_robot_floor_contacts(robot):
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    unit = ra.Place("unit", detailed(robot), yaw=0.23)
    world = ra.make_world([unit], dt=0.002)
    before = unit.interaction_points(world)
    world.step(steps=150)
    for name, point in unit.interaction_points(world).items():
        np.testing.assert_allclose(point, before[name], atol=5e-4, err_msg=name)


def test_trays_hold_separate_loads():
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    unit = ra.Place("waiter", detailed(SERVICE["tray_service_robot"].build("waiter")))
    sites = unit.interaction_points()
    drinks = [
        ra.Place(k, ra.load("cup"), sites[k] + [0, 0, 0.01])
        for k in ("lower_tray", "middle_tray", "upper_tray")
    ]
    world = ra.make_world([unit, *drinks], dt=0.002)
    before = {p.name: p.state(world)["body.position"].copy() for p in drinks}
    world.step(steps=150)
    for p in drinks:
        np.testing.assert_allclose(
            p.state(world)["body.position"], before[p.name] - [0, 0, 0.01], atol=5e-4
        )


@pytest.mark.parametrize("name", CLEANING)
def test_cleaning_tool_clearance(name):
    machine = ra.Place("machine", CLEANING[name].build(name))
    points = machine.interaction_points()
    tools = {"scrub", "sweep", "wipe", "collect", "vacuum"}
    heights = [points[s.name][2] for s in machine.asset.sites if tools.intersection(s.actions)]
    assert heights and all(0.002 <= z <= 0.005 for z in heights)
    # Even with the trailing blade, the approach to the charge pads stays clear.
    _, y, z = points["charge"]
    for part in machine.asset.parts:
        if part.visible and part.center[1] + part.half[1] > y + 0.0021:
            assert abs(part.center[2] - z) > part.half[2] + 0.01


def test_charge_alignment(robot):
    dock, incompatible = "service_robot_dock", "vacuum_dock"
    if robot.name == "vacuum_robot":
        dock, incompatible = incompatible, dock
    site = ra.Place("charger", DOCKS[dock].build(dock), (4, 6, 0.1), yaw=1.18)
    initial = ra.Place("amr", robot, (1, -7, 0), yaw=3.7)
    ready = dock_robot(initial, site)
    assert ready.center[2] == pytest.approx(0.1)
    assert ready.yaw == site.yaw
    assert ready.asset is initial.asset
    for pole in ("positive", "negative"):
        pad = next(p for p in robot.parts if p.name == pole + "_pad")
        point = ready.root @ np.r_[pad.center + pad.half * (0, 1, 0), 1]
        np.testing.assert_allclose(point[:2], site.interaction_points()[pole][:2])
    approach = dock_robot(initial, site, gap=0.45)
    backward = drive(approach, *wheel_angles(robot, -0.45))
    np.testing.assert_allclose(backward.root, ready.root)
    with pytest.raises(ValueError, match="Incompatible"):
        dock_robot(initial, ra.Place("wrong", DOCKS[incompatible].build(incompatible)))
    with pytest.raises(ValueError, match="gap"):
        dock_robot(initial, site, gap=-0.01)
    with pytest.raises(ValueError, match="Missing"):
        dock_robot(initial, ra.Place("shelf", ra.table()))


@pytest.mark.parametrize("key", DOCKS)
def test_dock_is_grounded(key):
    model = DOCKS[key].build(key)
    assert model.bounds[0, 2] == pytest.approx(0)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert model.affordances() == DOCKS[key].actions
    ra.Place("base", model).on("top", "ball", ra.load("table_tennis_ball"))


def test_robot_at_station(robot):
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    key = "vacuum_dock" if robot.name == "vacuum_robot" else "service_robot_dock"
    base = ra.Place("base", DOCKS[key].build(key), (0.8, -1.3, 0), yaw=pi / 2)
    unit = dock_robot(ra.Place("unit", detailed(robot)), base)
    world = ra.make_world([base, unit], dt=0.002)
    world.step(steps=120)
    np.testing.assert_allclose(
        unit.interaction_points(world)["charge"], unit.interaction_points()["charge"], atol=5e-4
    )


@pytest.mark.parametrize("key", ("stringer_export_pallet", "two_deck_half_pallet"))
def test_fork_clearance(key):
    lift = WAREHOUSE["robot_forklift"].build("robot_forklift")
    points = ra.Place("lift", lift).interaction_points()
    center = (points["left_tine"] + points["right_tine"]) / 2
    center[2] = 0
    freight = ra.load(key)

    def bounds(a):
        visible = [p for p in a.parts if p.visible]
        return np.array([p.center for p in visible]), np.array([p.half for p in visible])

    x, h = bounds(lift)
    y, j = bounds(freight)

    def overlaps(offset):
        return (abs(x[:, None] - (y + center + offset)) < h[:, None] + j - 1e-9).all(2).any()

    # A full straight approach fits both openings. The pallet's stringer
    # blocks a lateral misalignment and the lower deck blocks a low insertion.
    for distance in np.linspace(1.3, 0, 41):
        assert not overlaps((0, -distance, 0))
    assert overlaps((0.20, 0, 0))
    assert overlaps((0, 0, 0.03))


@pytest.mark.parametrize(
    "key,site,payload,height",
    [
        ("pallet_carrier_robot", "pallet", "stringer_export_pallet", 0.319),
        ("roller_transfer_robot", "handoff", "line_tote", 0.800),
    ],
)
def test_warehouse_handoff(key, site, payload, height):
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    carrier = ra.Place("carrier", detailed(WAREHOUSE[key].build(key)))
    center = carrier.interaction_points()[site]
    assert center[2] == pytest.approx(height)
    load = ra.Place("load", detailed(ra.load(payload)), center)
    world = ra.make_world([carrier, load], dt=0.002)
    before = load.state(world)["body.position"].copy()
    world.step(steps=120)
    np.testing.assert_allclose(load.state(world)["body.position"], before, atol=0.0005)


def test_parcel_and_removable_lid():
    pytest.importorskip("robophysics")
    from roboassets.solids import detailed

    robot = ra.Place("unit", detailed(DELIVERY["parcel_delivery_robot"].build("unit")))
    site = robot.interaction_points()["parcel"]
    parcel = ra.Place("parcel", detailed(ra.load("large_parcel")), site)
    cover = detailed(ACCESSORIES["parcel_robot_lid"].build("lid"))
    lid = ra.Place("lid", cover, site + [0, 0, 0.302])
    world = ra.make_world([robot, lid, parcel], dt=0.002)
    before = {p.name: p.state(world)["body.position"].copy() for p in (robot, lid, parcel)}
    world.step(steps=150)
    for p in (robot, lid, parcel):
        np.testing.assert_allclose(p.state(world)["body.position"], before[p.name], atol=0.0005)


def test_stock_cameras():
    machine = DELIVERY["inventory_scan_robot"].build("unit")
    sensors = ra.Place("robot", machine).interaction_points()
    for i in range(4):
        left, right = sensors[f"left_lens_{i}"], sensors[f"right_lens_{i}"]
        np.testing.assert_allclose(left, right * [-1, 1, 1])
        assert left[2] == pytest.approx(0.744 + i * 0.38)
