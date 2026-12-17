"""Furnished layouts. Locations are local mm, rotations are quarter turns."""

from math import pi

import numpy as np

from .library import load
from .model import frame
from .scene import Place

_LAYOUTS = {
    "guest_suite": (
        ("wingback_queen", 0, 0, 0, 0),
        ("queen_mattress", 0, 0, 300, 0),
        ("queen_quilt", 0, -290, 500, 0),
        ("sleep_pillow", -360, 715, 500, 0),
        ("sleep_pillow", 360, 715, 500, 0),
        ("night_drawers", -1140, 820, 0, 0),
        ("night_drawers", 1140, 820, 0, 0),
        ("bedside_lamp", -1140, 820, 526, 0),
        ("bedside_lamp", 1140, 820, 526, 0),
        ("double_dresser", -1740, -500, 0, 1),
        ("folded_throw", -1740, -720, 716, 1),
        ("reading_chair", 1570, -620, 0, -1),
        ("floor_reading_lamp", 1600, 30, 0, 0),
    ),
    "studio_lounge": (
        ("left_chaise", -810, 235, 0, 0),
        ("armless_seat", 0, 550, 0, 0),
        ("right_chaise", 810, 235, 0, 0),
        ("coffee_table", 0, -960, 0, 0),
        ("remote_caddy", -314, -960, 428, 0),
        ("television_remote", 0, -960, 428, 0),
        ("mushroom_lamp", 345, -960, 428, 0),
        ("library_bookcase", -1580, -100, 0, 1),
        ("floor_reading_lamp", -1550, 700, 0, 0),
        ("low_credenza", 1600, 75, 0, -1),
        ("paper_lantern", 1600, 565, 526, 0),
        ("folded_throw", 1600, -335, 526, 0),
    ),
    "breakfast_buffet": (
        ("coffee_station", -1470, 0, 0, 0),
        ("batch_brewer", -1600, -80, 900, 0),
        ("napkin_dispenser", -1230, -140, 900, 0),
        ("hot_well_station", -400, 0, 0, 0),
        ("full_hotel_pan", -680, 0, 865, 0),
        ("full_pan_cover", -680, 0, 964, 0),
        ("full_hotel_pan", -120, 0, 865, 0),
        ("buffet_label", -400, -231, 960, 0),
        ("pass_station", 1000, 0, 0, 0),
        ("bread_board", 610, -40, 900, 0),
        ("braided_loaf", 610, -40, 929, 0),
        ("flatware_bin", 1080, -55, 900, 0),
        ("plate_stacker", 1500, -65, 900, 0),
        ("menu_rail", 1000, 100, 1436, 0),
    ),
    "restaurant_kitchen": (
        ("wash_station", -1810, 800, 0, 0),
        ("range_station", -670, 800, 0, 0),
        ("griddle_station", 280, 800, 0, 0),
        ("fryer_station", 1140, 800, 0, 0),
        ("half_hotel_pan", 981, 800, 845, 0),
        ("half_hotel_pan", 1299, 800, 845, 0),
        ("prep_station", -1130, -850, 0, 2),
        ("panini_grill", -1400, -850, 900, 2),
        ("condiment_pump", -865, -850, 900, 2),
        ("pastry_station", 165, -850, 0, 2),
        ("carving_platter", 0, -850, 900, 2),
        ("marble_pound_cake", 500, -850, 900, 2),
        ("dish_return_station", 2000, 800, 0, 0),
    ),
    "inspection_line": (
        ("roller_infeed", -1820, 0, 0, 0),
        ("vision_conveyor", -710, 0, 0, 0),
        ("reject_conveyor", 270, 0, 0, 0),
        ("pack_out", 1350, 0, 0, 0),
        ("line_tote", -1850, 0, 800, 0),
        ("transfer_pallet", -710, 0, 800, 0),
        ("servo_motor", -710, 0, 854, 0),
        ("return_bin", 270, -645, 0, 0),
        ("shaft_tray", 1350, -10, 800, 0),
    ),
    "machine_shop": (
        ("cnc_mill", -1600, 960, 0, 0),
        ("surface_grinder", 0, 960, 0, 0),
        ("pillar_drill", 1280, 960, 0, 0),
        ("gantry_inspector", -1460, -890, 0, 2),
        ("pallet_shuttle", 0, -890, 0, 2),
        ("inspection_coupon", 370, -890, 800, 0),
        ("pack_out", 1350, -890, 0, 2),
        ("motor_tray", 1160, -890, 800, 0),
        ("conveyor_drive", 1660, -890, 800, 0),
    ),
    "slide_assembly": (
        ("twin_way_rail", 0, 110, 0, 0),
        ("twin_way_fence", -155, 110, 12, 0),
        ("twin_way_cradle", 40, 110, 12, 0),
        ("quad_way_rail", 0, -55, 0, 0),
        ("quad_way_idler", -60, -55, 12, 0),
        ("quad_way_sensor", 135, -55, 12, 0),
        ("flat_way_rail", 0, -220, 0, 0),
        ("flat_way_nozzle", 0, -220, 12, 0),
    ),
    "drive_assembly": (
        ("test_arbor", -150, 0, 0, 0),
        ("drive_spacer", -150, 0, 16, 0),
        ("belt_sheave", -150, 0, 28, 0),
        ("drive_collar", -150, 0, 69, 0),
        ("bench_arbor", 0, 0, 0, 0),
        ("output_flange", 0, 0, 16, 0),
        ("timing_drum", 0, 0, 45, 0),
        ("clutch_arbor", 140, 0, 0, 0),
        ("jaw_clutch", 140, 0, 16, 0),
        ("pump_rotor", 0, -134, 0, 0),
        ("chain_driver", 98, -134, 0, 0),
        ("thrust_plate", -98, -134, 0, 0),
    ),
}
ENVIRONMENTS = tuple(_LAYOUTS)


def place_environment(name, center=(0, 0, 0), *, yaw=0.0, prefix=""):
    """Place independent bodies with unique instance IDs, in metres and radians."""
    root = frame(center, yaw)
    result = []
    counts = {}
    for key, x, y, z, turns in _LAYOUTS[name]:
        counts[key] = counts.get(key, 0) + 1
        label = key if counts[key] == 1 else f"{key}_{counts[key]}"
        asset = load(key)
        if asset.movable:
            asset = load(key, fidelity="L1")
        result.append(
            Place(
                prefix + label,
                asset,
                (root @ np.array([x / 1000, y / 1000, z / 1000, 1]))[:3],
                yaw + turns * pi / 2,
            )
        )
    return tuple(result)
