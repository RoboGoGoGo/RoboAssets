"""Domestic kitchen layouts in millimetres, with independent counter modules."""

from . import refrigerators
from .robot_rooms import shell
from .robots import RIGS


def _coffee(x, y, turn=0):
    """Reusable worktop and mug with a clear approach along its front normal."""
    axle = next(j for j in RIGS["mobile_panda"].axes if j.name == "left_wheel")
    park = 1230 - 1000 * axle.origin[1]
    for key, dx, dy, z, facing in (
        ("cabinet", 0, 0, 0, 0),
        ("cortado_mug", 160, -205, 900, 2),
        ("espresso_beans", 60, 180, 900, 0),
        ("coffee_grinder", -140, 160, 900, 0),
        ("mobile_panda", 0, -park, 0, 2),
    ):
        for _ in range(turn):
            dx, dy = -dy, dx
        yield key, x + dx, y + dy, z, (turn + facing) % 4


# Hinge sides are local to the cabinet front. Opposing island runs face
# different directions. Pull pairs meet at the centre of the serving area.
_RIGHT_HINGED = {
    "home_kitchen": {"cabinet_3", "cabinet_4", "cabinet_7"},
    "galley_kitchen": {"cabinet_2", "cabinet_3"},
    "corner_kitchen": {"cabinet_3"},
}


def cabinet_options(room, instance):
    hinge = "right" if instance in _RIGHT_HINGED[room] else "left"
    return {"hinge": hinge, "pull_height": 0.694}


def _cold_storage(model, x, y, turn, groceries):
    """Place loose groceries on the actual shelf planes, inside the door racks."""
    yield model, x, y, 0, turn
    unit = refrigerators.build(model)
    shelves = {p.name: 1000 * (p.center[2] + p.half[2]) for p in unit.parts}
    for key, level, dx, dy in groceries:
        for _ in range(turn):
            dx, dy = -dy, dx
        yield key, x + dx, y + dy, shelves[f"shelf_{level}"], turn


# Island with a breakfast bar and a separate dining table.
_ISLAND = (
    *shell(
        "studio_oak_floor",
        "tile_wall tile_wall picture_bay tile_wall tile_wall",
        "plain_wall mullion_bay plain_wall panel_door",
    ),
    *_cold_storage(
        "refrigerator_french_door",
        -2280,
        2155,
        0,
        (
            ("yogurt_four_pack", 0, -220, -85),
            ("tofu_pack", 0, 70, -90),
            ("cheddar_block", 0, 270, -110),
            ("kefir", 1, -250, -100),
            ("heavy_cream", 1, -140, -90),
            ("iced_coffee", 1, 180, -90),
        ),
    ),
    ("cabinet", -1450, 2210, 0, 0),
    ("microwave", -1450, 2200, 900, 0),
    ("dishwasher", -840, 2210, 0, 0),
    ("sink", -200, 2210, 0, 0),
    ("drawers", 440, 2210, 0, 0),
    *_coffee(1110, 2210),
    ("oven", 1720, 2210, 0, 0),
    ("cabinet", 2390, 2210, 0, 0),
    ("pantry_drawers", -3190, 860, 0, 1),
    ("spice_cabinet", 2390, 2330, 900, 0),
    ("dish_soap", -640, 2370, 900, 0),
    ("kitchen_towel", -830, 2060, 900, 0),
    ("herb_pot", 290, 2390, 900, 0),
    ("plate", 440, 2080, 900, 0),
    ("saucepan", 1661, 2067, 900.4, 0),
    ("kitchen_timer", 2380, 2000, 900, 0),
    ("potted_rubber_tree", 3210, -2090, 0, 0),
    ("plate", -235, -1390, 490, 0),
    ("bowl", 5, -1380, 490, 0),
    ("tea_cup", 1100, -1390, 490, 0),
    ("tea_cup", 1240, -1390, 490, 0),
    ("tea_cup", 1380, -1390, 490, 0),
    # Island, with storage facing the cooking aisle and the breakfast seats.
    *(
        (key, x, y, 0, turn)
        for y, turn in ((-690, 2), (-1270, 0))
        for key, x in (("cabinet", -95), ("drawers", 565), ("cabinet", 1225))
    ),
    ("cutting_board", 555, -675, 900, 0),
    ("apple", 60, -735, 900, 0),
    ("lemon", 200, -595, 900, 0),
    ("bowl", 1105, -740, 900, 0),
    ("cup", 1230, -545, 900, 0),
    ("jar", -165, -575, 900, 0),
    ("counter_stool", 195, -2200, 0, 2),
    ("counter_stool", 935, -2200, 0, 2),
    ("dining_table", -2260, -990, 0, 1),
    ("spindle_chair", -3030, -970, 0, 1),
    ("spindle_chair", -1490, -970, 0, -1),
    ("napkin_dispenser", -2250, -375, 766, 0),
    ("plate", -2490, -970, 766, 0),
    ("plate", -2030, -970, 766, 0),
    ("cold_brew_glass", -2480, -735, 766, 0),
    ("espresso_cup", -2040, -1235, 766, 0),
    ("herb_pot", -2240, -1640, 766, 0),
    *(("worktop_spacer_70mm", x, 2210, 0, 0) for x in (-1785, 775, 2055)),
    *(
        ("worktop_spacer_60mm", x, y, 0, turn)
        for x in (235, 895)
        for y, turn in ((-1270, 0), (-690, 2))
    ),
)

# Opposing runs keep the wet station across the aisle from food preparation.
_GALLEY = (
    *shell(
        "cafe_tile_floor",
        "tile_wall picture_bay tile_wall plain_wall tile_wall",
        "plain_wall panel_door plain_wall picture_bay",
    ),
    # Right hinge at the outer end leaves the landing counter to the left.
    *_cold_storage(
        "refrigerator_top_freezer",
        2606,
        2147.5,
        0,
        (
            ("cheddar_block", 1, -110, -85),
            ("yogurt_four_pack", 1, 175, -100),
            ("kefir", 2, -185, -130),
            ("kefir", 2, -85, -130),
            ("heavy_cream", 2, 120, -90),
        ),
    ),
    ("drawers", -1470, 2200, 0, 0),
    ("microwave", -1470, 2200, 900, 0),
    *_coffee(-800, 2200),
    ("cabinet", -130, 2200, 0, 0),
    ("cutting_board", -160, 2230, 900, 0),
    ("lemon", 60, 2070, 900, 0),
    ("oven", 540, 2200, 0, 0),
    ("saucepan", 481, 2057, 900.4, 0),
    ("drawers", 1210, 2200, 0, 0),
    ("plate", 1210, 2100, 900, 0),
    ("cabinet", 1880, 2200, 0, 0),
    ("spice_cabinet", 1880, 2320, 900, 0),
    *(("worktop_spacer_70mm", x, 2200, 0, 0) for x in range(-1135, 2216, 670)),
    ("drawers", -1460, -1790, 0, 2),
    ("bowl", -1460, -1720, 900, 2),
    ("dishwasher", -790, -1790, 0, 2),
    ("dish_soap", -675, -1930, 900, 2),
    ("sink", -150, -1790, 0, 2),
    ("cabinet", 490, -1790, 0, 2),
    ("kitchen_towel", 480, -1720, 900, 2),
    ("drawers", 1160, -1790, 0, 2),
    ("herb_pot", 1180, -1890, 900, 2),
    ("worktop_spacer_70mm", -1125, -1790, 0, 2),
    ("worktop_spacer_70mm", 825, -1790, 0, 2),
    ("prep_station", -2910, -1630, 0, 1),
    ("bread_board", -2790, -1740, 900, 1),
    ("braided_loaf", -2790, -1740, 929, 1),
    ("pantry_drawers", 2850, -1800, 0, 2),
    ("plate", 355, -1700, 490, 2),
    ("plate", 610, -1700, 490, 2),
    ("bowl", 445, -1710, 96, 2),
    ("bowl", 645, -1710, 96, 2),
)

# An L-shaped counter turns the working direction toward the side wall.
_CORNER = (
    *shell(
        "studio_oak_floor",
        "tile_wall tile_wall mullion_bay tile_wall panel_door",
        "picture_bay tile_wall plain_wall flush_door",
    ),
    ("cabinet", -3150, 2190, 0, 0),
    ("herb_pot", -3130, 2310, 900, 0),
    ("drawers", -2480, 2190, 0, 0),
    ("cutting_board", -2480, 2170, 900, 0),
    ("oven", -1810, 2190, 0, 0),
    ("saucepan", -1869, 2047, 900.4, 0),
    ("cabinet", -1140, 2190, 0, 0),
    ("plate", -1170, 2140, 900, 0),
    ("sink", -500, 2190, 0, 0),
    ("dishwasher", 140, 2190, 0, 0),
    ("dish_soap", -10, 2340, 900, 0),
    *(("worktop_spacer_70mm", x, 2190, 0, 0) for x in (-2815, -2145, -1475)),
    ("drawers", -3150, 925, 0, 1),
    ("microwave", -3150, 925, 900, 1),
    *_coffee(-3150, 255, 1),
    ("cabinet", -3150, -415, 0, 1),
    ("bowl", -3130, -415, 900, 0),
    *_cold_storage(
        "refrigerator_panel_ready",
        -3139,
        -1139,
        1,
        (
            ("tofu_pack", 0, 110, -80),
            ("yogurt_four_pack", 0, -155, -105),
            ("iced_coffee", 1, -130, -80),
            ("heavy_cream", 1, 125, -95),
        ),
    ),
    *(("worktop_spacer_70mm", -3150, y, 0, 1) for y in (590, -80, -750)),
    ("pantry_drawers", 1190, 2210, 0, 0),
    ("dining_table", 1390, -1000, 0, 0),
    *(("spindle_chair", x, y, 0, turn) for x in (890, 1890) for y, turn in ((-235, 0), (-1765, 2))),
    ("plate", 890, -800, 766, 0),
    ("plate", 1890, -1200, 766, 2),
    ("jar", 1390, -1000, 766, 0),
    ("apple", 1560, -1000, 766, 0),
    ("potted_rubber_tree", 2840, -2050, 0, 0),
    ("tea_cup", -3040, 90, 490, 1),
    ("tea_cup", -3040, 240, 490, 1),
    ("tea_cup", -3040, 390, 490, 1),
    ("plate", -3050, -545, 490, 1),
    ("bowl", -3050, -295, 490, 1),
)

KITCHENS = {"home_kitchen": _ISLAND, "galley_kitchen": _GALLEY, "corner_kitchen": _CORNER}
