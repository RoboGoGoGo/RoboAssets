"""Check installed seats against the work or dining surface they serve."""

import pytest

import roboassets as ra

# Front is local -Y. Check the installed back rail as well as the transform.
_TABLES = {
    "classroom_chair": {"conference_table"},
    "spindle_chair": {"breakfast_table", "dining_table", "bistro_table"},
}
_COUNTERS = {
    "inspection_line": "electronics_bench",
    "slide_assembly": "electronics_bench",
    "drive_assembly": "operator_pedestal",
    "fixture_station": "work_table",
    "positioning_bench": "work_table",
    "market_checkout": "register_stand",
    "neighborhood_market": "register_stand",
    "studio_apartment": "pastry_station",
    "home_kitchen": "cabinet",
    "gripper_lab": "work_table",
    "espresso_bar": "espresso_island",
    "terrain_lab": "folding_field_table",
    "rov_launch_bay": "pilot_console",
    "electronics_lab": "electronics_bench",
}


def _faces(seat, surface, max_distance):
    # Distance from seat centre to the front edge along its sight line.
    right, forward = seat.root[:2, 0], -seat.root[:2, 1]
    low, high = surface.bounds[:, :2]
    delta = (low + high) / 2 - seat.center[:2]
    half = (high - low) / 2
    distance = forward @ delta - abs(forward) @ half
    return abs(right @ delta) <= abs(right) @ half and 0.28 <= distance <= max_distance


@pytest.mark.parametrize("name", ra.ENVIRONMENTS)
def test_chairs_face_tables_and_worktops(name):
    room = ra.place_environment(name)
    for seat in room:
        kind = seat.asset.name
        if kind == "counter_stool":
            targets = {_COUNTERS[name]}
            # Keep the island's two stools pulled back for drawer travel.
            reach = 0.66 if name == "home_kitchen" else 0.52
        elif kind in _TABLES:
            targets = _TABLES[kind]
            reach = 0.40
        else:
            continue
        rail = max((p for p in seat.asset.parts if p.visible), key=lambda p: p.center[2])
        assert rail.center[1] > 0
        assert any(_faces(seat, p, reach) for p in room if p.asset.name in targets), (
            name,
            seat.name,
            targets,
        )


def test_boarding_area_faces_the_bus():
    room = ra.place_environment("bus_interchange")
    bus = next(p for p in room if p.name == "city_bus")
    for seat in room:
        if seat.asset.name in {"park_bench", "bus_shelter"}:
            assert _faces(seat, bus, 2.5), seat.name
