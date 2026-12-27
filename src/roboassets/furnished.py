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
            "studio_oak_floor",
            "wainscot_wall curtained_bay feature_wall mirror_wall panel_door",
            "plain_wall mirror_wall mullion_bay flush_door",
        ),
        *_move(layouts["guest_suite"], dy=950),
        ("piano_bench_1100mm", 0, -1218, 0, 0),
        ("cabin_spinner", -1640, -1143, 0, 0),
        ("checked_suitcase", -2110, -1180, 0, 0),
        ("mantel_clock", -2270, 796, 716, 1),
        ("potted_rubber_tree", -2890, 1767, 0, 1),
        ("coir_mat", 1830, 1320, 0, 0),
        ("end_table", 3390, 392, 0, 0),
        ("tabletop_radio", 3390, 392, 582, 0),
        ("tray_service_robot", 1885, -1120, 0, 0),
        ("cup", 1819, -1160, 865, 0),
        ("cup", 1951, -1160, 865, 0),
        ("butter_waffle", 1885, -1160, 592, 0),
        ("berry_tart", 1885, -1160, 319, 0),
    )
    layouts["studio_lounge"] = (
        *shell(
            "oak_apartment_floor",
            "acoustic_wall curtained_bay barn_slider",
            "picture_bay batten_wall plain_wall",
        ),
        *_move(layouts["studio_lounge"], dy=830),
        *_library(-2330, 730, 1),
        ("potted_rubber_tree", -2420, -1040, 0, 1),
        ("mantel_clock", 2270, 891, 526, -1),
        ("robot_dog", 1342, -1370, 0, 0),
        ("end_table", 2070, -1510, 0, -1),
        ("tea_cup", 2050, -1550, 582, 0),
        ("book", 2160, -1390, 582, 0),
    )
    layouts["reading_room"] = (
        *shell(
            "oak_apartment_floor",
            "batten_wall curtained_bay barn_slider",
            "shoji_slider plain_wall wainscot_wall",
        ),
        *layouts["reading_room"],
        *_library(-2050, 1770, 0),
        ("potted_rubber_tree", -2015, -1482, 0, 1),
        ("end_table", 2380, -1305, 0, 0),
        ("tea_cup", 2265, -1393, 582, 0),
        ("book", 2432, -1286, 582, 0),
        ("glasses_case", 2415, -1144, 582, 0),
        ("telepresence_robot", 1294, -869, 0, 0),
    )
    layouts["apartment_entry"] = (
        *shell(
            "walnut_parquet_floor",
            "panel_door peg_wall mirror_wall",
            "wainscot_wall french_bay",
        ),
        *layouts["apartment_entry"],
        ("coir_mat", -1657, 170, 0, 0),
        ("walking_shoe", -364, 1313, 19, 0),
        ("walking_shoe", -229, 1313, 19, 0),
        ("walking_shoe", 232, 1313, 237, 0),
        ("walking_shoe", 365, 1313, 237, 0),
        ("bifold_wallet", 1166, 1270, 766, 0),
        ("earbud_case", 1312, 1320, 766, 0),
        ("reference_volumes", 1236, 1270, 19, 0),
        ("glasses_case", 1530, 1270, 760, 0),
        ("cabin_spinner", 1900, 228, 0, -1),
        ("potted_rubber_tree", 1840, -1079, 0, 0),
        ("parcel_delivery_robot", -211, -828, 0, 0),
        ("large_parcel", -211, -809, 381, 0),
        ("parcel_robot_lid", -211, -809, 683, 0),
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
            "workshop_floor",
            "utility_wall pass_through_bay service_door clerestory_bay utility_wall",
            "plain_wall picture_bay peg_wall utility_wall",
        ),
        *_electronics(-1590, 2210),
        ("counter_stool", -2147, 1415, 0, 2),
        *_stores(
            -2890,
            -660,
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
        ("inspection_bench", 1570, 2180, 0, 0),
        ("inspection_coupon", 1250, 2070, 970, 0),
        ("dial_comparator", 1730, 2140, 970, 0),
        ("stocking_trolley", -2300, -2170, 0, 0),
        ("order_tote", -2300, -2170, 288, 1),
        ("operator_pedestal", 2310, -830, 0, 0),
    )
    layouts["drive_assembly"] = (
        *shell(
            "workshop_floor",
            "utility_wall louver_bay utility_wall plain_wall panic_exit",
            "peg_wall mullion_bay peg_wall utility_wall",
        ),
        ("assembly_bench", -892, 2107, 0, 0),
        ("bench_vise", -1580, 1974, 985, 0),
        ("induction_motor", -819, 2058, 985, 0),
        ("gearmotor", -407, 2045, 985, 0),
        ("work_light", -92, 2091, 985, 0),
        ("work_table", 186, -488, 0, 0),
        ("six_axis_robot", 4, -488, 923, 0),
        ("flanged_drive_spindle", 166.17967, -631.93807, 923, 0),
        *_move(layouts["drive_assembly"], 553, -481, 923),
        ("bearing_tray", 735, -249, 923, 0),
        ("motor_tray", -259, -580, 210.445, 0),
        ("line_tote", 561, -552, 210.445, 0),
        ("stocking_trolley", -2063, -1003, 0, 0),
        ("counter_stool", 1830, -1480, 0, 2),
        ("operator_pedestal", 1840, -865, 0, 0),
        ("return_crate", -2063, -1003, 288, 0),
    )
    layouts["fixture_station"] = (
        *shell(
            "workshop_floor",
            "service_door plain_wall peg_wall notice_wall plain_wall",
            "plain_wall mullion_bay peg_wall utility_wall",
        ),
        *_stores(
            2090,
            2320,
            ("return_crate", "line_tote motor_tray", "bearing_tray wire_tote", "service_caddy"),
            0,
        ),
        ("inspection_bench", -149, 2160, 0, 0),
        ("bench_multimeter", -447, 2061, 970, 0),
        ("inspection_coupon", -172, 2027, 970, 0),
        ("logic_probe_station", 156, 2096, 970, 0),
        ("work_table", -163, -530, 0, 0),
        ("seven_axis_cobot", -522, -530, 923, 0),
        ("brass_valve_insert", -331.90815, -535, 923, 0),
        *_move(layouts["fixture_station"], 112, -478, 923),
        ("small_parts_hopper", 501, -322, 923, 0),
        ("small_parts_hopper", 501, -566, 923, 0),
        ("wire_tote", -620, -569, 210.445, 0),
        ("shaft_tray", -90, -569, 210.445, 0),
        ("counter_stool", 1120, -580, 0, -1),
        ("stocking_trolley", -1950, -1230, 0, 0),
        ("return_crate", -1950, -1230, 288, 0),
    )
    layouts["positioning_bench"] = (
        *shell(
            "workshop_floor",
            "transom_bay notice_wall utility_wall plain_wall office_door",
            "plain_wall mullion_bay peg_wall utility_wall",
        ),
        *_move(layouts["positioning_bench"], -1160, 2260),
        ("whiteboard_stand", -2167, -612, 0, 1),
        ("work_table", 295, -527, 0, 0),
        ("desktop_teaching_arm", -227, -669, 923, 0),
        ("square_dowel", -58.12128, -669, 923, 0),
        ("laptop", 781, -682, 923, 0),
        ("mouse", 1057, -698, 923, 0),
        ("digital_oscilloscope", 827, -285, 923, 0),
        ("linear_actuator", 294, -566, 923, 0),
        ("optical_stage", 342, -264, 923, 0),
        ("relay_tray", 46, -523, 210.445, 0),
        ("counter_stool", 843, -1290, 0, 2),
        ("inspection_bench", 238, 2145, 0, 0),
        ("caliper", 116, 1955, 970, 0),
        ("dial_comparator", 430, 2115, 970, 0),
    )


def restaurants(layouts):
    layouts["breakfast_buffet"] = (
        *shell(
            "terrazzo_lobby_floor",
            "tile_wall tile_wall pass_through_bay transom_bay clerestory_bay service_door",
            "storefront_bay wainscot_wall picture_bay",
        ),
        *_move(layouts["breakfast_buffet"], dy=2260),
        ("toast_rack", 1053, 2459, 900, 0),
        ("dish_return_station", 2460, 2260, 0, 0),
        ("potted_rubber_tree", -2880, -2240, 0, 1),
        ("standing_lectern", 3424, -1636, 0, 0),
        *cafe_table(-2680, -180),
        *cafe_table(-449, -1780),
        *cafe_table(2050, -190),
        ("tray_service_robot", -565, 101, 0, 0),
        ("iced_cupcake", -633, 30, 865, 0),
        ("iced_cupcake", -493, 30, 865, 0),
        ("chocolate_eclair", -565, 32, 592, 0),
        ("toast_rack", -565, 60, 319, 0),
        ("standing_lantern", 3360, 990, 0, 0),
        ("toast_tongs", 620, 1980, 900, 1),
        ("coffee_tin", -1680, 2240, 215, 0),
        ("tea_box", -1475, 2200, 215, 0),
        ("cocoa_tin", -1300, 2210, 215, 0),
        ("nut_butter", 760, 2450, 900, 0),
        ("honey_jar", 600, 2450, 900, 0),
        ("tea_tin", -1420, 2510, 1296, 0),
        ("sugar_jar", -1230, 2510, 1296, 0),
    )
    layouts["restaurant_kitchen"] = (
        *shell(
            "cafe_tile_floor",
            "tile_wall utility_wall pass_through_bay picture_bay tile_wall",
            "service_door tile_wall utility_wall tile_wall",
        ),
        *_move(layouts["restaurant_kitchen"][:6], dy=1410),
        *_move(layouts["restaurant_kitchen"][6:12], dy=-250),
        *_move(layouts["restaurant_kitchen"][12:], dy=1410),
        ("pbr_frying_pan", -848, 2045, 917, 0),
        ("pbr_hemlagad_saucepan", -510.75, 2345, 917, 2),
        ("pbr_enameled_dutch_oven", -935, 2345, 917, 0),
        ("pbr_cast_iron_skillet", -160, -1090, 215, 0),
        ("butter_waffle", 69, 2141, 900, 0),
        ("butter_waffle", 268, 2141, 900, 0),
        ("butter_waffle", 467, 2141, 900, 0),
        ("wire_tote", -2007, 2156, 215, 0),
        ("wire_tote", -1630, 2156, 215, 0),
        ("plate_stacker", 1818, 2191, 956, 0),
        ("condiment_caddy", 2164, 2154, 956, 0),
        ("casserole", -1110, -1092, 215, 0),
        ("full_hotel_pan", 385, -1095, 215, 0),
        ("herb_pot", 585, -1318, 900, 0),
        ("tray_service_robot", 1767, -817, 0, 0),
        ("serving_cloche", 1767, -857, 865, 0),
        ("berry_tart", 1767, -857, 592, 0),
        ("raspberry_mousse", 1767, -857, 319, 0),
        ("stocking_trolley", -2744, -1621, 0, 0),
        ("return_crate", -2744, -1621, 288, 1),
        ("pass_station", 2120, -2290, 0, 2),
        ("menu_rail", 2120, -2390, 1436, 2),
        ("bread_board", 1780, -2200, 900, 2),
        ("braided_loaf", 1780, -2200, 929, 2),
        ("flatware_bin", 2470, -2230, 900, 2),
        ("dish_soap", -2007, 2156, 221, 0),
        ("dishcloth", -1740, 2350, 215, 0),
        ("sponge", -1510, 2320, 215, 0),
        ("hot_sauce", -635, -1290, 900, 2),
        ("ketchup", -805, -1280, 900, 2),
        ("soy_sauce", -930, -1285, 900, 2),
        ("toast_tongs", 1790, -2450, 900, 1),
        ("sauce_dish", 2100, -2110, 900, 2),
        ("kitchen_timer", 2240, -2455, 900, 2),
        ("olive_oil", 2650, -2450, 900, 2),
        ("vinegar", 2530, -2450, 900, 2),
        ("tomato_paste", 1800, -2160, 215, 2),
        ("corn_tin", 1940, -2160, 215, 2),
        ("beans_tin", 2080, -2160, 215, 2),
        ("tuna_tin", 2220, -2160, 215, 2),
        ("soup_tin", 2360, -2160, 215, 2),
        ("pasta_box", 2490, -2160, 215, 2),
        ("rice_box", 2630, -2160, 215, 2),
        ("pasta_sauce", 1850, -2400, 215, 2),
        ("slotted_spatula", 147, -842, 900, 1),
        ("cinnamon_jar", 718, -1050, 900, 2),
        ("pbr_measuring_spoons", -348, -860, 900, 2),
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
        *shell(
            "market_tile_floor",
            "plain_wall clerestory_bay transom_bay storefront_bay",
            "plain_wall picture_bay glass_slider",
        ),
        *_move(layouts["supermarket_aisle"][:-2], dy=2034),
        *_move(layouts["supermarket_aisle"][-2:], -1750, 524),
        *_cool_drinks(-2930, 1580, 1),
        ("instant_yeast", -2265, -317, 459, 1),
        ("corn_flakes", -2608, -317, 459, 1),
        ("pineapple_juice", -2435, -317, 459, 0),
        ("inventory_scan_robot", 1158, 280, 0, 1),
        ("queue_rail", -2290, -1351, 0, 0),
        *_cool_drinks(-600, -1770),
        *_cool_drinks(560, -1770),
        ("express_kiosk", 2670, -1780, 0, 1),
        ("stocking_trolley", 2690, 1610, 0, 0),
        ("return_crate", 2690, 1610, 288, 0),
    )
    layouts["chilled_aisle"] = (
        *shell(
            "quarry_kitchen_floor",
            "utility_wall clerestory_bay plain_wall service_door",
            "transom_bay mullion_bay",
        ),
        *_move(layouts["chilled_aisle"][:-1], dy=1120),
        *_move(layouts["chilled_aisle"][-1:], -2580, 1820),
        ("kefir", -2012, 1187, 8, 0),
        ("cheddar_block", -1817, 1187, 8, 0),
        ("produce_scale", -2253, -390, 0, 1),
        ("stocking_trolley", -842, -1006, 0, 0),
        ("return_crate", -842, -1209, 288, 0),
        ("hand_basket", -842, -800, 288, 0),
        ("rg_mobile_duo", 180, -1105, 0, -1),
        ("express_kiosk", 2240, -1650, 0, 1),
        ("queue_rail", 830, -1880, 0, 0),
    )
    layouts["market_checkout"] = (
        *shell(
            "market_tile_floor",
            "storefront_bay picture_bay tile_wall panel_door",
            "plain_wall storefront_bay picture_bay",
        ),
        *_move(layouts["market_checkout"][:-2], dy=176),
        *_move(layouts["market_checkout"][-2:-1], -620, -664),
        *_move(layouts["market_checkout"][-1:], 0, 176),
        *_cool_drinks(-2420, 2310),
        ("express_kiosk", -776, 2320, 0, 0),
        ("express_kiosk", 75, 2320, 0, 0),
        ("shopping_tote", -1900, -1666, 459, 0),
        ("humanoid_robot", 170, 815, 0, 0),
        ("queue_rail", 648, -2369, 0, 0),
        ("paper_grocery_bag", 2576, -2070, 0, 0),
        ("potted_rubber_tree", 3000, 1100, 0, 0),
        ("express_kiosk", 966, 2320, 0, 0),
        ("queue_rail", -2010, -2310, 0, 0),
    )
    layouts["neighborhood_market"] = (
        ("market_tile_floor", 100, 0, -THICKNESS, 0),
        *layouts["neighborhood_market"],
        ("inventory_scan_robot", 272, 792, 0, 1),
        ("basmati_rice", -2520, 1245, 459, 0),
        ("corn_flakes", -2260, 1125, 459, 0),
        ("kefir", 2687, 1467, 8, 0),
        ("cheddar_block", 2873, 1467, 8, 0),
        ("potted_rubber_tree", 2918, -2471, 0, 0),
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
            "warehouse_floor",
            "utility_wall clerestory_bay transom_bay utility_wall panic_exit utility_wall transom_bay",
            "plain_wall peg_wall picture_bay utility_wall utility_wall",
        ),
        *_move(machines[:3], -750, 1640),
        *_move(machines[3:], -1180, -560),
        *_gantry(2900, -1212),
        ("cell_screen", 3035, -254, 0, 0),
        ("operator_pedestal", 2101, -2136, 0, 0),
        ("inspection_tote", -910, -2327, 0, 0),
        ("stocking_trolley", -3851, 459, 0, 1),
        ("order_tote", -3851, 459, 288, 0),
        *_stores(
            2980,
            2720,
            (
                "return_crate",
                "servo_motor gearmotor",
                "line_tote shaft_tray",
                "conveyor_drive induction_motor",
            ),
        ),
        ("hand_truck", -4080, -2300, 0, 1),
        ("swarf_hopper", -3620, 2560, 0, 0),
        ("workshop_trolley", 4080, 630, 0, 0),
        ("precision_gauge_case", 4080, 630, 858, 0),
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
        ("counter_stool", 2150, 1450, 0, 2),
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
        ("work_table", 1750, -2330, 0, 0),
        ("inspection_tote", 1222, -2295, 923, 0),
        ("inspection_coupon", 1746, -2444, 923, 0),
        ("inspection_coupon", 1746, -2230, 923, 0),
        ("bench_multimeter", 2262, -2330, 923, 0),
        ("return_crate", 1752, -2328, 210.445, 0),
        ("operator_pedestal", -2830, -930, 0, 1),
        ("hand_truck", -2830, -1940, 0, 1),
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
        ("checked_suitcase", 1393, -3734, 0, 0),
        ("overnight_roller", 780, -3566, 0, 0),
        ("street_sweeper_robot", -218, -4506, 0, 1),
        ("street_kiosk", 5588, -3021, 0, 0),
        ("street_lamp", 6212, 4992, 0, 0),
        ("street_lamp", -6373, 4992, 0, 0),
        *(("pedestrian_fence", -5100 + i * 1710, 5067, 0, 0) for i in range(7)),
        ("bike_stand", 6313, -3424, 0, 0),
        ("bike_stand", 6313, -4203, 0, 0),
        ("queue_rail", -5900, -2600, 0, 1),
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
        *_cargo(-1580, -1190, 0),
        ("robot_forklift", 1240, -1234, 0, 0),
        ("two_deck_half_pallet", 1240, -1742.25, 0, 0),
        ("large_parcel", 1240, -1742.25, 129, 0),
        ("stringer_export_pallet", 2985, -1516, 0, 0),
        ("order_tote", 2985, -1736, 129, 0),
        ("order_tote", 2985, -1296, 129, 0),
        ("operator_pedestal", 3801, -2061, 0, -1),
        ("bollard", 3873, -495, 0, 0),
        ("bollard", 3873, -2975, 0, 0),
        ("hand_truck", -3630, -2860, 0, 1),
        ("traffic_barrier", 4200, -1730, 0, 1),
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
        ("stocking_trolley", -3184, -4149, 0, 1),
        ("large_parcel", -3184, -4149, 288, 0),
        ("stringer_export_pallet", 4754, -4780, 0, 0),
        *_cargo(4754, -4780, 0),
        ("street_kiosk", 6021, -5062, 0, 0),
        ("hand_truck", -4870, -5300, 0, 1),
        ("pallet_stacker", 6420, 270, 0, 1),
        ("bollard", -5360, 60, 0, 0),
        ("bollard", -5360, 3310, 0, 0),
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
        ("collection_lockers", -8026, -5800, 0, 0),
        ("packing_bench", -4540, -5700, 0, 2),
        ("packing_tape", -4720, -5610, 936, 0),
        ("small_parcel", -4150, -5660, 936, 0),
        ("stocking_trolley", 9820, -5610, 0, 0),
        ("line_tote", 9820, -5610, 288, 0),
    )
