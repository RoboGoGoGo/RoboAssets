"""One measured service approach per furnished layout, in local floor coordinates."""

# Target instance, clear width and centre line in mm, and the handoff task.
# Each route starts at an open cutaway edge with the installed robots at rest.
_ROUTES = {
    "guest_suite": (
        "piano_bench_1100mm",
        1300,
        ((3800, -2050), (0, -2050)),
        "Deliver fresh linen to the bench at the foot of the bed.",
    ),
    "studio_lounge": (
        "coffee_table",
        1100,
        ((-1100, -2400), (-1100, -250), (0, -250)),
        "Collect the remote control from the coffee table.",
    ),
    "breakfast_buffet": (
        "hot_well_station",
        1450,
        ((775, -3000), (775, 1125), (-375, 1125)),
        "Bring a fresh tray to the hot counter between services.",
    ),
    "restaurant_kitchen": (
        "prep_station",
        1600,
        ((3600, 300), (-1150, 300), (-1150, 100)),
        "Deliver ingredients to the prep station from the side aisle.",
    ),
    "inspection_line": (
        "vision_conveyor",
        1600,
        ((-550, -3000), (-550, -450)),
        "Collect a sample from the stopped inspection conveyor.",
    ),
    "machine_shop": (
        "surface_grinder",
        1550,
        ((4800, 1675), (1675, 1675), (1675, 1325), (-725, 1325)),
        "Deliver a batch of blanks to the grinder.",
    ),
    "slide_assembly": (
        "inspection_bench",
        1600,
        ((3600, 950), (1550, 950)),
        "Bring assembled slides to the inspection bench.",
    ),
    "drive_assembly": (
        "work_table",
        1600,
        ((3600, 750), (200, 750)),
        "Restock the spindle worktable from the cross aisle.",
    ),
    "fixture_station": (
        "work_table",
        1600,
        ((3600, 700), (-150, 700)),
        "Exchange fixture trays at the cobot table.",
    ),
    "positioning_bench": (
        "work_table",
        1600,
        ((3600, 700), (300, 700)),
        "Bring a gauge to the teaching station.",
    ),
    "apartment_entry": (
        "shoe_bench",
        1300,
        ((750, -1800), (750, 400), (0, 400)),
        "Leave a small delivery beside the shoe bench.",
    ),
    "reading_room": (
        "loveseat",
        1300,
        ((3000, 100), (0, 100)),
        "Deliver books to the reading seat.",
    ),
    "supermarket_aisle": (
        "gondola_bay_2",
        1450,
        ((3600, -725), (125, -725), (125, 1325), (625, 1325)),
        "Replenish the second grocery bay from the end of the aisle.",
    ),
    "chilled_aisle": (
        "drink_chiller",
        1600,
        ((3000, 250), (750, 250)),
        "Restock drinks from the aisle in front of the cold cases.",
    ),
    "market_checkout": (
        "scanner_island",
        1600,
        ((3600, -1000), (100, -1000)),
        "Supply bags and receipt rolls to the checkout.",
    ),
    "loading_dock": (
        "two_deck_half_pallet",
        1600,
        ((0, -3600), (0, -1750)),
        "Check the pallet label with the forklift parked.",
    ),
    "bus_interchange": (
        "bus_shelter",
        1600,
        ((-4100, -5400), (-4100, -3950)),
        "Deliver supplies to the passenger shelter.",
    ),
    "delivery_yard": (
        "parcel_van",
        2400,
        ((100, -6000), (100, -4650)),
        "Transfer outbound parcels to the van.",
    ),
    "neighborhood_market": (
        "drink_chiller",
        1300,
        ((3700, 650), (1900, 650), (1900, 1100)),
        "Bring a beverage order to the chiller.",
    ),
    "studio_apartment": (
        "coffee_table",
        1600,
        ((2550, -2800), (2550, -950)),
        "Collect dishes from the lounge table.",
    ),
    "freight_terminal": (
        "pack_out",
        1600,
        ((-1050, -6600), (-1050, -3200), (-1350, -3200)),
        "Deliver empty cartons to the packing line.",
    ),
    "home_kitchen": (
        "cabinet_5",
        1600,
        ((3800, -650), (2350, -650)),
        "Replenish supplies at the end of the cabinet run.",
    ),
    "galley_kitchen": (
        "sink",
        1600,
        ((3600, -600), (-150, -600)),
        "Collect used cookware at the sink between the counters.",
    ),
    "corner_kitchen": (
        "sink",
        1600,
        ((-500, -2800), (-500, 1000)),
        "Deliver a dish rack to the sink.",
    ),
    "vacuum_apartment": (
        "coffee_table",
        1600,
        ((350, -2800), (350, -900)),
        "Collect dishes from the table with the vacuum parked.",
    ),
    "robot_cafe": (
        "pass_station",
        1600,
        ((-1150, -3000), (-1150, 1150), (1100, 1150)),
        "Pick up a completed order at the serving pass.",
    ),
    "hybrid_meeting_room": (
        "low_credenza",
        1100,
        ((3000, 900), (1550, 900), (1550, 1550), (1050, 1550)),
        "Collect meeting supplies from the credenza.",
    ),
    "hotel_robot_lobby": (
        "reception_desk",
        1600,
        ((-750, -3000), (-750, 550)),
        "Take a luggage delivery to reception.",
    ),
    "delivery_warehouse": (
        "packing_bench",
        1600,
        ((-1150, -3600), (-1150, 450), (-1850, 450), (-1850, 1750)),
        "Bring outgoing orders to the packing bench.",
    ),
    "turning_cell": (
        "stock_carousel",
        1600,
        ((1400, -3000), (1400, -950)),
        "Restock the carousel with the transfer arm parked.",
    ),
    "music_studio": (
        "stage_piano",
        1450,
        ((-975, -2800), (-975, -725)),
        "Deliver a keyboard case to the piano.",
    ),
    "gripper_lab": (
        "metrology_island",
        1600,
        ((3600, -150), (1800, -150)),
        "Bring inspection samples to the metrology island.",
    ),
    "tomato_greenhouse": (
        "folding_field_table",
        1600,
        ((3400, 450), (400, 450)),
        "Take a harvest tray to the field table.",
    ),
    "espresso_bar": (
        "espresso_island",
        1600,
        ((3600, -650), (1500, -650)),
        "Collect drinks at the end of the coffee counter.",
    ),
    "terrain_lab": (
        "gait_timing_gate",
        1600,
        ((3600, 1000), (1550, 1000)),
        "Bring a calibration kit to the timing gate.",
    ),
    "rov_launch_bay": (
        "rov_service_cradle",
        1600,
        ((50, -3000), (50, -1650)),
        "Deliver inspection tools to the vehicle cradle.",
    ),
    "pump_room": (
        "centrifugal_pump",
        1600,
        ((3600, -850), (1700, -850)),
        "Bring service tools to the pump skid.",
    ),
    "rooftop_inspection": (
        "roof_access",
        1550,
        ((-925, -2200), (-925, -275)),
        "Carry the flight kit to the roof access point.",
    ),
    "clinic_ward": (
        "entry_console",
        1300,
        ((3000, 0), (1500, 0), (1500, 800), (750, 800)),
        "Leave a clean instrument tray on the entry console.",
    ),
    "parts_stockroom": (
        "packing_bench",
        2400,
        ((-800, -3600), (-800, 850)),
        "Take picked parts to the packing bench.",
    ),
    "electronics_lab": (
        "robot_cell_plinth",
        1600,
        ((3600, -1950), (200, -1950)),
        "Supply circuit boards to the dual-arm station.",
    ),
    "palletizing_cell": (
        "operator_pedestal",
        1800,
        ((1600, -3600), (1600, -1450)),
        "Deliver job paperwork to the operator station.",
    ),
    "tug_dispatch": (
        "stringer_export_pallet",
        2000,
        ((1450, -3600), (1450, -2200)),
        "Collect a shipment at the pallet staging area.",
    ),
    "tote_transfer": (
        "roller_infeed",
        1600,
        ((-1300, -3000), (-1300, -1500)),
        "Supply empty totes to the roller infeed.",
    ),
}


def service_route(name):
    """Return a fresh route for the default environment, with distances in metres.

    Width is the side of the clear square swept along the path up to 2 m high.
    Recheck clearances after moving equipment, resizing assets or changing poses.
    """
    target, width, points, task = _ROUTES[name]
    return {
        "target": target,
        "width": width / 1000,
        "path": [[x / 1000, y / 1000] for x, y in points],
        "task": task,
    }
