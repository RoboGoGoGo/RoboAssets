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
        ("walking_frame", -2315, -414, 0, 1),
        ("privacy_screen", -266, 1179, 0, 1),
        ("manual_wheelchair", 2065, -1023, 0, -1),
        ("entry_console", 747, 1651, 0, 0),
        ("instrument_tray", 525, 1651, 760, 0),
        ("portable_ecg", 955, 1651, 760, 1),
        ("wire_tote", 491, 1651, 389.5, 0),
        ("clinic_courier_robot", 488, -714, 0, 0),
        ("instrument_tray", 488, -723, 560, 0),
        ("pulse_monitor", 488, -722, 571, 1),
        ("wire_tote", 488, -723, 323, 0),
    )


def _stockroom():
    x, y = -1534, 137
    yield from shell(
        "technical_floor",
        "plain_wall pass_through_bay service_door",
        "utility_wall transom_bay",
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
        ("packing_bench", -246, 1058, 0, 0),
        ("parcel", -1003, 1006, 936, 0),
        ("packing_dispenser", -768, 953, 936, 0),
        ("picking_carton", -330, 1016, 936, 0),
        ("label_stock_roll", 47, 936, 936, 0),
        ("label_stock_roll", 180, 936, 936, 0),
        ("return_bin", 486, 1006, 936, 0),
        ("small_parcel", -486, 1380.5, 1427, 0),
        ("stocking_trolley", 1299, -722, 0, 0),
        ("order_tote", 1299, -722, 288, 1),
        ("two_deck_half_pallet", -1380, -1196, 0, 0),
        ("return_crate", -1380, -1196, 129, 0),
    )


def _electronics_lab():
    x, y, z = 149, -528, 680
    return (
        *shell(
            "technical_floor", "utility_wall pass_through_bay service_door", "peg_wall mullion_bay"
        ),
        *_electronics(-1086, 1072),
        ("counter_stool", -1075, 326, 0, 2),
        ("inspection_bench", 550, 1092, 0, 0),
        ("bench_multimeter", 304, 1037, 970, 0),
        ("pcb_holder", 615, 938, 970, 0),
        ("solder_braid_reel", 914, 991, 970, 0),
        ("work_light", 944, 1171, 970, 0),
        ("robot_cell_plinth", x, y, 0, 0),
        ("bimanual_assembly_robot", x, y, z, 0),
        ("circuit_board", x - 139, y - 148, z + 64, 0),
        ("inspection_coupon", x + 161, y - 154, z + 64, 0),
        ("operator_pedestal", 1276, -355, 0, 0),
        ("stocking_trolley", -1174, -708, 0, 0),
        ("relay_tray", -1174, -931, 288, 1),
        ("wire_tote", -1174, -506, 288, 0),
    )


def _palletizing_cell():
    return (
        *shell(
            "workshop_floor",
            "peg_wall clerestory_bay transom_bay plain_wall panic_exit",
            "utility_wall plain_wall picture_bay plain_wall",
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
        ("packing_bench", 1843, 2294, 0, 0),
        ("kraft_paper_roll", 1082, 2311, 936, 0),
        ("stretch_wrap_roll", 1260, 2311, 936, 0),
        ("large_parcel", 1830, 2201, 936, 0),
        ("packing_dispenser", 2202, 2182, 936, 0),
        ("wire_tote", 2531, 2255, 936, 0),
        ("stringer_export_pallet", 2232, -1659, 0, 0),
        ("banded_freight_crate", 2232, -1659, 129, 0),
        ("two_deck_half_pallet", -2760, -2143, 0, 0),
        ("large_parcel", -2760, -2143, 129, 0),
        ("hand_truck", -2934, 343, 0, 1),
        ("stocking_trolley", -948, 2366, 0, 1),
        ("return_crate", -937, 2366, 288, 0),
    )


def _tote_transfer():
    return (
        *shell(
            "technical_floor", "peg_wall utility_wall office_door", "clerestory_bay transom_bay"
        ),
        ("roller_transfer_robot", -58, -1180, 0, 0),
        ("line_tote", -58, -1180, 800, 0),
        ("roller_infeed", -1074, -308, 0, 0),
        ("line_tote", -1272, -308, 800, 0),
        ("belt_conveyor", 1108, -308, 0, 0),
        ("conveyor_scan_gate", 1111, -308, 0, 1),
        ("belt_conveyor", -743, 1132, 0, 0),
        ("return_bin", -979, 1132, 800, 0),
        ("line_tote", -241, 1132, 800, 0),
        *_stores(
            833,
            1150,
            (
                "line_tote line_tote",
                "bearing_tray relay_tray",
                "shaft_tray motor_tray",
                "replenishment_bin wire_tote",
            ),
        ),
        ("operator_pedestal", -1625, 334, 0, 1),
    )


def _tug_dispatch():
    return (
        *shell(
            "workshop_floor",
            "utility_wall transom_bay panic_exit utility_wall clerestory_bay",
            "plain_wall clerestory_bay peg_wall utility_wall",
        ),
        ("tow_robot", 46, -1030, 0, 0),
        ("tow_wagon", 46, 210.75, 0, 0),
        ("order_tote", 46, 158, 448, 0),
        ("order_tote", 46, 711, 448, 0),
        *_stores(
            -2436,
            2394,
            (
                "return_crate",
                "line_tote wire_tote",
                "service_caddy relay_tray",
                "return_bin shaft_tray",
            ),
        ),
        *_stores(
            -1199,
            2394,
            (
                "order_tote",
                "motor_tray motor_tray",
                "replenishment_bin replenishment_bin",
                "bearing_tray wire_tote",
            ),
        ),
        ("stocking_trolley", 2249, 2129, 0, 1),
        ("order_tote", 2249, 2129, 288, 0),
        ("work_table", 2543, 490, 0, 0),
        ("wire_tote", 1887, 490, 923, 0),
        ("safety_tape_roll", 2161, 274, 923, 0),
        ("service_caddy", 2501, 545, 923, 0),
        ("relay_tray", 3110, 544, 923, 0),
        ("line_tote", 2149, 490, 210.445, 0),
        ("line_tote", 2899, 490, 210.445, 0),
        ("lane_divider", -1119, -350, 0, 1),
        ("lane_divider", 1120, 331, 0, 1),
        ("hand_truck", 3056, 2246, 0, -1),
        ("stringer_export_pallet", 2230, -1788, 0, 0),
        *(
            entry
            for y in (-1961, -457, 1047)
            for entry in (
                ("stringer_export_pallet", -2404, y, 0, 0),
                ("banded_freight_crate", -2404, y, 129, 0),
            )
        ),
    )


def _rooftop_inspection():
    return (
        ("flat_roof", 0, 0, -THICKNESS, 0),
        *(("roof_guardrail", x, 2106, 0, 0) for x in (-2052, -684, 684, 2052)),
        *(("roof_guardrail", -2694, y, 0, 1) for y in (-1404, -32, 1340)),
        ("roof_access", -1496, 1202, 0, 0),
        ("condenser_unit", 429, 1462, 0, 0),
        ("condenser_unit", -2115, -1218, 0, 1),
        ("weather_mast", 2145, 1371, 0, 0),
        ("drone_landing_deck", 177, -875, 0, 0),
        ("inspection_drone", 177, -875, 144, 0),
        ("folding_field_table", 2023, -702, 0, -1),
        ("three_bay_charger", 2135, -431, 849, -1),
        ("flight_battery", 2135.5, -325, 894, -1),
        ("flight_battery", 2135.5, -431, 894, -1),
        ("power_bank", 1866, -309, 849, 1),
        ("drone_controller", 1927, -844, 849, -1),
        ("survey_case", 1984, -1521, 0, 0),
        ("field_recorder_case", 2444, -1521, 0, 0),
    )


def _pump_room():
    return (
        *shell(
            "utility_floor",
            "plain_wall service_door utility_wall pass_through_bay",
            "plain_wall transom_bay plain_wall",
        ),
        ("valve_manifold", -2183, -320, 0, 1),
        ("level_tank", -1896, 1213, 0, 0),
        ("pump_control_cabinet", 434, 1490, 0, 0),
        ("centrifugal_pump", 1708, 306, 0, 0),
        ("centrifugal_pump", 1708, 1285, 0, 0),
        ("discharge_header", 2114, 795.5, 859, 0),
        # A 12 degree upward sight line intersects the dial center at z=1180.
        ("inspection_crawler", -100.32944, -470.98656, 0, 0),
        ("folding_field_table", 1825, -1121, 0, 0),
        ("bench_multimeter", 1511, -1101, 849, 0),
        ("optical_tachometer", 1821, -1194, 849, 0),
        ("precision_gauge_case", 2128, -1122, 849, 0),
        ("service_caddy", 1887, -1726, 0, 0),
        ("workshop_trolley", -1610, -1641, 0, 0),
        ("wire_tote", -1610, -1641, 483, 0),
        ("open_end_wrench", -1418, -1641, 858, 0),
        ("inspection_thermometer", -1624, -1641, 858, 0),
        ("handheld_multimeter", -1812, -1641, 858, 0),
        ("first_aid_case", -1610, -1641, 108, 0),
    )


def _rov_launch_bay():
    return (
        *shell(
            "marine_service_deck",
            "transom_bay utility_wall picture_bay",
            "utility_wall service_door transom_bay",
        ),
        ("launch_davit", -1457, -423, 0, 0),
        ("rov_service_cradle", 53, -541, 0, 0),
        ("inspection_rov", 53, -541, 610, 0),
        ("sampler_test_weight", 53, -1092, 610, 0),
        ("tether_reel", 1657, -651, 0, 0),
        ("pilot_console", -1491, 1357, 0, 0),
        ("counter_stool", -1533, 758, 0, 2),
        ("folding_field_table", 317, 1198, 0, 0),
        ("survey_case", 61, 1206, 849, 0),
        ("handheld_multimeter", 460, 1127, 849, 0),
        ("power_bank", 694, 1113, 849, 0),
        ("first_aid_case", 640, 1366, 849, 0),
        ("portable_oscilloscope_case", 1571, 729, 0, 0),
        ("field_recorder_case", 2137, 717, 0, 0),
        ("roof_guardrail", 2529, 926, 0, -1),
        ("roof_guardrail", 2529, -441, 0, -1),
    )


def _terrain_lab():
    return (
        *shell(
            "utility_floor",
            "transom_bay service_door picture_bay",
            "peg_wall pass_through_bay acoustic_wall",
        ),
        ("gait_timing_gate", 0, 989, 0, 0),
        ("survey_hexapod", 0, -246, 0, 0),
        ("foothold_step", 231, -629, 0, 0),
        ("foothold_step", -318, -847, 0, 0),
        ("foothold_step", 306, -1016, 0, 0),
        ("slatted_crossing", 0, -1611, 0, 0),
        ("uneven_block_course", -1594, -1340, 0, 0),
        ("motion_capture_tripod", -1741, -246, 0, 1),
        ("motion_capture_tripod", 1741, -246, 0, -1),
        ("folding_field_table", -1708, 1335, 0, 0),
        ("digital_oscilloscope", -1994, 1367, 849, 0),
        ("laptop", -1618, 1286, 849, 0),
        ("bench_multimeter", -1310, 1335, 849, 0),
        ("counter_stool", -1627, 650, 0, 2),
        ("field_recorder_case", -2265, 552, 0, 1),
        ("workshop_trolley", 1783, 1328, 0, 0),
        ("survey_case", 1783, 1328, 483, 0),
        ("service_caddy", 1821, 1328, 858, 0),
        ("first_aid_case", 1783, 1328, 108, 0),
        ("lane_divider", 1724, -1369, 0, 1),
    )


def _espresso_bar():
    x, y, h = -630, -586, 912
    machine = x - 836
    stand = x + 829
    return (
        *shell(
            "quarry_kitchen_floor",
            "batten_wall tile_wall picture_bay half_glass_door",
            "picture_bay mullion_bay",
        ),
        ("backbar_dresser", -1530, 1440, 0, 0),
        ("wash_station", 163, 1430, 0, 0),
        ("wire_tote", -130, 1350, 215, 0),
        ("dish_soap", -200, 1346, 221, 0),
        ("dish_soap", -68, 1346, 221, 0),
        ("return_crate", 386, 1440, 215, 0),
        ("kitchen_towel", -904, 1190, 884, 0),
        ("barista_knock_box", -2244, 1370, 884, 0),
        ("burr_coffee_grinder", -1882, 1275, 884, 0),
        ("espresso_scale", -1452, 1290, 884, 0),
        ("cold_brew_glass", -1452, 1309, 924, 0),
        ("bottomless_portafilter", -1234, 1260, 884, 1),
        ("espresso_tamper", -1234, 1417, 884, 0),
        ("espresso_beans", -929, 1424, 884, 0),
        ("espresso_beans", -753, 1424, 884, 0),
        *(("stoneware_diner_mug", -2185 + 185 * i, 1564, 1306, 1) for i in range(4)),
        *(("latte_bowl", -1312 + 192 * i, 1564, 1306, 0) for i in range(3)),
        *(("cold_brew_glass", -2119 + 146 * i, 1570, 1676, 0) for i in range(4)),
        *(("espresso_beans", -1344 + 175 * i, 1585, 1676, 0) for i in range(4)),
        ("matcha_chawan", -1890, 1562, 2056, 0),
        ("instant_coffee", -1500, 1575, 2056, 0),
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
        ("potted_rubber_tree", -2326, -1598, 0, 0),
        ("counter_stool", x - 869, y - 948, 0, 2),
        ("counter_stool", x + 780, y - 948, 0, 2),
        ("pavement_menu", 1290, -1615, 0, 0),
        ("bistro_table", 1994, -714, 0, 0),
        ("spindle_chair", 1310, -714, 0, 1),
        ("spindle_chair", 2678, -714, 0, -1),
        ("menu_holder", 1994, -492, 765, 0),
        ("stoneware_diner_mug", 1828, -676, 765, -1),
        ("napkin", 1881, -855, 765, 0),
        ("chocolate_eclair", 1881, -855, 783, 0),
        ("latte_bowl", 2180, -752, 765, 0),
        ("bistro_table", 2118, 449, 0, 0),
        ("spindle_chair", 1425, 449, 0, 1),
        ("spindle_chair", 2748, 449, 0, -1),
        ("cold_brew_glass", 1976, 538, 765, 0),
        ("napkin", 2020, 373, 765, 0),
        ("raspberry_mousse", 2020, 373, 783, 0),
        ("matcha_chawan", 2233, 340, 765, 0),
        ("potted_rubber_tree", 2558, 1450, 0, 1),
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
        ("workshop_trolley", 1873, -938, 0, 1),
        ("vented_produce_lug", 1873, -1084, 858, 1),
        ("vented_produce_lug", 1873, -787, 858, 1),
        *(("vine_tomato", 1873 + dx, -1084 + dy, 874, 0) for dx in (-61, 61) for dy in (-52, 52)),
        ("propagation_tray", 1873, -938, 483, 1),
        ("pruning_caddy", 1873, -938, 108, 1),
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
        u, v = -1200 + i * 300, 1270
        tools.extend(_racked_tool(key, u, v, RAIL))
    return (
        *shell(
            "technical_floor", "peg_wall pass_through_bay service_door", "utility_wall picture_bay"
        ),
        ("tool_exchange_bench", -450, 1270, 0, 0),
        *tools,
        ("field_case_360mm", -927, 1270, 160, 0),
        ("precision_gauge_case", -437, 1270, 160, 0),
        ("field_case_300mm", 89, 1270, 160, 0),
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
        ("work_table", -1466, -432, 0, 1),
        ("dial_comparator", -1623, -955, 923, 1),
        ("bench_micrometer", -1324, -931, 923, 1),
        ("vacuum_regulator", -1702, -496, 923, 1),
        ("handheld_multimeter", -1316, -448, 923, 1),
        ("digital_oscilloscope", -1677, 112, 923, 1),
        ("bench_multimeter", -1341, 113, 923, 1),
        ("cable_reel", -1621, -234, 923, 1),
        ("precision_gauge_case", -1466, -760, 210.445, 1),
        ("field_case_360mm", -1466, 85, 210.445, 1),
        ("counter_stool", -950, -1581, 0, 1),
        ("operator_pedestal", 1603, 162, 0, 0),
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
            "walnut_parquet_floor",
            "acoustic_wall picture_bay office_door",
            "mullion_bay acoustic_wall",
        ),
        ("wheeled_humanoid", x, origin, 0, 0),
        ("keyboard_cross_stand", x, y - 656, 0, 2),
        ("stage_piano", x, y - 656, STAND_HEIGHT, 2),
        ("sustain_pedal", x - 234, y - 419, 0, 2),
        ("wood_diffuser_screen", -1894, 427, 0, 1),
        ("wood_diffuser_screen", -1894, -308, 0, 1),
        ("condenser_microphone", -907, -440, 0, 0),
        ("piano_stool", -962, -1265, 0, 0),
        ("studio_rack", -1818, -1140, 0, 1),
        *((key, -1787, -1140, z, 1) for key, z in zip(rack, SHELVES, strict=True)),
        ("pendulum_metronome", -1757, -1060, 797, 1),
        ("headphones", -1848, -1266, 797, 1),
        ("work_table", -532, 1141, 0, 0),
        ("turntable_player", -1119, 1283, 923, 0),
        ("synth_module", -535, 1347, 923, 0),
        ("drum_machine", -84, 1347, 923, 0),
        ("piano_light", -552, 1128, 923, 0),
        ("fader_bank", -641, 891, 923, 0),
        ("sampler_pad", -242, 920, 923, 0),
        ("monitor_controller", 165, 901, 923, 0),
        ("music_notebook_150mm", -1168, 922, 923, 1),
        ("microphone_case_300mm", 236, 1294, 923, 0),
        ("musician_flight_case", -874, 1141, 210.445, 0),
        ("field_case_480mm", -156, 1141, 210.445, 0),
        *(
            (name, u, 1157, z, 0)
            for u in (-1778, 717)
            for name, z in (("nearfield_stand", 0), ("studio_monitor", 1013))
        ),
        ("active_subwoofer", -1212, 234, 0, 0),
        ("reading_armchair", 1671, -487, 0, -1),
        ("guitar_amplifier", 1450, -1281, 0, 0),
    )


def _turning_cell():
    x, y = 225, 0
    # The three datums are the center of the pedestal, chuck stops and first nest.
    stop = x - SEAT - 15
    stock = y - REACH - PITCH
    return (
        *shell(
            "turning_cell_floor",
            "plain_wall picture_bay service_door utility_wall",
            "plain_wall peg_wall utility_wall",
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
        ("cnc_operator_station", -995, -1025, 0, 0),
        ("swarf_hopper", -1862, -1100, 0, 0),
        ("hand_truck", -2286, -1536, 0, 1),
        ("tool_exchange_bench", -1260, 1550, 0, 0),
        ("toolholder_rack", -1817, 1652, RAIL, 0),
        *(
            (key, -1817 + u, 1652, RAIL + RACK_TOP - HOLDER_BASE, 0)
            for key, u in zip(TOOLS, POCKETS, strict=True)
        ),
        ("bench_micrometer", -1340, 1660, RAIL, 0),
        ("dial_bore_gauge", -898, 1647, RAIL, 0),
        ("dial_comparator", -596, 1656, RAIL, 0),
        ("limit_plug_gauge", -923, 1420, RAIL, 0),
        ("caliper", -1280, 1410, RAIL, 0),
        ("flanged_bronze_bushing", -1840, 1414, RAIL, 0),
        ("bearing_inner_race", -1710, 1414, RAIL, 0),
        ("poly_v_pulley", -1558, 1414, RAIL, 0),
        ("pipe_ferrule", -597, 1420, RAIL, 0),
        ("field_case_480mm", -1780, 1550, 160, 0),
        ("field_case_360mm", -1260, 1550, 160, 0),
        ("precision_gauge_case", -841, 1550, 160, 0),
        ("work_table", 2218, 30, 0, -1),
        *(
            _item
            for i, k in enumerate(
                ("internal_bore_gripper", "roller_feed_gripper", "precision_tweezers")
            )
            for _item in _racked_tool(k, 2404, 671 - 341 * i, 923, -1)
        ),
        ("instrument_case", 2374, -553, 923, -1),
        ("teach_pendant", 1976, -600, 923, -1),
        ("centering_jig", 1996, 46, 923, -1),
        ("compression_load_cell", 1986, 368, 923, -1),
        ("sealed_drive_case", 1981, 705, 923, -1),
        ("flanged_drive_spindle", 1975, -240, 923, -1),
        ("field_case_480mm", 2226, -427, 210.445, -1),
        ("field_case_360mm", 2226, 134, 210.445, -1),
        ("field_case_300mm", 2226, 561, 210.445, -1),
        ("workshop_trolley", 2030, -1580, 0, 0),
        ("field_case_480mm", 2030, -1580, 108, 0),
        ("wire_tote", 2030, -1580, 483, 0),
        ("service_caddy", 1905, -1580, 858, 0),
        ("optical_tachometer", 2185, -1589, 858, 0),
        ("open_end_wrench", 2291, -1582, 858, 0),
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
