"""Furnished layouts. Locations are local mm, rotations are quarter turns."""

from math import pi

import numpy as np

from . import furnished
from .access import service_route
from .dynamics import bind_dynamics, simulation_asset
from .flooring import THICKNESS
from .kitchens import KITCHENS, cabinet_options
from .library import load, search
from .model import frame
from .robot_rooms import APPROACHES, ROOMS
from .robots import ROBOT_IDS
from .room_notes import DESCRIPTIONS
from .scene import Place
from .variants import create, design_for
from .workcells import STATIONS


def _stock(x, y, pitch, shelves):
    """Facing rows on the front edge of a bay, from the lowest shelf up."""
    for i, (key, count, spacing) in enumerate(shelves):
        for j in range(count):
            yield key, x + (j - (count - 1) / 2) * spacing, y, 160 + i * pitch, 0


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
        ("double_dresser", -2270, -500, 0, 1),
        ("folded_throw", -2270, -720, 716, 1),
        ("reading_chair", 2640, -620, 0, -1),
        ("floor_reading_lamp", 2670, 30, 0, 0),
    ),
    "studio_lounge": (
        ("left_chaise", -810, 235, 0, 0),
        ("armless_seat", 0, 550, 0, 0),
        ("right_chaise", 810, 235, 0, 0),
        ("coffee_table", 0, -1950, 0, 0),
        ("remote_caddy", -314, -1950, 428, 0),
        ("television_remote", 0, -1950, 428, 0),
        ("mushroom_lamp", 345, -1950, 428, 0),
        ("library_bookcase", -2330, -100, 0, 1),
        ("floor_reading_lamp", -2300, 700, 0, 0),
        ("low_credenza", 2270, 75, 0, -1),
        ("paper_lantern", 2270, 565, 526, 0),
        ("folded_throw", 2270, -335, 526, 0),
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
    "fixture_station": (
        ("grid_plate", -115, 0, 6, 0),
        *(("tower_stud", x, y, 0, 0) for x in (-155, -75) for y in (-40, 40)),
        *(("square_washer", x, y, 14, 0) for x in (-155, -75) for y in (-40, 40)),
        *(("square_nut", x, y, 17, 0) for x in (-155, -75) for y in (-40, 40)),
        ("frame_plate", 55, 0, 6, 0),
        *(("locating_stud", x, y, 0, 0) for x in (15, 95) for y in (-40, 40)),
        ("bridge_plate", 0, -138, 0, 0),
        ("tee_plate", -128, -138, 0, 0),
        ("bearing_block", 128, -160, 0, 0),
        ("wing_nut", 128, -112, 0, 0),
    ),
    "positioning_bench": (
        ("prep_station", 0, 0, 0, 0),
        ("cross_feed_table", -364, -140, 900, 0),
        ("linear_actuator", 237, -152, 900, 0),
        ("optical_stage", -410, 101, 900, 0),
        ("roller_saddle", -93, 138, 900, 0),
        ("rack_feed", 311, 119, 900, 0),
        ("grid_plate", -69, -123, 900, 0),
    ),
    "apartment_entry": (
        ("shoe_bench", 0, 1313, 0, 0),
        ("entry_console", 1470, 1270, 0, 0),
        ("mushroom_lamp", 1760, 1270, 760, 0),
        ("valet_tray", 1245, 1270, 760, 0),
        ("standing_lantern", -1760, -1260, 0, 0),
    ),
    "reading_room": (
        ("library_bookcase", -2050, 1770, 0, 0),
        ("reading_chair", 1965, 1300, 0, 0),
        ("floor_reading_lamp", 2525, 1350, 0, 0),
        ("loveseat", 0, 1206, 0, 0),
        ("coffee_table", 0, -1366, 0, 0),
        ("folded_throw", -234, -1366, 428, 0),
        ("paper_lantern", 314, -1366, 428, 0),
    ),
    "supermarket_aisle": (
        ("gondola_bay", -610, 310, 0, 0),
        ("gondola_bay", 610, 310, 0, 0),
        *_stock(
            -610,
            152,
            354,
            (
                ("basmati_rice", 6, 188),
                ("cake_flour", 7, 161),
                ("corn_flakes", 5, 222),
                ("bran_clusters", 6, 193),
                ("breakfast_tea", 7, 162),
            ),
        ),
        *_stock(
            610,
            152,
            354,
            (
                ("penne", 8, 143),
                ("spaghetti", 3, 351),
                ("brown_sugar", 9, 126),
                ("espresso_beans", 7, 159),
                ("table_salt", 10, 111),
            ),
        ),
        ("store_trolley", -732, -822, 0, 1),
        ("paper_grocery_bag", 428, -436, 0, 0),
    ),
    "chilled_aisle": (
        ("dairy_chiller", -666, 350, 0, 0),
        ("drink_chiller", 750, 350, 0, 0),
        *_stock(
            -666,
            182,
            360,
            (
                ("egg_dozen", 4, 340),
                ("yogurt_four_pack", 9, 150),
                ("tofu_pack", 8, 170),
                ("almond_drink", 12, 110),
                ("heavy_cream", 10, 134),
            ),
        ),
        *_stock(
            750,
            215,
            475,
            (
                ("spring_water_pack", 3, 378),
                ("lemon_soda", 4, 291),
                ("sparkling_water", 5, 232),
                ("iced_coffee", 6, 184),
            ),
        ),
        ("hand_basket", 680, -633, 0, 0),
    ),
    "market_checkout": (
        ("checkout_belt", -1160, 0, 0, 0),
        ("scanner_island", 115, 0, 0, 0),
        ("register_stand", 1010, 0, 0, 0),
        ("bag_rack", 1910, 0, 0, 0),
        ("card_reader", 1215, -166, 905, 0),
        ("receipt_printer", 750, 90, 905, 0),
        ("cash_tray", 811, -148, 905, 0),
        ("shopping_divider", -987, 0, 884, 1),
        ("corn_flakes", -1840, 32, 884, 0),
        ("pineapple_juice", -1470, 97, 884, 0),
        ("brown_sugar", -1470, -88, 884, 0),
        ("egg_dozen", -687, 0, 884, 0),
        ("cheddar_block", 115, 0, 892, 0),
        ("store_trolley", -1280, -1030, 0, 1),
        ("counter_stool", 1080, 839, 0, 0),
    ),
    "loading_dock": (
        ("cabover_chassis", 0, 2020, 0, 0),
        ("flat_deck_module", 1075, 2020, 1200, 0),
        ("stringer_export_pallet", 200, 2020, 1505, 0),
        ("stringer_export_pallet", 2065, 2020, 1505, 0),
        ("warehouse_forklift", 1190, -1400, 0, 0),
        ("stringer_export_pallet", -1450, -1400, 0, 0),
        ("pallet_stacker", -2830, -1390, 0, 1),
    ),
    "bus_interchange": (
        ("city_bus", -250, 0, 0, 0),
        ("bus_shelter", -1940, 3310, 0, 2),
        ("park_bench", 1230, 3120, 0, 2),
        ("park_bench", 3370, 3120, 0, 2),
        *(("bollard", x, 2030, 0, 0) for x in range(-4800, 4801, 1200)),
        ("airport_taxi", 2610, -3500, 0, 0),
        ("city_hatchback", -3140, -3500, 0, 0),
    ),
    "delivery_yard": (
        ("bonnet_chilled_box", -1060, 4110, 0, 0),
        ("crew_cab_utility_body", -1060, 905, 0, 0),
        ("parcel_van", -845, -2240, 0, 0),
        ("yard_forklift", 4770, 2800, 0, 1),
        ("baggage_dolly", 4680, -1980, 0, 1),
    ),
}


def _section(layout, dx, dy, **offsets):
    """Translate an existing group before assigning globally unique instance IDs."""
    for key, x, y, z, turns in _LAYOUTS[layout]:
        shift_x, shift_y = offsets.get(key, (dx, dy))
        yield key, x + shift_x, y + shift_y, z, turns


_LAYOUTS["neighborhood_market"] = (
    *_section("supermarket_aisle", -1550, 1780, store_trolley=(-1760, 2005)),
    *_section("chilled_aisle", 1250, 1780, hand_basket=(2110, 2100)),
    *_section("market_checkout", -625, -1270),
    ("storefront_bay", -3160, 1140, 0, 1),
    ("glass_slider", -3160, -1340, 0, 1),
    ("plain_wall", -2470, 2730, 0, 0),
    ("notice_wall", -1270, 2730, 0, 0),
    ("clerestory_bay", 230, 2730, 0, 0),
    ("studio_bay", 2330, 2730, 0, 0),
    ("express_kiosk", 2400, -1260, 0, 1),
    ("produce_scale", 2400, -505, 0, 1),
    ("hand_basket", 2400, -505, 910, 1),
)
_LAYOUTS["studio_apartment"] = (
    ("studio_oak_floor", 0, 0, -THICKNESS, 0),
    ("wainscot_wall", -3000, 2620, 0, 0),
    ("picture_bay", -1500, 2620, 0, 0),
    ("batten_wall", 0, 2620, 0, 0),
    ("french_bay", 1350, 2620, 0, 0),
    ("french_bay", 2850, 2620, 0, 0),
    ("panel_door", -3675, 1890, 0, 1),
    ("mirror_wall", -3675, 750, 0, 1),
    ("kitchen_storage_wall", -3675, -1050, 0, 1),
    ("spindle_single", -1650, 1290, 0, 0),
    ("single_mattress", -1650, 1290, 300, 0),
    ("single_quilt", -1650, 1000, 462, 0),
    ("sleep_pillow", -1650, 1980, 462, 0),
    ("night_drawers", -852, 2145, 0, 0),
    ("bedside_lamp", -852, 2145, 526, 0),
    ("library_bookcase", -213, 1550, 0, 1),
    ("library_bookcase", -213, 620, 0, 1),
    ("loveseat", 1720, 1660, 0, 0),
    ("reading_chair", 3030, 1110, 0, -1),
    ("floor_reading_lamp", 3020, 1940, 0, 0),
    ("coffee_table", 2080, 135, 0, 0),
    ("television_remote", 2080, 115, 428, 0),
    ("folded_throw", 1750, 135, 428, 0),
    ("wash_station", -3050, -850, 0, 1),
    ("prep_station", -3050, -2110, 0, 1),
    ("panini_grill", -3050, -2440, 900, 1),
    ("batch_brewer", -3050, -1820, 900, 1),
    ("pastry_station", -1330, -1900, 0, 1),
    ("counter_stool", -460, -2150, 0, -1),
    ("cutting_board", -1330, -1780, 900, 1),
    ("bowl", -1350, -2230, 900, 0),
    ("kitchen_towel", -1330, -1440, 900, 0),
    ("rg_mobile_duo", 1300, -1180, 0, 0),
    ("rice_box", -3070, -2480, 215, 1),
    ("crackers", -3070, -2310, 215, 1),
    ("cereal", -3070, -2100, 215, 1),
    ("oats", -3070, -1880, 215, 1),
    ("coffee_tin", -3060, -1700, 215, 1),
    ("dish_soap", -3030, -780, 215, 1),
    ("sponge", -3030, -945, 215, 1),
    ("tomato", -1530, -1800, 900, 1),
    ("garlic", -1550, -1900, 900, 1),
    ("olive_oil", -1510, -2070, 900, 1),
    ("salt_jar", -1510, -2210, 900, 1),
    ("pbr_swivel_peeler", -1120, -1820, 900, 0),
    ("cold_brew_glass", 2370, 125, 428, 0),
    ("side_plate", 2200, 279, 428, 0),
    ("pbr_bagel", 2380, 280, 428, 0),
)
_LAYOUTS["freight_terminal"] = (
    *_section("loading_dock", -4770, 2110),
    *_section("delivery_yard", 4260, -460),
    *_section("inspection_line", -4110, -3210),
    ("aisle_endcap", -8310, -2630, 0, 1),
    ("stocking_trolley", -7100, -3450, 0, 0),
    ("stringer_export_pallet", -6960, -1970, 0, 0),
    *(("bollard", x, -1050, 0, 0) for x in (-7650, -6090, -4530, -2970)),
)
furnished.homes(_LAYOUTS)
furnished.benches(_LAYOUTS)
furnished.restaurants(_LAYOUTS)
furnished.markets(_LAYOUTS)
furnished.production(_LAYOUTS)
furnished.transport(_LAYOUTS)
_LAYOUTS.update(KITCHENS)
_LAYOUTS.update(ROOMS)
_LAYOUTS.update(STATIONS)
ENVIRONMENTS = tuple(_LAYOUTS)


# Signed axle travel in metres. Loads are separate physical instances.
_CARTON = "large_parcel parcel_robot_lid"
TRAVEL = {
    "guest_suite": ("Serve breakfast", 0.62, "cup cup_2 butter_waffle berry_tart"),
    "breakfast_buffet": (
        "Approach table",
        0.49,
        "iced_cupcake iced_cupcake_2 chocolate_eclair toast_rack_2",
    ),
    "restaurant_kitchen": ("Leave pass", 0.67, "serving_cloche berry_tart raspberry_mousse"),
    "apartment_entry": ("Deliver parcel", 0.52, _CARTON),
    "reading_room": ("Move forward", 0.48, ""),
    "supermarket_aisle": ("Scan shelves", -1.54, ""),
    "loading_dock": ("Withdraw forks", -0.9, ""),
    "bus_interchange": ("Sweep lane", 2.1, ""),
    "delivery_yard": ("Approach van", -0.42, _CARTON),
    "neighborhood_market": ("Scan aisle", 0.95, ""),
    "freight_terminal": ("Move pallet", 1.45, "stringer_export_pallet_5 banded_freight_crate_5"),
    "clinic_ward": ("Return to counter", -1.39, "instrument_tray_2 pulse_monitor wire_tote_2"),
    "tug_dispatch": ("Tow cart", 1.25, "tow_wagon order_tote order_tote_2"),
}


def robot_setups(name):
    """Map optional robot instances to the independent objects they support."""
    units = {key: () for key, *_ in _LAYOUTS[name] if key in ROBOT_IDS}
    for unit, _, cargo in APPROACHES.get(name, ()):
        units[unit] = cargo
    # The towed wagon supports its own load and remains on the floor.
    if name in TRAVEL and name != "tug_dispatch":
        (unit,) = units
        units[unit] = tuple(TRAVEL[name][2].split())
    # These pieces rest on the machine's own deck, above the bare plinth.
    onboard = {
        "inspection_line": ("inspection_coupon",),
        "machine_shop": ("sealed_drive_case", "sealed_drive_case_2", "sealed_drive_case_3"),
        "electronics_lab": ("circuit_board_2", "inspection_coupon"),
        "tomato_greenhouse": ("vented_produce_lug",),
        "tote_transfer": ("line_tote",),
    }
    if name in onboard:
        (unit,) = units
        units[unit] = onboard[name]
    return units


def environment_info(name):
    """Return the demo description, service approach and available robot presets."""
    return {
        "description": DESCRIPTIONS[name],
        "access": service_route(name),
        "robots": [key for key, *_ in _LAYOUTS[name] if key in ROBOT_IDS],
    }


def place_environment(
    name, center=(0, 0, 0), *, yaw=0.0, prefix="", widths_mm=None, simulation=True, robot=None
):
    """Place independent bodies with unique instance IDs, in metres and radians.

    By default the room contains furnishings and equipment only. Select an
    available robot by ID or use robot="preset" for the full demonstration,
    including any carried objects. Set simulation=False for L0 fixtures.
    widths_mm maps local instance names (before prefix) to integer widths.
    Resizing keeps the layout's anchors and names. Check support and clearance
    if a new footprint or height affects neighbouring objects.
    """
    setups = robot_setups(name)
    if robot is not None and robot != "preset" and robot not in setups:
        raise ValueError(f"Unknown robot preset for {name}: {robot}")
    omit = {
        instance
        for unit, cargo in setups.items()
        if robot not in ("preset", unit)
        for instance in (unit, *cargo)
    }
    root = frame(center, yaw)
    widths = {} if widths_mm is None else dict(widths_mm)
    result = []
    counts = {}
    for key, x, y, z, turns in _LAYOUTS[name]:
        counts[key] = counts.get(key, 0) + 1
        label = key if counts[key] == 1 else f"{key}_{counts[key]}"
        if key.startswith("refrigerator_") and name in KITCHENS:
            label = "refrigerator"  # Preserve the room instance across appliance choices.
        # Count before filtering so other instances keep their original IDs.
        if label in omit:
            continue
        design = design_for(key)
        if key == "cabinet" and name in KITCHENS:
            asset = create(key, **cabinet_options(name, label))
        elif simulation and design.motion != "free":
            asset = simulation_asset(key)
        else:
            asset = load(key, fidelity="L1" if design.motion == "free" else "L0")
        if label in widths:
            width = widths.pop(label)
            if not design.widths_mm:
                raise ValueError(f"{label} has no adjustable width")
            if type(width) is not int:
                raise ValueError(f"{label} requires an integer width in mm")
            asset = bind_dynamics(create(design.key, width_mm=width, fidelity=asset.fidelity))
        result.append(
            Place(
                prefix + label,
                asset,
                (root @ np.array([x / 1000, y / 1000, z / 1000, 1]))[:3],
                yaw + turns * pi / 2,
            )
        )
    if widths:
        raise ValueError(f"Unknown width override in {name}: {next(iter(widths))}")
    return tuple(result)


def place_truck(chassis, body, center=(0, 0, 0), *, yaw=0.0, prefix=""):
    """Seat a removable body on a chassis. Center and yaw refer to the chassis.

    Return two independent L1 placements. The deck stops constrain horizontal
    travel by contact. There is no lock or joint between the two bodies.
    """

    if chassis not in {e.name for e in search(family="truck_chassis")}:
        raise ValueError("Choose a truck chassis")
    if body not in {e.name for e in search(family="truck_bodies")}:
        raise ValueError("Choose a truck body")
    base = Place(prefix + chassis, load(chassis, fidelity="L1"), center, yaw)
    module = load(body, fidelity="L1")
    deck = next(p for p in module.parts if p.name == "deck")
    offset = np.array([deck.center[0], deck.center[1], module.bounds[0, 2]])
    location = base.interaction_points()["mount"] - base.root[:3, :3] @ offset
    return base, Place(prefix + body, module, location, yaw)
