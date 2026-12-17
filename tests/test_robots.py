"""Exercise robot assets without depending on a renderer or an archive build."""

from math import pi

import numpy as np
import pytest

import roboassets as ra
from roboassets.robots import CLEANING, SERVICE, drive, wheel_angles

MOBILE = {**SERVICE, **CLEANING}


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
