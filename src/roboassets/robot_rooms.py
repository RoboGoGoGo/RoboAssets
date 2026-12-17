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
            "oak_apartment_floor",
            "panel_door batten_wall curtained_bay acoustic_wall",
            "wainscot_wall french_bay peg_wall",
        ),
        ("loveseat", 160, 1440, 0, 0),
        ("end_table", -890, 1480, 0, 0),
        ("mushroom_lamp", -890, 1480, 582, 0),
        ("floor_reading_lamp", 1200, 1560, 0, 0),
        ("reading_chair", -1230, 320, 0, 1),
        ("coffee_table", 160, 186, 0, 0),
        ("folded_throw", -86, 186, 428, 0),
        ("television_remote", 311, 180, 428, 0),
        ("remote_caddy", 535, 180, 428, 0),
        ("library_bookcase", -2500, -990, 0, 1),
        ("low_credenza", 2430, -930, 0, -1),
        ("paper_lantern", 2430, -465, 526, -1),
        ("entry_console", -990, -1850, 0, 2),
        ("valet_tray", -1160, -1850, 760, 2),
        ("bedside_lamp", -706, -1850, 760, 2),
        ("vacuum_dock", 1640, 2070, 0, 0),
        ("vacuum_robot", 1640, -684, 0, 0),
    )


def _cafe_table(x, y):
    return (
        ("breakfast_table", x, y, 0, 0),
        ("spindle_chair", x, y - 685, 0, 2),
        ("spindle_chair", x, y + 685, 0, 0),
        ("napkin_dispenser", x + 234, y, 737, 1),
        ("espresso_cup", x - 170, y - 185, 737, 0),
        ("espresso_cup", x + 5, y + 206, 737, 2),
    )


def _cafe():
    return (
        *shell(
            "cafe_tile_floor",
            "service_door tile_wall pass_through_bay tile_wall picture_bay",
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
        *_cafe_table(-2080, -1280),
        *_cafe_table(1750, -1280),
        ("service_robot_dock", -85, 2580, 0, 0),
        ("tray_service_robot", -85, -612, 0, 0),
        # Independent payloads placed on the actual mat faces of the serving robot.
        ("cup", -152, -652, 865, 0),
        ("cup", -18, -652, 865, 0),
        ("berry_tart", -85, -652, 592, 0),
        ("butter_waffle", -85, -652, 319, 0),
    )


def _meeting():
    return (
        *shell(
            "office_carpet_floor",
            "office_door notice_wall mullion_bay acoustic_wall",
            "plain_wall picture_bay acoustic_wall",
        ),
        ("conference_table", -330, -80, 0, 0),
        *(
            ("classroom_chair", x, y, 0, turn)
            for x in (-1090, -330, 430)
            for y, turn in ((-884, 2), (724, 0))
        ),
        ("laptop", -952, 115, 767, 2),
        ("laptop", 360, -238, 767, 0),
        ("sticky_notes", -676, -245, 767, 0),
        ("cup", 553, 145, 767, 2),
        ("whiteboard_stand", -2390, -446, 0, 1),
        ("printer_station", 2155, -1620, 0, -1),
        ("low_credenza", -360, 1775, 0, 0),
        ("desk_phone", -885, 1770, 526, 0),
        ("desk_lantern", 201, 1760, 526, 0),
        ("service_robot_dock", 2590, -140, 0, -1),
        ("telepresence_robot", 1360, -140, 0, -1),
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
        ("standing_lectern", -2220, 1100, 0, 0),
        ("club_settee", -3070, -1100, 0, 1),
        ("end_table", -3070, 290, 0, 1),
        ("paper_lantern", -3070, 290, 582, 1),
        ("coffee_table", -1830, -1120, 0, 1),
        ("cabin_spinner", -2455, -2230, 0, 0),
        ("checked_suitcase", -1940, -2230, 0, 0),
        ("backless_settee", 2170, -2020, 0, 2),
        ("overnight_roller", 3290, -1920, 0, -1),
        ("floor_reading_lamp", 3190, 2240, 0, 0),
        ("service_robot_dock", 955, 2470, 0, 0),
        ("concierge_robot", 955, -240, 0, 0),
        ("service_robot_dock", 3530, 932, 0, -1),
        ("floor_scrubber_robot", 2650, 932, 0, -1),
    )


ROOMS = {
    "vacuum_apartment": _apartment(),
    "robot_cafe": _cafe(),
    "hybrid_meeting_room": _meeting(),
    "hotel_robot_lobby": _lobby(),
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
    "hotel_robot_lobby": (
        ("concierge_robot", "service_robot_dock", ()),
        ("floor_scrubber_robot", "service_robot_dock_2", ()),
    ),
}
