"""Robot stations with compatible equipment and independently usable loads."""

from .flooring import THICKNESS
from .furnished import _electronics, _stores
from .grasp_lab import NEST, RAIL, SLAB, STAND
from .handling import LEVELS
from .music import STAND_HEIGHT
from .recording import SHELVES
from .robot_rooms import shell
from .robots import load_robot
from .robots.assistant import WRIST_Y
from .robots.cylindrical import DROP, PICK
from .robots.polar import REACH, SEAT
from .toolroom import HOLDER_BASE, POCKETS, RACK_TOP, TOOLS
from .turning import AXIS, BED, CHUCK_RADIUS, HEAD, PITCH, POCKET, TABLE


def _ward():
    return (
        *shell(
            "ward_vinyl_floor",
            "utility_wall curtained_bay tile_wall service_door",
            "plain_wall picture_bay tile_wall",
        ),
        ("adjustable_care_bed", -1334, 701, 0, 0),
        ("overbed_table", -975, 205, 0, 0),
        ("nurse_call", -1169, 144, 1095, 0),
        ("cup", -736, 277, 1095, 0),
        ("bedside_table", -2256, 1526, 0, 0),
        ("hand_sanitizer", -2121, 1464, 563, 0),
        ("patient_pager", -2365, 1549, 563, 0),
        ("monitor_trolley", -2182, 678, 0, 0),
        ("walking_frame", -2425, -1094, 0, 1),
        ("privacy_screen", -216, 1179, 0, 1),
        ("manual_wheelchair", 2435, -1603, 0, -1),
        ("entry_console", 747, 1651, 0, 0),
        ("instrument_tray", 525, 1651, 760, 0),
        ("portable_ecg", 955, 1651, 760, 1),
        ("wire_tote", 491, 1651, 389.5, 0),
        ("clinic_courier_robot", 488, -714, 0, 0),
        ("instrument_tray", 488, -723, 560, 0),
        ("pulse_monitor", 488, -722, 571, 1),
        ("wire_tote", 488, -723, 323, 0),
        ("workshop_trolley", 2400, 1040, 0, 1),
        ("instrument_tray", 2400, 1040, 858, 1),
        ("wire_tote", 2400, 1040, 483, 1),
    )


def _stockroom():
    x, y = -3880, 485
    yield from shell(
        "warehouse_floor",
        "plain_wall pass_through_bay utility_wall clerestory_bay service_door studio_bay",
        "utility_wall transom_bay studio_bay mullion_bay",
    )
    yield "indexed_stock_rack", x, y, 0, 1
    for level, loads in enumerate(
        (
            ("line_tote", "return_crate"),
            ("relay_tray", "bearing_tray", "wire_tote"),
            ("parcel", "stock_cartridge", "small_parcel"),
            ("service_caddy", "small_parts_hopper", "replenishment_bin"),
            ("inspection_tote", "shaft_tray"),
        )
    ):
        for i, unit in enumerate(loads):
            offset = 1150 * ((i + 0.5) / len(loads) - 0.5)
            forward = 120 if unit == "stock_cartridge" else 13
            yield unit, x + forward, y + offset, LEVELS[level], 1
    yield "shelf_picker_robot", x + 827, y, 0, -1
    yield from (
        ("packing_bench", -806, 2538, 0, 0),
        ("parcel", -1563, 2486, 936, 0),
        ("packing_dispenser", -1328, 2433, 936, 0),
        ("picking_carton", -890, 2496, 936, 0),
        ("label_stock_roll", -513, 2416, 936, 0),
        ("label_stock_roll", -380, 2416, 936, 0),
        ("return_bin", -74, 2486, 936, 0),
        ("small_parcel", -1046, 2860.5, 1427, 0),
        ("stocking_trolley", 2979, -772, 0, 0),
        ("order_tote", 2979, -772, 288, 1),
        ("two_deck_half_pallet", -3540, -2236, 0, 0),
        ("return_crate", -3540, -2236, 129, 0),
        *_stores(
            -3880, -960, ("return_crate", "relay_tray motor_tray", "line_tote", "wire_tote"), 1
        ),
        *_stores(
            3870,
            2220,
            ("order_tote", "relay_tray shaft_tray", "replenishment_bin", "line_tote"),
            -1,
        ),
        *_stores(
            3870, 950, ("line_tote", "bearing_tray motor_tray", "wire_tote", "return_bin"), -1
        ),
        ("roller_infeed", 1300, -1960, 0, 0),
        ("pack_out", 2540, -1960, 0, 0),
        ("line_tote", 1300, -1960, 800, 0),
        ("small_parcel", 2540, -1960, 800, 0),
        ("hand_truck", 4110, -2720, 0, -1),
    )


def _electronics_lab():
    x, y, z = 149, -528, 680
    return (
        *shell(
            "workshop_floor",
            "utility_wall pass_through_bay notice_wall clerestory_bay service_door",
            "peg_wall mullion_bay plain_wall utility_wall",
        ),
        *_electronics(-1990, 2130),
        ("counter_stool", -2225, 1356, 0, 2),
        ("inspection_bench", 1000, 2112, 0, 0),
        ("bench_multimeter", 754, 2057, 970, 0),
        ("pcb_holder", 1065, 1958, 970, 0),
        ("solder_braid_reel", 1364, 2011, 970, 0),
        ("work_light", 1394, 2191, 970, 0),
        ("robot_cell_plinth", x, y, 0, 0),
        ("bimanual_assembly_robot", x, y, z, 0),
        ("circuit_board", x - 139, y - 148, z + 64, 0),
        ("inspection_coupon", x + 161, y - 154, z + 64, 0),
        ("operator_pedestal", 1996, -755, 0, 0),
        ("stocking_trolley", -2404, -808, 0, 0),
        ("relay_tray", -2404, -1031, 288, 1),
        ("wire_tote", -2404, -606, 288, 0),
        *_stores(2960, 1190, ("return_crate", "line_tote", "wire_tote", "relay_tray"), -1),
        ("cell_screen", -840, -510, 0, 1),
        ("work_light", 530, 2190, 970, 0),
    )


def _palletizing_cell():
    return (
        *shell(
            "warehouse_floor",
            "peg_wall clerestory_bay transom_bay panic_exit plain_wall utility_wall transom_bay",
            "utility_wall plain_wall picture_bay plain_wall peg_wall",
        ),
        ("palletizing_robot", -610, 248, 0, 0),
        ("belt_conveyor", 580, 248, 0, 0),
        ("large_parcel", 110, 248, 800, 0),
        ("conveyor_scan_gate", 846, 248, 0, 1),
        ("large_parcel", 846, 248, 800, 0),
        ("carton_sealer", 1857, 248, 0, 0),
        ("roller_infeed", 2984, 248, 0, 0),
        ("large_parcel", 2972, 248, 800, 0),
        ("two_deck_half_pallet", -1210, -1232, 0, 0),
        ("cell_screen", -2097, -699, 0, 1),
        ("cell_screen", -2097, 904, 0, 1),
        ("cell_screen", -1066, 1716, 0, 0),
        ("operator_pedestal", 409, -1427, 0, 0),
        ("packing_bench", 2403, 2634, 0, 0),
        ("kraft_paper_roll", 1642, 2651, 936, 0),
        ("stretch_wrap_roll", 1820, 2651, 936, 0),
        ("large_parcel", 2390, 2541, 936, 0),
        ("packing_dispenser", 2762, 2522, 936, 0),
        ("wire_tote", 3091, 2595, 936, 0),
        ("stringer_export_pallet", 3162, -1929, 0, 0),
        ("banded_freight_crate", 3162, -1929, 129, 0),
        ("two_deck_half_pallet", -3675, -2518, 0, 0),
        ("large_parcel", -3675, -2518, 129, 0),
        ("hand_truck", -3884, 343, 0, 1),
        ("stocking_trolley", -2598, 2366, 0, 1),
        ("return_crate", -2587, 2366, 288, 0),
        ("operator_pedestal", 4140, 330, 0, -1),
        ("pallet_stacker", -3800, 2050, 0, 1),
    )


def _tote_transfer():
    return (
        *shell(
            "workshop_floor",
            "peg_wall utility_wall clerestory_bay utility_wall office_door",
            "clerestory_bay transom_bay picture_bay",
        ),
        ("roller_transfer_robot", -58, -1180, 0, 0),
        ("line_tote", -58, -1180, 800, 0),
        ("roller_infeed", -1074, -308, 0, 0),
        ("line_tote", -1272, -308, 800, 0),
        ("belt_conveyor", 1108, -308, 0, 0),
        ("conveyor_scan_gate", 1111, -308, 0, 1),
        ("belt_conveyor", -1123, 2222, 0, 0),
        ("return_bin", -1359, 2222, 800, 0),
        ("line_tote", -621, 2222, 800, 0),
        *_stores(
            885,
            2310,
            (
                "line_tote line_tote",
                "bearing_tray relay_tray",
                "shaft_tray motor_tray",
                "replenishment_bin wire_tote",
            ),
        ),
        ("operator_pedestal", -2615, 334, 0, 1),
        ("stocking_trolley", -2590, -1770, 0, 1),
        ("return_crate", -2590, -1770, 288, 1),
        ("inspection_tote", 2450, -2070, 0, 0),
        ("pack_out", 2495, -308, 0, 0),
        ("small_parcel", 2615, -306, 800, 0),
    )


def _tug_dispatch():
    return (
        *shell(
            "warehouse_floor",
            "utility_wall transom_bay utility_wall panic_exit clerestory_bay picture_bay",
            "plain_wall clerestory_bay peg_wall utility_wall notice_wall",
        ),
        ("tow_robot", 46, -1030, 0, 0),
        ("tow_wagon", 46, 210.75, 0, 0),
        ("order_tote", 46, 158, 448, 0),
        ("order_tote", 46, 711, 448, 0),
        *_stores(
            -3236,
            2934,
            (
                "return_crate",
                "line_tote wire_tote",
                "service_caddy relay_tray",
                "return_bin shaft_tray",
            ),
        ),
        *_stores(
            -1999,
            2934,
            (
                "order_tote",
                "motor_tray motor_tray",
                "replenishment_bin replenishment_bin",
                "bearing_tray wire_tote",
            ),
        ),
        ("stocking_trolley", 3229, 2309, 0, 1),
        ("order_tote", 3229, 2309, 288, 0),
        ("work_table", 3523, 670, 0, 0),
        ("wire_tote", 2867, 670, 923, 0),
        ("safety_tape_roll", 3141, 454, 923, 0),
        ("service_caddy", 3481, 725, 923, 0),
        ("relay_tray", 4090, 724, 923, 0),
        ("line_tote", 3129, 670, 210.445, 0),
        ("line_tote", 3879, 670, 210.445, 0),
        ("lane_divider", -1119, -350, 0, 1),
        ("lane_divider", 1120, 331, 0, 1),
        ("hand_truck", 3866, 2486, 0, -1),
        ("stringer_export_pallet", 3060, -2218, 0, 0),
        *(
            entry
            for y in (-1961, -457, 1047)
            for entry in (
                ("stringer_export_pallet", -3760, y, 0, 0),
                ("banded_freight_crate", -3760, y, 129, 0),
            )
        ),
        ("order_tote", 3060, -2218, 129, 0),
        ("stocking_trolley", -1650, -2450, 0, 0),
        ("return_crate", -1650, -2450, 288, 0),
    )


def _rooftop_inspection():
    return (
        ("flat_roof", 0, 0, -THICKNESS, 0),
        *(("roof_guardrail", x, 2106, 0, 0) for x in (-2052, -684, 684, 2052)),
        *(("roof_guardrail", -2694, y, 0, 1) for y in (-1404, -32, 1340)),
        ("roof_access", -1496, 1202, 0, 0),
        ("condenser_unit", 739, 1462, 0, 0),
        ("condenser_unit", -2145, -1320, 0, 1),
        ("weather_mast", 2145, 1371, 0, 0),
        ("drone_landing_deck", 570, -875, 0, 0),
        ("inspection_drone", 570, -875, 144, 0),
        ("folding_field_table", 2228, -702, 0, -1),
        ("three_bay_charger", 2340, -431, 849, -1),
        ("flight_battery", 2340.5, -325, 894, -1),
        ("flight_battery", 2340.5, -431, 894, -1),
        ("power_bank", 2071, -309, 849, 1),
        ("drone_controller", 2132, -844, 849, -1),
        ("survey_case", 1984, -1521, 0, 0),
        ("field_recorder_case", 2444, -1521, 0, 0),
        ("first_aid_case", 1440, -1840, 0, 0),
        ("lane_divider", 1480, 495, 0, 0),
    )


def _pump_room():
    return (
        *shell(
            "workshop_floor",
            "plain_wall utility_wall service_door pass_through_bay tile_wall",
            "plain_wall transom_bay plain_wall picture_bay",
        ),
        ("valve_manifold", -2183, -320, 0, 1),
        ("level_tank", -2546, 1778, 0, 0),
        ("pump_control_cabinet", 434, 1490, 0, 0),
        ("centrifugal_pump", 1708, 306, 0, 0),
        ("centrifugal_pump", 1708, 1285, 0, 0),
        ("discharge_header", 2114, 795.5, 859, 0),
        # A 12 degree upward sight line intersects the dial center at z=1180.
        ("inspection_crawler", -100.32944, -470.98656, 0, 0),
        ("folding_field_table", 2605, -2086, 0, 0),
        ("bench_multimeter", 2291, -2066, 849, 0),
        ("optical_tachometer", 2601, -2159, 849, 0),
        ("precision_gauge_case", 2908, -2087, 849, 0),
        ("service_caddy", 2667, -2691, 0, 0),
        ("workshop_trolley", -2630, -2086, 0, 0),
        ("wire_tote", -2630, -2086, 483, 0),
        ("open_end_wrench", -2438, -2086, 858, 0),
        ("inspection_thermometer", -2644, -2086, 858, 0),
        ("handheld_multimeter", -2832, -2086, 858, 0),
        ("first_aid_case", -2630, -2086, 108, 0),
        *_stores(2790, 2250, ("wire_tote", "relay_tray", "service_caddy", "return_bin")),
        ("hand_truck", -2770, 400, 0, 1),
    )


def _rov_launch_bay():
    return (
        *shell(
            "workshop_floor",
            "transom_bay utility_wall picture_bay utility_wall utility_wall",
            "utility_wall transom_bay service_door utility_wall",
        ),
        ("launch_davit", -1842, -423, 0, 0),
        ("rov_service_cradle", 53, -171, 0, 0),
        ("inspection_rov", 53, -171, 610, 0),
        ("sampler_test_weight", 53, -722, 610, 0),
        ("tether_reel", 2320, -756, 0, 0),
        ("pilot_console", -1581, 1442, 0, 0),
        ("counter_stool", -1623, 764, 0, 2),
        ("folding_field_table", 317, 1198, 0, 0),
        ("survey_case", 61, 1206, 849, 0),
        ("handheld_multimeter", 460, 1127, 849, 0),
        ("power_bank", 694, 1113, 849, 0),
        ("first_aid_case", 640, 1366, 849, 0),
        ("portable_oscilloscope_case", 1571, 359, 0, 0),
        ("field_recorder_case", 2137, 347, 0, 0),
        ("roof_guardrail", 3420, 1200, 0, -1),
        ("roof_guardrail", 3420, -167, 0, -1),
        ("lane_divider", 2230, -2290, 0, 0),
    )


def _terrain_lab():
    return (
        *shell(
            "workshop_floor",
            "transom_bay picture_bay service_door studio_bay",
            "peg_wall pass_through_bay acoustic_wall tile_wall",
        ),
        ("gait_timing_gate", 0, 989, 0, 0),
        ("survey_hexapod", 0, -246, 0, 0),
        ("foothold_step", 231, -629, 0, 0),
        ("foothold_step", -318, -847, 0, 0),
        ("foothold_step", 306, -1016, 0, 0),
        ("slatted_crossing", 0, -1611, 0, 0),
        ("uneven_block_course", -2304, -1950, 0, 0),
        ("motion_capture_tripod", -1741, -246, 0, 1),
        ("motion_capture_tripod", 1741, -246, 0, -1),
        ("folding_field_table", -2378, 2225, 0, 0),
        ("digital_oscilloscope", -2664, 2257, 849, 0),
        ("laptop", -2288, 2176, 849, 0),
        ("bench_multimeter", -1980, 2225, 849, 0),
        ("counter_stool", -2297, 1540, 0, 2),
        ("field_recorder_case", -2935, 1442, 0, 1),
        ("workshop_trolley", 2543, 2058, 0, 0),
        ("survey_case", 2543, 2058, 483, 0),
        ("service_caddy", 2581, 2058, 858, 0),
        ("first_aid_case", 2543, 2058, 108, 0),
        ("lane_divider", 2374, -1369, 0, 1),
        ("motion_capture_tripod", -2620, 250, 0, 1),
        ("motion_capture_tripod", 2570, -2570, 0, -1),
    )


def _espresso_bar():
    x, y, h = -630, -586, 912
    machine = x - 836
    stand = x + 829
    return (
        *shell(
            "cafe_tile_floor",
            "batten_wall tile_wall picture_bay half_glass_door tile_wall",
            "picture_bay mullion_bay tile_wall",
        ),
        ("backbar_dresser", -1820, 2290, 0, 0),
        ("wash_station", -127, 2280, 0, 0),
        ("wire_tote", -420, 2200, 215, 0),
        ("dish_soap", -490, 2196, 221, 0),
        ("dish_soap", -358, 2196, 221, 0),
        ("return_crate", 96, 2290, 215, 0),
        ("kitchen_towel", -1194, 2040, 884, 0),
        ("barista_knock_box", -2534, 2220, 884, 0),
        ("burr_coffee_grinder", -2172, 2125, 884, 0),
        ("espresso_scale", -1742, 2140, 884, 0),
        ("cold_brew_glass", -1742, 2159, 924, 0),
        ("bottomless_portafilter", -1524, 2110, 884, 1),
        ("espresso_tamper", -1524, 2267, 884, 0),
        ("espresso_beans", -1219, 2274, 884, 0),
        ("espresso_beans", -1043, 2274, 884, 0),
        *(("stoneware_diner_mug", -2475 + 185 * i, 2414, 1306, 1) for i in range(4)),
        *(("latte_bowl", -1602 + 192 * i, 2414, 1306, 0) for i in range(3)),
        *(("cold_brew_glass", -2409 + 146 * i, 2420, 1676, 0) for i in range(4)),
        *(("espresso_beans", -1634 + 175 * i, 2435, 1676, 0) for i in range(4)),
        ("matcha_chawan", -2180, 2412, 2056, 0),
        ("instant_coffee", -1790, 2425, 2056, 0),
        ("espresso_island", x, y, 0, 0),
        ("twin_group_espresso_machine", machine, y + 97, h, 0),
        *(("porcelain_demitasse", machine + dx, y - 9, h + 125, 0) for dx in (-135, 135)),
        *(
            ("porcelain_demitasse", machine + dx, y + 112, h + 486, 1)
            for dx in (-188, -62, 62, 188)
        ),
        ("espresso_tamper", machine - 248, y - 315, h, 0),
        ("bottomless_portafilter", machine, y - 360, h, -1),
        ("panda_arm", x, y + 180, h, 0),
        ("cork_coaster", x - 160, y - 280, h, 0),
        ("cortado_mug", x - 160, y - 280, h + 12, 0),
        ("cork_coaster", x + 160, y - 280, h, 0),
        ("menu_holder", x + 467, y + 146, h, 0),
        ("patisserie_stand", stand, y - 106, h, 0),
        *(
            ("berry_tart", stand + u, y - 106 + v, h + 114, 0)
            for u, v in ((140, 0), (-140, 0), (0, 140), (0, -140))
        ),
        *(
            ("iced_cupcake", stand + u, y - 106 + v, h + 364, 0)
            for u, v in ((94, 0), (-94, 0), (0, 94), (0, -94))
        ),
        ("counter_notice", x + 1080, y + 245, h, 0),
        ("potted_rubber_tree", -2706, -2253, 0, 0),
        ("counter_stool", x - 869, y - 948, 0, 2),
        ("counter_stool", x + 780, y - 948, 0, 2),
        ("pavement_menu", 1010, -2340, 0, 0),
        ("bistro_table", 2484, -1924, 0, 0),
        ("spindle_chair", 1800, -1924, 0, 1),
        ("spindle_chair", 3168, -1924, 0, -1),
        ("menu_holder", 2484, -1702, 765, 0),
        ("stoneware_diner_mug", 2318, -1886, 765, -1),
        ("napkin", 2371, -2065, 765, 0),
        ("chocolate_eclair", 2371, -2065, 783, 0),
        ("latte_bowl", 2670, -1962, 765, 0),
        ("bistro_table", 2573, 549, 0, 0),
        ("spindle_chair", 1880, 549, 0, 1),
        ("spindle_chair", 3260, 549, 0, -1),
        ("cold_brew_glass", 2431, 638, 765, 0),
        ("napkin", 2475, 473, 765, 0),
        ("raspberry_mousse", 2475, 473, 783, 0),
        ("matcha_chawan", 2688, 440, 765, 0),
        ("potted_rubber_tree", 3013, 1550, 0, 1),
        ("dish_return_station", 2540, 2310, 0, 0),
        ("plate_stacker", 2410, 2240, 956, 0),
        ("coffee_tin", -2510, 2420, 2056, 0),
        ("tea_box", -1840, 2430, 1676, 0),
        ("sugar_jar", -1370, 2420, 2056, 0),
        ("honey_jar", -1550, 2420, 2056, 0),
        ("tea_tin", -1170, 2420, 2056, 0),
        ("cinnamon_jar", -2590, 2420, 1676, 0),
        ("cocoa_tin", -1040, 2420, 1306, 0),
        ("juice_cup", 2720, 639, 765, 0),
        ("butter_spreader", 2590, 461, 765, 0),
        ("jam_cookie", 2630, -2090, 765, 0),
        ("tea_sachet", 2450, -1870, 765, 0),
    )


def _tomato_greenhouse():
    from .robots import load_robot
    from .robots.harvester import CRATE_XY, DECK_Z, PICK_XY

    # Locate the vehicle by the center of its deck. Its folded arm extends
    # beyond the wheels, so the center of the full assembly is off the axle.
    x, y = 200, -948
    robot = load_robot("tomato_harvester")
    deck = next(p.center for p in robot.asset.parts if p.name == "deck")
    tx, ty = x + PICK_XY[1], y - PICK_XY[0]
    return (
        ("glasshouse_floor", 0, 0, -THICKNESS, 0),
        *(
            (bay, -2244 + 1596 * i, 2688, 0, 0)
            for i, bay in enumerate(
                ("glasshouse_bay", "extractor_bay", "glasshouse_bay", "glasshouse_bay")
            )
        ),
        *(
            (bay, -3290, 1310 - 1596 * i, 0, 1)
            for i, bay in enumerate(("glasshouse_bay", "glasshouse_bay", "extractor_bay"))
        ),
        ("irrigation_cistern", 1746, 1802, 0, 0),
        ("nutrient_injector", 2754, 1903, 0, 0),
        ("tomato_harvester", x - 1000 * deck[1], y + 1000 * deck[0], 0, -1),
        ("vented_produce_lug", x + CRATE_XY[1], y - CRATE_XY[0], DECK_Z, -1),
        ("tomato_trellis", tx - 310, ty, 0, 1),
        ("vine_tomato", tx, ty, 1012, 1),
        ("tomato_trellis", tx - 310, ty + 1632, 0, 1),
        ("vine_tomato", tx, ty + 1632, 1012, 1),
        ("grow_light_bench", -2096, 1748, 0, 0),
        ("propagation_tray", -2497, 1662, 900, 0),
        ("propagation_tray", -1917, 1662, 900, 0),
        ("potted_basil", -1497, 1750, 900, 0),
        ("vented_produce_lug", -2440, 1687, 206, 0),
        ("vented_produce_lug", -2106, 1687, 206, 0),
        ("vented_produce_lug", -1772, 1687, 206, 0),
        ("grow_light_bench", -2515, -730, 0, 1),
        *(("butterhead_lettuce", -2377, -730 + di, 900, 0) for di in (-489, 0, 489)),
        *(("potted_basil", -2690, -730 + di, 900, 0) for di in (-509, -184, 132, 467)),
        ("soil_mixing_tub", -2515, -802, 206, 1),
        ("folding_field_table", 409, 1715, 0, 0),
        ("pruning_caddy", 134, 1715, 849, 0),
        ("transplant_spade", 415, 1727, 849, 0),
        ("pruning_saw", 572, 1711, 849, 0),
        ("marigold_planter", 771, 1765, 849, 0),
        ("workshop_trolley", 2673, -1338, 0, 1),
        ("vented_produce_lug", 2673, -1484, 858, 1),
        ("vented_produce_lug", 2673, -1187, 858, 1),
        *(("vine_tomato", 2673 + dx, -1484 + dy, 874, 0) for dx in (-61, 61) for dy in (-52, 52)),
        ("propagation_tray", 2673, -1338, 483, 1),
        ("pruning_caddy", 2673, -1338, 108, 1),
        ("marigold_planter", -2633, -2135, 0, 0),
        ("marigold_planter", -2258, -2135, 0, 0),
    )


def _racked_tool(key, x, y, height, turn=0):
    """Center each asymmetric hand on its mounting face at rest."""
    dx, dy, _ = load_robot(key).interaction_points()["mount"] * 1000
    for _ in range(turn % 4):
        dx, dy = -dy, dx
    return (("wrist_tool_stand", x, y, height, turn), (key, x - dx, y - dy, height + STAND, turn))


def _gripper_lab():
    x, y = 100, -160
    # Match the stand to the center of the flange, even on asymmetric hands.
    tools = []
    for i, key in enumerate(
        (
            "adaptive_fin_gripper",
            "dexterous_left_hand",
            "three_finger_gripper",
            "vacuum_array_gripper",
            "dexterous_right_hand",
            "servo_parallel_gripper",
        )
    ):
        u, v = -1200 + i * 300, 2330
        tools.extend(_racked_tool(key, u, v, RAIL))
    return (
        *shell(
            "workshop_floor",
            "peg_wall pass_through_bay clerestory_bay service_door plain_wall",
            "utility_wall picture_bay plain_wall peg_wall",
        ),
        ("tool_exchange_bench", -450, 2330, 0, 0),
        *tools,
        ("field_case_360mm", -927, 2330, 160, 0),
        ("precision_gauge_case", -437, 2330, 160, 0),
        ("field_case_300mm", 89, 2330, 160, 0),
        ("metrology_island", x, y - 330, 0, 0),
        ("cylindrical_robot", x, y, SLAB, 0),
        *(("coupon_nest", x + u, y + v, SLAB, 0) for u, v in (PICK, DROP)),
        ("grip_coupon", x + PICK[0], y + PICK[1], SLAB + NEST, 0),
        ("vacuum_test_plate", x - 651, y - 489, SLAB, 0),
        ("teach_pendant", x - 679, y - 716, SLAB, 1),
        ("compression_load_cell", x - 508, y - 503, SLAB, 0),
        ("instrument_case", x - 596, y - 8, SLAB, 0),
        ("caliper", x + 595, y - 757, SLAB, 0),
        ("field_case_480mm", x - 315, y - 330, 230, 0),
        ("field_case_360mm", x + 248, y - 330, 230, 0),
        ("work_table", -2736, -292, 0, 1),
        ("dial_comparator", -2893, -815, 923, 1),
        ("bench_micrometer", -2594, -791, 923, 1),
        ("vacuum_regulator", -2972, -356, 923, 1),
        ("handheld_multimeter", -2586, -308, 923, 1),
        ("digital_oscilloscope", -2947, 252, 923, 1),
        ("bench_multimeter", -2611, 253, 923, 1),
        ("cable_reel", -2891, -94, 923, 1),
        ("precision_gauge_case", -2736, -620, 210.445, 1),
        ("field_case_360mm", -2736, 225, 210.445, 1),
        ("counter_stool", -1950, -635, 0, -1),
        ("operator_pedestal", 2283, -1170, 0, 0),
        ("stocking_trolley", 2470, -2130, 0, -1),
        ("return_crate", 2470, -2130, 288, -1),
        *_stores(2650, 1790, ("relay_tray", "line_tote", "return_crate", "service_caddy"), -1),
    )


def _music_studio():
    x, y = 354, -45
    # The mobile model is centered on its bounds. Set the origin on the
    # steering footprint before positioning the keyboard under the fingers.
    hand = load_robot("wheeled_humanoid").interaction_points()["right_mount"]
    origin = y + WRIST_Y - hand[1] * 1000
    rack = (
        "rack_amplifier",
        "valve_preamp",
        "stereo_compressor",
        "graphic_equalizer",
        "audio_patchbay",
    )
    return (
        *shell(
            "studio_oak_floor",
            "acoustic_wall picture_bay acoustic_wall acoustic_wall office_door",
            "mullion_bay acoustic_wall acoustic_wall",
        ),
        ("wheeled_humanoid", x, origin, 0, 0),
        ("keyboard_cross_stand", x, y - 656, 0, 2),
        ("stage_piano", x, y - 656, STAND_HEIGHT, 2),
        ("sustain_pedal", x - 234, y - 419, 0, 2),
        ("wood_diffuser_screen", -2924, 427, 0, 1),
        ("wood_diffuser_screen", -2924, -308, 0, 1),
        ("condenser_microphone", -1937, -440, 0, 0),
        ("piano_stool", -1992, -1265, 0, 0),
        ("studio_rack", -3048, -1850, 0, 1),
        *((key, -3017, -1850, z, 1) for key, z in zip(rack, SHELVES, strict=True)),
        ("pendulum_metronome", -2987, -1770, 797, 1),
        ("headphones", -3078, -1976, 797, 1),
        ("work_table", -532, 2091, 0, 0),
        ("turntable_player", -1119, 2233, 923, 0),
        ("synth_module", -535, 2297, 923, 0),
        ("drum_machine", -84, 2297, 923, 0),
        ("piano_light", -552, 2078, 923, 0),
        ("fader_bank", -641, 1841, 923, 0),
        ("sampler_pad", -242, 1870, 923, 0),
        ("monitor_controller", 165, 1851, 923, 0),
        ("music_notebook_150mm", -1168, 1872, 923, 1),
        ("microphone_case_300mm", 236, 2244, 923, 0),
        ("musician_flight_case", -874, 2091, 210.445, 0),
        ("field_case_480mm", -156, 2091, 210.445, 0),
        *(
            (name, u, 2107, z, 0)
            for u in (-1778, 717)
            for name, z in (("nearfield_stand", 0), ("studio_monitor", 1013))
        ),
        ("active_subwoofer", -1212, 1274, 0, 0),
        ("reading_armchair", 2871, -467, 0, -1),
        ("guitar_amplifier", 2650, -1261, 0, 0),
        ("end_table", 2850, 680, 0, 0),
        ("headphones", 2850, 680, 582, 0),
    )


def _turning_cell():
    x, y = 225, 0
    # The three datums are the center of the pedestal, chuck stops and first nest.
    stop = x - SEAT - 15
    stock = y - REACH - PITCH
    return (
        *shell(
            "workshop_floor",
            "plain_wall picture_bay service_door utility_wall utility_wall",
            "plain_wall peg_wall utility_wall picture_bay",
        ),
        ("polar_loading_robot", x, y, 0, 0),
        ("lathe_bed", stop, y, 0, 0),
        ("spindle_headstock", stop + HEAD, y, BED, 0),
        ("independent_lathe_chuck", stop, y, BED + AXIS - CHUCK_RADIUS, 0),
        ("indexing_turret", stop + 401, y + 66, BED, 0),
        ("lathe_splashback", stop - 113, y + 438, 693, 0),
        ("coolant_reservoir", stop - 1115, y + 184, 0, 0),
        ("stock_carousel", x, stock, 0, 0),
        *(
            (key, x + u, stock + v, z, 0)
            for u, v in ((0, PITCH), (-PITCH, 0), (0, -PITCH), (PITCH, 0))
            for key, z in (("bushing_nest", TABLE), ("flanged_bronze_bushing", TABLE + POCKET))
        ),
        ("cnc_operator_station", -1425, -1820, 0, 0),
        ("swarf_hopper", -2292, -1895, 0, 0),
        ("hand_truck", -2716, -2331, 0, 1),
        ("tool_exchange_bench", -2010, 2370, 0, 0),
        ("toolholder_rack", -2567, 2472, RAIL, 0),
        *(
            (key, -2567 + u, 2472, RAIL + RACK_TOP - HOLDER_BASE, 0)
            for key, u in zip(TOOLS, POCKETS, strict=True)
        ),
        ("bench_micrometer", -2090, 2480, RAIL, 0),
        ("dial_bore_gauge", -1648, 2467, RAIL, 0),
        ("dial_comparator", -1346, 2476, RAIL, 0),
        ("limit_plug_gauge", -1673, 2240, RAIL, 0),
        ("caliper", -2030, 2230, RAIL, 0),
        ("flanged_bronze_bushing", -2590, 2234, RAIL, 0),
        ("bearing_inner_race", -2460, 2234, RAIL, 0),
        ("poly_v_pulley", -2308, 2234, RAIL, 0),
        ("pipe_ferrule", -1347, 2240, RAIL, 0),
        ("field_case_480mm", -2530, 2370, 160, 0),
        ("field_case_360mm", -2010, 2370, 160, 0),
        ("precision_gauge_case", -1591, 2370, 160, 0),
        ("work_table", 2888, 30, 0, -1),
        *(
            _item
            for i, k in enumerate(
                ("internal_bore_gripper", "roller_feed_gripper", "precision_tweezers")
            )
            for _item in _racked_tool(k, 3074, 671 - 341 * i, 923, -1)
        ),
        ("instrument_case", 3044, -553, 923, -1),
        ("teach_pendant", 2646, -600, 923, -1),
        ("centering_jig", 2666, 46, 923, -1),
        ("compression_load_cell", 2656, 368, 923, -1),
        ("sealed_drive_case", 2651, 705, 923, -1),
        ("flanged_drive_spindle", 2645, -240, 923, -1),
        ("field_case_480mm", 2896, -427, 210.445, -1),
        ("field_case_360mm", 2896, 134, 210.445, -1),
        ("field_case_300mm", 2896, 561, 210.445, -1),
        ("workshop_trolley", 2610, -2125, 0, 0),
        ("field_case_480mm", 2610, -2125, 108, 0),
        ("wire_tote", 2610, -2125, 483, 0),
        ("service_caddy", 2485, -2125, 858, 0),
        ("optical_tachometer", 2765, -2134, 858, 0),
        ("open_end_wrench", 2871, -2127, 858, 0),
        ("cell_screen", 330, 1230, 0, 0),
        ("operator_pedestal", 1570, 1830, 0, 1),
    )


STATIONS = {
    "turning_cell": _turning_cell(),
    "music_studio": _music_studio(),
    "gripper_lab": _gripper_lab(),
    "tomato_greenhouse": _tomato_greenhouse(),
    "espresso_bar": _espresso_bar(),
    "terrain_lab": _terrain_lab(),
    "rov_launch_bay": _rov_launch_bay(),
    "pump_room": _pump_room(),
    "rooftop_inspection": _rooftop_inspection(),
    "clinic_ward": _ward(),
    "parts_stockroom": tuple(_stockroom()),
    "electronics_lab": _electronics_lab(),
    "palletizing_cell": _palletizing_cell(),
    "tug_dispatch": _tug_dispatch(),
    "tote_transfer": _tote_transfer(),
}
