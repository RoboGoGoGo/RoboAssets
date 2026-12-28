"""Check complete sweeps, including corners, against the furnished scenes."""

from itertools import pairwise

import numpy as np
import pytest

import roboassets as ra


def _check_route(places, route):
    floor = places[0].bounds[:, :2]
    radius = route["width"] / 2
    points = np.array(route["path"])
    assert radius >= 0.55 and route["task"]
    assert len(points) >= 2
    assert points[0, 1] == pytest.approx(floor[0, 1]) or points[0, 0] == pytest.approx(floor[1, 0])
    assert np.all(points[1:] - radius >= floor[0] - 1e-9)
    assert np.all(points[1:] + radius <= floor[1] + 1e-9)
    obstacles = {p.name: p.bounds for p in places[1:] if p.bounds[0, 2] < 2.0}
    for a, b in pairwise(points):
        assert np.count_nonzero(b - a) == 1  # one axis per leg
        low, high = np.minimum(a, b) - radius, np.maximum(a, b) + radius
        for name, (lo, hi) in obstacles.items():
            overlap = np.minimum(hi[:2], high) - np.maximum(lo[:2], low)
            assert not np.all(overlap > 1e-9), (name, a, b, overlap)
    # Centre of the stop faces the target with at most 200 mm beyond the clear square.
    lo, hi = obstacles[route["target"]][:, :2]
    gap = np.maximum(lo - points[-1], points[-1] - hi)
    assert gap.min() <= 0 and gap.max() <= radius + 0.2


@pytest.mark.parametrize("name", ra.ENVIRONMENTS)
@pytest.mark.parametrize("simulation", [True, False])
@pytest.mark.parametrize("robot", [None, "preset"])
def test_service_route(name, simulation, robot):
    route = ra.service_route(name)
    assert ra.environment_info(name)["access"] == route
    _check_route(ra.place_environment(name, simulation=simulation, robot=robot), route)


def test_obstruction_and_independent_routes():
    route = ra.service_route("fixture_station")
    route["width"] = 3.0
    assert ra.service_route("fixture_station")["width"] == 1.6
    with pytest.raises(AssertionError, match="work_table|inspection_bench|utility_rack"):
        _check_route(ra.place_environment("fixture_station"), route)
