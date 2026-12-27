"""Furnished cutaways with unobstructed approaches to charging stations.

All placements use bottom origins in mm and quarter turns around +Z. The top of
the continuous floor is at zero. Keep the front and right sides open for viewing.
"""

from .architecture import FIXTURES
from .flooring import FLOORS, THICKNESS


def shell(floor, back, left):
    """Run wall bays along two edges of a slab, measuring the authored modules."""
    base = FLOORS[floor].members[0]
    yield floor, 0, 0, -THICKNESS, 0
    x, y = -base.width / 2 + 86, base.depth / 2 - 86
    for axis, wall in enumerate((back, left)):
        along = 71
        for key in wall.split():
            spec = FIXTURES[key]
            width = 2 * max(abs(b.x) + b.width / 2 for b in spec.members)
            mid = along + width / 2
            yield key, x if axis else x + mid, y - mid if axis else y, 0, axis
            along += width
        if along > (base.depth if axis else base.width) - 86:
            raise ValueError(f"{wall} overhangs {floor}")


def _apartment():
    return (
        *shell(
            "studio_oak_floor",
            "panel_door batten_wall curtained_bay acoustic_wall plain_wall",
            "wainscot_wall french_bay peg_wall wainscot_wall",
        ),
        ("loveseat", 160, 1860, 0, 0),
        ("end_table", -890, 1900, 0, 0),
        ("mushroom_lamp", -890, 1900, 582, 0),
        ("floor_reading_lamp", 1200, 1980, 0, 0),
        ("reading_chair", -1930, 320, 0, 1),
        ("coffee_table", 160, 186, 0, 0),
        ("folded_throw", -86, 186, 428, 0),
        ("television_remote", 311, 180, 428, 0),
        ("remote_caddy", 535, 180, 428, 0),
        ("library_bookcase", -3200, -990, 0, 1),
        ("low_credenza", 3080, -930, 0, -1),
        ("paper_lantern", 3080, -465, 526, -1),
        ("entry_console", -990, -2100, 0, 2),
        ("valet_tray", -1160, -2100, 760, 2),
        ("bedside_lamp", -706, -2100, 760, 2),
        ("vacuum_dock", 1640, 2490, 0, 0),
        ("vacuum_robot", 1640, -684, 0, 0),
        ("potted_rubber_tree", 3040, 2070, 0, 0),
        ("reference_volumes", -3200, -785, 19, 1),
    )


def cafe_table(x, y):
    return (
        ("breakfast_table", x, y, 0, 0),
        ("spindle_chair", x, y - 685, 0, 2),
        ("spindle_chair", x, y + 685, 0, 0),
        ("napkin_dispenser", x + 234, y, 737, 1),
        ("espresso_cup", x - 170, y - 185, 737, 0),
        ("espresso_cup", x + 5, y + 206, 737, 2),
        ("side_plate", x + 10, y - 186, 737, 0),
        ("dinner_fork", x - 104, y - 184, 737, 0),
        ("cold_brew_glass", x + 161, y - 201, 737, 0),
        ("pbr_croissant", x - 186, y + 185, 737, 2),
        ("butter_spreader", x - 70, y + 177, 737, 2),
        ("jam_jar", x - 241, y, 737, 0),
        ("maple_syrup", x - 121, y, 737, 0),
    )


def _cafe():
    return (
        *shell(
            "terrazzo_lobby_floor",
            "tile_wall tile_wall pass_through_bay tile_wall glass_slider",
            "plain_wall storefront_bay picture_bay",
        ),
        ("coffee_station", -1170, 2360, 0, 0),
        ("batch_brewer", -1360, 2280, 900, 0),
        ("espresso_machine", -1020, 2230, 900, 0),
        ("pass_station", 1100, 2360, 0, 0),
        ("menu_rail", 1100, 2460, 1436, 0),
        ("bread_board", 716, 2310, 900, 0),
        ("braided_loaf", 716, 2310, 929, 0),
        ("plate_stacker", 1580, 2295, 900, 0),
        ("dish_return_station", 2530, 2360, 0, 0),
        *cafe_table(-2570, -1430),
        *cafe_table(2010, -1430),
        ("service_robot_dock", -85, 2580, 0, 0),
        ("tray_service_robot", -85, -612, 0, 0),
        # Independent payloads placed on the actual mat faces of the serving robot.
        ("cup", -152, -652, 865, 0),
        ("cup", -18, -652, 865, 0),
        ("berry_tart", -85, -652, 592, 0),
        ("butter_waffle", -85, -652, 319, 0),
        ("wash_station", -2650, 2300, 0, 0),
        ("wire_tote", -2800, 2250, 215, 0),
        ("espresso_scale", 1160, 2270, 900, 0),
        ("espresso_tamper", 989, 2260, 900, 0),
        ("coffee_tin", -1350, 2260, 215, 0),
        ("tea_box", -1160, 2240, 215, 0),
        ("cocoa_tin", -957, 2240, 215, 0),
        ("latte_cup", 1110, 2510, 900, 0),
        ("dishcloth", 1310, 2490, 900, 0),
        ("standing_lectern", 3460, -2210, 0, -1),
        ("potted_rubber_tree", 3580, 900, 0, 0),
    )


def _meeting():
    return (
        *shell(
            "office_carpet_floor",
            "office_door notice_wall mullion_bay acoustic_wall",
            "plain_wall picture_bay acoustic_wall",
        ),
        ("conference_table", -690, -80, 0, 0),
        *(
            ("classroom_chair", x, y, 0, turn)
            for x in (-1450, -690, 70)
            for y, turn in ((-884, 2), (724, 0))
        ),
        ("laptop", -1312, 115, 767, 2),
        ("laptop", 0, -238, 767, 0),
        ("sticky_notes", -1036, -245, 767, 0),
        ("cup", 193, 145, 767, 2),
        ("whiteboard_stand", -2470, -496, 0, 1),
        ("printer_station", 2485, -1620, 0, -1),
        ("low_credenza", -360, 1775, 0, 0),
        ("desk_phone", -885, 1770, 526, 0),
        ("desk_lantern", 201, 1760, 526, 0),
        ("service_robot_dock", 2590, -140, 0, -1),
        ("telepresence_robot", 1360, -140, 0, -1),
        ("tabletop_radio", -315, 1775, 526, 0),
        ("potted_rubber_tree", 2460, 1720, 0, 0),
    )


def _lobby():
    return (
        *shell(
            "terrazzo_lobby_floor",
            "half_glass_door batten_wall storefront_bay feature_wall picture_bay",
            "plain_wall mirror_wall mullion_bay wainscot_wall",
        ),
        ("reception_desk", -807, 1780, 0, 2),
        ("monitor", -1210, 1710, 921, 2),
        ("desk_phone", -206, 1870, 921, 2),
        ("standing_lectern", -2840, 1220, 0, 0),
        ("club_settee", -3070, -1100, 0, 1),
        ("end_table", -3070, 290, 0, 1),
        ("paper_lantern", -3070, 290, 582, 1),
        ("coffee_table", -1830, -1120, 0, 1),
        ("cabin_spinner", -2725, -2340, 0, 0),
        ("checked_suitcase", -2210, -2340, 0, 0),
        ("backless_settee", 2170, -2020, 0, 2),
        ("overnight_roller", 3290, -1920, 0, -1),
        ("floor_reading_lamp", 3190, 2240, 0, 0),
        ("service_robot_dock", 955, 2470, 0, 0),
        ("concierge_robot", 955, -240, 0, 0),
        ("potted_rubber_tree", 3510, 453, 0, -1),
        ("queue_rail", 3327, -281, 0, 0),
        ("printer_station", 3100, 1290, 0, 0),
        ("valet_tray", -790, 1680, 921, 0),
    )


def _warehouse():
    # Face each carrier away from its own pair of charger contacts. The
    # central packing island separates the two clear, marked traffic lanes.
    return (
        *shell(
            "warehouse_floor",
            "utility_wall clerestory_bay service_door utility_wall clerestory_bay transom_bay",
            "plain_wall clerestory_bay utility_wall studio_bay",
        ),
        ("service_robot_dock", -2280, 2975, 0, 0),
        ("parcel_delivery_robot", -2280, -1270, 0, 0),
        ("large_parcel", -2280, -1251, 381, 0),
        ("parcel_robot_lid", -2280, -1251, 683, 0),
        ("service_robot_dock", 2270, 2975, 0, 0),
        ("floor_scrubber_robot", 2270, -984, 0, 0),
        ("stock_rack", -4050, 1360, 0, 1),
        *(
            ("large_parcel", -3997, 1360 + y, 85 + i * 2210 / 7, 1)
            for i in (0, 1, 3, 4, 6)
            for y in (-500, 0, 500)
            if (i, y) not in ((3, 0), (6, -500))
        ),
        ("line_tote", -4050, 1494, 85 + 2 * 2210 / 7, 1),
        ("wire_tote", -4050, 918, 85 + 5 * 2210 / 7, 1),
        ("collection_lockers", -3966, -1901, 0, 1),
        ("packing_bench", 0, 1733, 0, 0),
        ("large_parcel", -501, 1662, 936, 0),
        ("packing_tape", -15, 1682, 936, 0),
        ("medium_parcel", 492, 1643, 936, 0),
        ("roller_infeed", 0, -608, 0, 1),
        ("medium_parcel", 0, -366, 800, 1),
        ("large_parcel", 0, -878, 800, 1),
        ("pack_out", 0, -1828, 0, 1),
        ("small_parcel", 106, -1611, 800, 1),
        ("operator_pedestal", 793, -1695, 0, 0),
        ("stringer_export_pallet", 3854, -1615, 0, 0),
        ("banded_freight_crate", 3854, -1615, 129, 0),
        ("stocking_trolley", 3891, 1075, 0, 0),
        ("return_crate", 3891, 1075, 288, 0),
        ("two_deck_half_pallet", 3840, 2276, 0, 0),
        ("large_parcel", 3840, 2276, 129, 0),
        ("hand_truck", -3960, -3295, 0, 1),
        ("label_stock_roll", 221, 1780, 936, 0),
        ("packing_dispenser", -345, 1930, 936, 0),
    )


ROOMS = {
    "vacuum_apartment": _apartment(),
    "robot_cafe": _cafe(),
    "hybrid_meeting_room": _meeting(),
    "hotel_robot_lobby": _lobby(),
    "delivery_warehouse": _warehouse(),
}


# Robot, matching charger and the independent objects riding on the robot.
APPROACHES = {
    "vacuum_apartment": (("vacuum_robot", "vacuum_dock", ()),),
    "robot_cafe": (
        (
            "tray_service_robot",
            "service_robot_dock",
            ("cup", "cup_2", "berry_tart", "butter_waffle"),
        ),
    ),
    "hybrid_meeting_room": (("telepresence_robot", "service_robot_dock", ()),),
    "hotel_robot_lobby": (("concierge_robot", "service_robot_dock", ()),),
    "delivery_warehouse": (
        ("parcel_delivery_robot", "service_robot_dock", ("large_parcel", "parcel_robot_lid")),
        ("floor_scrubber_robot", "service_robot_dock_2", ()),
    ),
}
