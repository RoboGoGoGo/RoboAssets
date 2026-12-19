from math import cos, pi, sin, tan

import numpy as np
import pytest

import roboassets as ra


def test_all_road_vehicles_reverse_exactly():
    assert len(set(ra.ROAD_IDS)) == 70
    for name in ra.ROAD_IDS:
        start = ra.Place("vehicle", ra.load(name, fidelity="L1"), (1, 2, 0.35), 0.76)
        car = ra.Vehicle(start)
        assert len(car.wheels) == (
            6 if name.startswith("tandem_") or name == "intercity_coach" else 4
        )
        assert all(len(w.members) == 3 for w in car.wheels)
        straight = car.drive(3)
        np.testing.assert_allclose(straight.center, (1 - 3 * cos(0.76), 2 - 3 * sin(0.76), 0.35))
        assert straight.asset is start.asset
        for wheel in car.wheels:
            assert wheel.roll == pytest.approx(-3 / wheel.radius)
        turn = car.drive(6, 0.4)
        assert turn.yaw == pytest.approx(start.yaw + 6 * tan(0.4) / car.wheelbase)
        left, right = car.wheels[:2]
        assert left.center[1] < 0 < right.center[1]
        assert left.steering > 0.4 > right.steering > 0
        assert abs(left.roll) < abs(right.roll)
        assert all(w.steering == 0 for w in car.wheels[2:])
        for w in car.wheels:
            np.testing.assert_allclose(
                w.transform @ np.r_[w.center, 1], np.r_[w.center, 1], atol=1e-12
            )
        car.drive(-6, 0.4)
        np.testing.assert_allclose(car.drive(-3).root, start.root, atol=1e-12)
        for w in car.wheels:
            np.testing.assert_allclose(w.transform, np.eye(4), atol=1e-12)


def test_car_path_and_steering_limits():
    car = ra.Vehicle(ra.Place("car", ra.load("family_sedan")))
    start = car.place
    car.drive(0, -0.3)
    assert car.place == start
    assert car.wheels[0].steering < 0
    # Same reference maneuver used in Studio's geometry tests.
    car.drive(4, 0.35)
    np.testing.assert_allclose(car.place.center, (-3.64896593257416, -1.69290184574041, 0))
    assert car.place.yaw == pytest.approx(0.50771739016138)
    assert car.wheels[0].roll == pytest.approx(-11.81796051125639)
    car.drive(-4, 0.35)
    r = car.wheelbase / tan(0.4)
    car.drive(r * pi / 2, 0.4)
    np.testing.assert_allclose(car.place.center, (car.rear - r, -r - car.rear, 0))
    previous = car.place
    for d, s in [(float("nan"), 0), (float("inf"), 0), (1, -1), (1, float("nan"))]:
        with pytest.raises(ValueError):
            car.drive(d, s)
        assert car.place is previous
    for name in ("flat_deck_module", "warehouse_forklift", "panda_arm"):
        with pytest.raises(ValueError):
            ra.Vehicle(ra.Place("other", ra.load(name)))


def test_driven_visuals_follow_body_and_wheels():
    pytest.importorskip("robographics")
    start = ra.Place("truck", ra.load("tandem_water_body"))
    truck = ra.Vehicle(start)
    views = ra.Visuals([start])
    pieces = views._groups["truck.body"]
    parts = [p for p in start.asset.parts if p.visible]
    truck.drive(5, -0.24)
    views.set_vehicle(truck)
    offsets = {key: w.transform for w in truck.wheels for key in w.members}
    for part, (live, local) in zip(parts, pieces, strict=True):
        np.testing.assert_allclose(
            live, truck.place.root @ offsets.get(part.name, np.eye(4)) @ local, atol=1e-12
        )
    with pytest.raises(ValueError):
        views.set_vehicle(ra.Vehicle(ra.Place("truck", ra.load("family_sedan"))))
