"""Room fittings around the reusable furniture, shop and transport groups.

Slabs end at z=0. Object heights are relative to that walking surface. Positions
and the exact fit of shelves, arm bases and payloads are in millimetres.
"""

from .cell_equipment import DECK_HEIGHT
from .flooring import THICKNESS
from .robot_rooms import cafe_table, shell


def _move(group, dx=0, dy=0, dz=0):
    for name, x, y, z, turn in group:
        yield name, x + dx, y + dy, z + dz, turn


def _library(x, y, turn):
    """Leave gaps between volumes and display pieces on the five real shelves."""
    for name, u, level in (
        ("reference_volumes", -226, 0),
        ("reference_volumes", 201, 0),
        ("reference_volumes", 207, 1),
        ("reference_volumes", -216, 2),
        ("mantel_clock", 196, 2),
        ("reference_volumes", 205, 3),
        ("tabletop_radio", -205, 3),
        ("reference_volumes", -222, 4),
        ("reference_volumes", 195, 4),
    ):
        yield name, x if turn else x + u, y + u if turn else y, 19 + 358.2 * level, turn


def homes(layouts):
    layouts["guest_suite"] = (
        *shell(
            "oak_apartment_floor",
            "wainscot_wall curtained_bay feature_wall panel_door",
            "plain_wall mirror_wall mullion_bay",
        ),
        *_move(layouts["guest_suite"], dy=950),
        ("piano_bench_1100mm", 0, -578, 0, 0),
        ("cabin_spinner", -1210, -763, 0, 0),
        ("checked_suitcase", -1680, -800, 0, 0),
        ("mantel_clock", -1740, 796, 716, 1),
        ("potted_rubber_tree", -2320, 1767, 0, 1),
        ("coir_mat", 2198, 1750, 0, 0),
        ("end_table", 2400, 392, 0, 0),
        ("tabletop_radio", 2400, 392, 582, 0),
        ("tray_service_robot", 985, -1120, 0, 0),
        ("cup", 919, -1160, 865, 0),
        ("cup", 1051, -1160, 865, 0),
        ("butter_waffle", 985, -1160, 592, 0),
        ("berry_tart", 985, -1160, 319, 0),
    )
    layouts["studio_lounge"] = (
        *shell(
            "walnut_parquet_floor",
            "acoustic_wall curtained_bay feature_wall",
            "picture_bay batten_wall",
        ),
        *_move(layouts["studio_lounge"], dy=388),
        *_library(-1580, 288, 1),
        ("potted_rubber_tree", -1880, -1040, 0, 1),
        ("mantel_clock", 1600, 449, 526, -1),
        ("robot_dog", 942, -1030, 0, 0),
    )
    layouts["reading_room"] = (
        ("reading_room_floor", 60, -80, -THICKNESS, 0),
        *layouts["reading_room"],
        *_library(-1430, 988, 0),
        ("potted_rubber_tree", -1645, -972, 0, 1),
        ("end_table", 1990, -755, 0, 0),
        ("tea_cup", 1875, -843, 582, 0),
        ("book", 2042, -736, 582, 0),
        ("glasses_case", 2025, -594, 582, 0),
        ("telepresence_robot", 1064, -689, 0, 0),
    )
    layouts["apartment_entry"] = (
        ("foyer_stone_floor", 0, -100, -THICKNESS, 0),
        *layouts["apartment_entry"],
        ("coir_mat", -1097, 637, 0, 0),
        ("walking_shoe", -364, 973, 19, 0),
        ("walking_shoe", -229, 973, 19, 0),
        ("walking_shoe", 232, 973, 237, 0),
        ("walking_shoe", 365, 973, 237, 0),
        ("bifold_wallet", 906, 930, 766, 0),
        ("earbud_case", 1052, 980, 766, 0),
        ("reference_volumes", 976, 930, 19, 0),
        ("glasses_case", 1270, 930, 760, 0),
        ("cabin_spinner", 1480, 228, 0, -1),
        ("potted_rubber_tree", 1420, -1079, 0, 0),
        ("parcel_delivery_robot", -11, -508, 0, 0),
        ("large_parcel", -11, -489, 381, 0),
        ("parcel_robot_lid", -11, -489, 683, 0),
    )


def _stores(x, y, bins, turn=0):
    """Stock an open utility rack. Leave any empty levels accessible."""
    yield "utility_rack", x, y, 0, turn
    for i, row in enumerate(bins):
        names = row.split()
        for j, key in enumerate(names):
            u = ((j + 0.5) / len(names) - 0.5) * 1040
            yield key, x if turn else x + u, y + u if turn else y, 85 + i * 391.25, turn


def _electronics(x, y):
    return (
        ("electronics_bench", x, y, 0, 0),
        ("digital_oscilloscope", x - 318, y + 45, 904, 0),
        ("dual_channel_supply", x + 348, y + 47, 904, 0),
        ("logic_probe_station", x - 109, y - 195, 904, 0),
        ("circuit_board", x + 129, y - 251, 904, 0),
    )


def benches(layouts):
    layouts["slide_assembly"] = (
        *shell(
            "technical_floor",
            "utility_wall pass_through_bay service_door",
            "plain_wall picture_bay",
        ),
        *_electronics(-585, 1092),
        ("counter_stool", -747, 345, 0, 2),
        *_stores(
            -1510,
            -697,
            (
                "line_tote",
                "motor_tray shaft_tray",
                "sensor_reflector line_stop_block",
                "wire_tote wire_tote",
            ),
            1,
        ),
        ("work_table", 327, -702, 0, 0),
        ("scara_pick_robot", -17, -702, 923, 0),
        ("limit_switch_module", 93, -869, 923, 0),
        *_move(layouts["slide_assembly"], 493, -652, 923),
        ("work_light", 937, -434, 923, 0),
        ("bench_multimeter", 1013, -829, 923, 0),
        ("return_crate", 330, -732, 210.445, 0),
    )
    layouts["drive_assembly"] = (
        *shell("technical_floor", "utility_wall louver_bay panic_exit", "peg_wall mullion_bay"),
        ("assembly_bench", -432, 996, 0, 0),
        ("bench_vise", -1120, 863, 985, 0),
        ("induction_motor", -359, 947, 985, 0),
        ("gearmotor", 53, 934, 985, 0),
        ("work_light", 368, 980, 985, 0),
        ("work_table", 186, -488, 0, 0),
        ("six_axis_robot", 4, -488, 923, 0),
        ("flanged_drive_spindle", 166.17967, -631.93807, 923, 0),
        *_move(layouts["drive_assembly"], 553, -481, 923),
        ("bearing_tray", 735, -249, 923, 0),
        ("motor_tray", -259, -580, 210.445, 0),
        ("line_tote", 561, -552, 210.445, 0),
        ("stocking_trolley", -1353, -913, 0, 0),
        ("counter_stool", 1308, -1151, 0, 1),
    )
    layouts["fixture_station"] = (
        *shell("technical_floor", "service_door utility_wall peg_wall", "mullion_bay plain_wall"),
        *_stores(
            1317,
            1135,
            ("return_crate", "line_tote motor_tray", "bearing_tray wire_tote", "service_caddy"),
            0,
        ),
        ("inspection_bench", 11, 1070, 0, 0),
        ("bench_multimeter", -287, 971, 970, 0),
        ("inspection_coupon", -12, 937, 970, 0),
        ("logic_probe_station", 316, 1006, 970, 0),
        ("work_table", -163, -530, 0, 0),
        ("seven_axis_cobot", -522, -530, 923, 0),
        ("brass_valve_insert", -331.90815, -535, 923, 0),
        *_move(layouts["fixture_station"], 112, -478, 923),
        ("small_parts_hopper", 501, -322, 923, 0),
        ("small_parts_hopper", 501, -566, 923, 0),
        ("wire_tote", -620, -569, 210.445, 0),
        ("shaft_tray", -90, -569, 210.445, 0),
        ("counter_stool", 1267, -545, 0, -1),
    )
    layouts["positioning_bench"] = (
        *shell("technical_floor", "transom_bay notice_wall office_door", "plain_wall mullion_bay"),
        *_move(layouts["positioning_bench"], -952, 1090),
        ("whiteboard_stand", -1597, -682, 0, 1),
        ("work_table", 295, -527, 0, 0),
        ("desktop_teaching_arm", -227, -669, 923, 0),
        ("square_dowel", -58.12128, -669, 923, 0),
        ("laptop", 781, -682, 923, 0),
        ("mouse", 1057, -698, 923, 0),
        ("digital_oscilloscope", 827, -285, 923, 0),
        ("linear_actuator", 294, -566, 923, 0),
        ("optical_stage", 342, -264, 923, 0),
        ("relay_tray", 46, -523, 210.445, 0),
        ("counter_stool", 821, -1305, 0, 2),
    )


def restaurants(layouts):
    layouts["breakfast_buffet"] = (
        *shell(
            "cafe_tile_floor",
            "service_door tile_wall pass_through_bay transom_bay clerestory_bay",
            "storefront_bay wainscot_wall picture_bay",
        ),
        *_move(layouts["breakfast_buffet"], dy=2260),
        ("toast_rack", 1053, 2459, 900, 0),
        ("dish_return_station", 2460, 2260, 0, 0),
        ("potted_rubber_tree", -2880, -2240, 0, 1),
        ("standing_lectern", 2604, -1886, 0, 0),
        *cafe_table(-2090, 108),
        *cafe_table(-449, -1550),
        *cafe_table(1178, 108),
        ("tray_service_robot", -565, 101, 0, 0),
        ("iced_cupcake", -633, 30, 865, 0),
        ("iced_cupcake", -493, 30, 865, 0),
        ("chocolate_eclair", -565, 32, 592, 0),
        ("toast_rack", -565, 60, 319, 0),
    )
    layouts["restaurant_kitchen"] = (
        *shell(
            "quarry_kitchen_floor",
            "tile_wall utility_wall pass_through_bay picture_bay",
            "service_door tile_wall utility_wall",
        ),
        *_move(layouts["restaurant_kitchen"], dy=377),
        ("saucepan", -849, 1012, 917, 0),
        ("casserole", -405, 1312, 917, 0),
        ("butter_waffle", 69, 1108, 900, 0),
        ("butter_waffle", 268, 1108, 900, 0),
        ("butter_waffle", 467, 1108, 900, 0),
        ("wire_tote", -2007, 1123, 215, 0),
        ("wire_tote", -1630, 1123, 215, 0),
        ("plate_stacker", 1818, 1158, 956, 0),
        ("condiment_caddy", 2164, 1121, 956, 0),
        ("casserole", -1110, -465, 215, 0),
        ("full_hotel_pan", 150, -468, 215, 0),
        ("herb_pot", 585, -691, 900, 0),
        ("tray_service_robot", 1457, -912, 0, 0),
        ("serving_cloche", 1457, -952, 865, 0),
        ("berry_tart", 1457, -952, 592, 0),
        ("raspberry_mousse", 1457, -952, 319, 0),
        ("stocking_trolley", -2294, -1081, 0, 0),
        ("return_crate", -2294, -1081, 288, 1),
    )


def _cool_drinks(x, y, turn=0):
    """A self-contained endcap with three case sizes and single servings."""
    yield "aisle_endcap", x, y, 0, turn
    for level, (name, count, pitch) in enumerate(
        (
            ("ginger_ale", 3, 268),
            ("tonic_water", 3, 278),
            ("energy_drink", 3, 259),
            ("fruit_seltzer", 5, 162),
        )
    ):
        for i in range(count):
            u = (i - (count - 1) / 2) * pitch
            yield (
                name,
                x + 100 if turn else x + u,
                y + u if turn else y - 100,
                160 + 332 * level,
                turn,
            )


def markets(layouts):
    layouts["supermarket_aisle"] = (
        *shell("aisle_floor", "plain_wall clerestory_bay transom_bay", "plain_wall picture_bay"),
        *_move(layouts["supermarket_aisle"], dy=874),
        *_cool_drinks(-1834, 427, 1),
        ("instant_yeast", -515, 33, 459, 1),
        ("corn_flakes", -858, 33, 459, 1),
        ("pineapple_juice", -685, 33, 459, 0),
        ("inventory_scan_robot", 1108, -470, 0, 1),
        ("queue_rail", -1350, -1051, 0, 0),
    )
    layouts["chilled_aisle"] = (
        *shell("aisle_floor", "utility_wall clerestory_bay plain_wall", "transom_bay mullion_bay"),
        *_move(layouts["chilled_aisle"], dy=710),
        ("kefir", 568, 77, 8, 0),
        ("cheddar_block", 763, 77, 8, 0),
        ("produce_scale", -1753, -660, 0, 1),
        ("stocking_trolley", -842, -706, 0, 0),
        ("return_crate", -842, -909, 288, 0),
        ("hand_basket", -842, -500, 288, 0),
        ("rg_mobile_duo", 180, -805, 0, -1),
    )
    layouts["market_checkout"] = (
        *shell(
            "quarry_kitchen_floor",
            "storefront_bay panel_door picture_bay",
            "plain_wall storefront_bay",
        ),
        *_move(layouts["market_checkout"], dy=176),
        *_cool_drinks(-1921, 1450),
        ("express_kiosk", -776, 1410, 0, 0),
        ("express_kiosk", 75, 1410, 0, 0),
        ("shopping_tote", -1280, -826, 459, 0),
        ("humanoid_robot", 170, 815, 0, 0),
        ("queue_rail", 188, -1549, 0, 0),
        ("paper_grocery_bag", 1906, -677, 0, 0),
        ("potted_rubber_tree", 2471, 1427, 0, 0),
    )
    layouts["neighborhood_market"] = (
        ("market_tile_floor", 100, 0, -THICKNESS, 0),
        *layouts["neighborhood_market"],
        ("inventory_scan_robot", 272, 792, 0, 1),
        ("basmati_rice", -2310, 1020, 459, 0),
        ("corn_flakes", -2050, 900, 459, 0),
        ("kefir", 1827, 1147, 8, 0),
        ("cheddar_block", 2013, 1147, 8, 0),
        ("potted_rubber_tree", 3158, -2471, 0, 0),
        ("paper_grocery_bag", 1410, -2152, 0, 0),
    )


def _gantry(x, y):
    return (
        ("robot_cell_plinth", x, y, 0, 0),
        ("cartesian_gantry_robot", x, y, DECK_HEIGHT, 0),
        ("sealed_drive_case", x - 264, y - 170, DECK_HEIGHT + 70, 0),
        ("sealed_drive_case", x - 264, y + 16, DECK_HEIGHT + 70, 0),
        ("sealed_drive_case", x - 264, y + 202, DECK_HEIGHT + 70, 0),
    )


def _picker(x, y):
    return (
        ("robot_cell_plinth", x, y, 0, 0),
        ("delta_picker_robot", x, y, DECK_HEIGHT, 0),
        ("inspection_coupon", x - 118, y - 55, DECK_HEIGHT + 48, 0),
    )


def production(layouts):
    machines = layouts["machine_shop"]
    layouts["machine_shop"] = (
        *shell(
            "workshop_floor",
            "utility_wall clerestory_bay transom_bay utility_wall panic_exit",
            "plain_wall peg_wall picture_bay utility_wall",
        ),
        *_move(machines[:3], -302, 1026),
        *_move(machines[3:], -564, -413),
        *_gantry(2318, -1212),
        ("cell_screen", 2455, -254, 0, 0),
        ("operator_pedestal", 1521, -2136, 0, 0),
        ("inspection_tote", -910, -2327, 0, 0),
        ("stocking_trolley", -2866, 459, 0, 1),
        ("order_tote", -2866, 459, 288, 0),
        *_stores(
            1916,
            2187,
            (
                "return_crate",
                "servo_motor gearmotor",
                "line_tote shaft_tray",
                "conveyor_drive induction_motor",
            ),
        ),
    )
    layouts["inspection_line"] = (
        *shell(
            "workshop_floor",
            "plain_wall utility_wall service_door clerestory_bay transom_bay",
            "plain_wall clerestory_bay studio_bay",
        ),
        *(
            (name, -1850 - y, 326 + x, z, turn + 1)
            for name, x, y, z, turn in layouts["inspection_line"]
        ),
        ("stocking_trolley", -1850, -2530, 0, 1),
        ("line_tote", -1850, -2530, 288, 1),
        *_picker(1822, -292),
        ("operator_pedestal", 2859, -435, 0, 0),
        ("cell_screen", 955, -310, 0, 1),
        *_electronics(1960, 2233),
        ("counter_stool", 1897, 1510, 0, 2),
        *_stores(
            -2920,
            1557,
            (
                "line_tote motor_tray",
                "gearmotor servo_motor",
                "wire_tote wire_tote",
                "shaft_tray bearing_tray",
            ),
            1,
        ),
        ("work_table", 1900, -2080, 0, 0),
        ("inspection_tote", 1372, -2045, 923, 0),
        ("inspection_coupon", 1896, -2194, 923, 0),
        ("inspection_coupon", 1896, -1980, 923, 0),
        ("bench_multimeter", 2412, -2080, 923, 0),
        ("return_crate", 1902, -2078, 210.445, 0),
    )


def _receiving(x, y, turn=0):
    """A 7.2 m receiving frontage with weather seals and a closed door."""
    yield "dock_shutter", x, y, 0, turn
    for side in (-2700, 2700):
        yield "depot_cladding", x if turn else x + side, y + side if turn else y, 0, turn


def _cargo(x, y, bottom):
    yield "banded_freight_crate", x, y, bottom + 129, 0


def transport(layouts):
    # Keep the boarding area in front of the bus in the initial cutaway.
    layouts["bus_interchange"] = (
        ("transit_paving", 0, 0, -THICKNESS, 2),
        *((name, x, -y, z, turn) for name, x, y, z, turn in layouts["bus_interchange"]),
        ("ticket_machine", -4256, -2838, 0, 0),
        ("ticket_machine", -5028, -2838, 0, 0),
        ("departure_board", -40, -2978, 0, 0),
        ("checked_suitcase", 2393, -3784, 0, 0),
        ("overnight_roller", 1780, -3616, 0, 0),
        ("street_sweeper_robot", -218, -4506, 0, 1),
        ("street_kiosk", 5588, -3021, 0, 0),
        ("street_lamp", 6212, 4992, 0, 0),
        ("street_lamp", -6373, 4992, 0, 0),
        *(("pedestrian_fence", -5100 + i * 1710, 5067, 0, 0) for i in range(7)),
        ("bike_stand", 4503, -3424, 0, 0),
        ("bike_stand", 4503, -4203, 0, 0),
    )
    # The robot replaces a manually operated truck in the active loading lane.
    layouts["loading_dock"] = (
        ("warehouse_floor", 0, 0, -THICKNESS, 0),
        *_receiving(0, 3430),
        ("street_lamp", -4255, 2985, 0, 0),
        *(("traffic_barrier", -4227, y, 0, 1) for y in (-2300, -531, 1238)),
        *(
            (name, x, y - 440 if y > 0 else y, z, turn)
            for name, x, y, z, turn in layouts["loading_dock"]
            if name != "warehouse_forklift"
        ),
        *_cargo(200, 1580, 1505),
        *_cargo(2065, 1580, 1505),
        *_cargo(-1450, -1400, 0),
        ("robot_forklift", 814, -1234, 0, 0),
        ("two_deck_half_pallet", 814, -1742.25, 0, 0),
        ("large_parcel", 814, -1742.25, 129, 0),
        ("stringer_export_pallet", 2345, -1516, 0, 0),
        ("order_tote", 2345, -1736, 129, 0),
        ("order_tote", 2345, -1296, 129, 0),
        ("operator_pedestal", 3801, -2061, 0, -1),
        ("bollard", 3393, -495, 0, 0),
        ("bollard", 3393, -2975, 0, 0),
    )
    layouts["delivery_yard"] = (
        ("dispatch_apron", 0, 0, -THICKNESS, 0),
        *layouts["delivery_yard"],
        *_receiving(-6938, 1660, 1),
        ("collection_lockers", -6447, -3222, 0, 1),
        ("parcel_drop", -5602, -4129, 0, 1),
        ("street_lamp", -6190, -4520, 0, 0),
        ("street_lamp", 6381, 5382, 0, 0),
        *(
            ("traffic_barrier", x, 5690, 0, 0)
            for x in (-5360, -3610, -1860, -110, 1640, 3390, 5140)
        ),
        ("parcel_delivery_robot", -1420, -4315, 0, 0),
        ("large_parcel", -1420, -4296, 381, 0),
        ("parcel_robot_lid", -1420, -4296, 683, 0),
        ("stocking_trolley", -4164, -4149, 0, 1),
        ("large_parcel", -4164, -4149, 288, 0),
        ("stringer_export_pallet", 4754, -4780, 0, 0),
        *_cargo(4754, -4780, 0),
        ("street_kiosk", 6021, -5062, 0, 0),
    )
    layouts["freight_terminal"] = (
        ("freight_apron", 0, 0, -THICKNESS, 0),
        *layouts["freight_terminal"],
        *(_item for x in (-7200, 0, 7200) for _item in _receiving(x, 6350)),
        *(("traffic_barrier", -10220, y, 0, 1) for y in (-5060, -3270, -1480, 310, 2100, 3890)),
        ("street_lamp", -9433, -1278, 0, 0),
        ("street_lamp", 7981, 5741, 0, 0),
        *_cargo(-4570, 4130, 1505),
        *_cargo(-2705, 4130, 1505),
        *_cargo(-6220, 710, 0),
        *_cargo(-6960, -1970, 0),
        ("return_crate", -7100, -3450, 288, 0),
        ("pallet_carrier_robot", 1246, -5270, 0, 1),
        ("stringer_export_pallet", 1239.25, -5270, 319, 1),
        ("banded_freight_crate", 1239.25, -5270, 448, 1),
        ("stringer_export_pallet", 4603, -5466, 0, 0),
        *_cargo(4603, -5466, 0),
        ("stringer_export_pallet", 6058, -5466, 0, 0),
        *_cargo(6058, -5466, 0),
        ("operator_pedestal", -2125, -4378, 0, 0),
        ("collection_lockers", -7026, -5800, 0, 0),
    )
