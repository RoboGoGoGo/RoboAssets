"""Domestic kitchen layouts in millimetres, with independent counter modules."""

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


# Island with a breakfast bar and a separate dining table.
_ISLAND = (
    *shell(
        "oak_apartment_floor",
        "tile_wall tile_wall picture_bay tile_wall",
        "plain_wall mullion_bay panel_door",
    ),
    ("refrigerator", -2120, 1830, 0, 0),
    ("cabinet", -1450, 1830, 0, 0),
    ("microwave", -1450, 1820, 900, 0),
    ("dishwasher", -840, 1830, 0, 0),
    ("sink", -200, 1830, 0, 0),
    ("drawers", 440, 1830, 0, 0),
    *_coffee(1110, 1830),
    ("oven", 1720, 1830, 0, 0),
    ("cabinet", 2390, 1830, 0, 0),
    ("pantry_drawers", -2420, 570, 0, 1),
    ("spice_cabinet", 2390, 1950, 900, 0),
    ("dish_soap", -640, 1990, 900, 0),
    ("kitchen_towel", -830, 1680, 900, 0),
    ("herb_pot", 290, 2010, 900, 0),
    ("plate", 440, 1700, 900, 0),
    ("saucepan", 1661, 1687, 900.4, 0),
    ("kitchen_timer", 2380, 1620, 900, 0),
    ("potted_rubber_tree", -2400, -2040, 0, 0),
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
    ("kitchen_stool", 160, -2190, 0, 0),
    ("kitchen_stool", 610, -2190, 0, 0),
    ("dining_table", -1580, -680, 0, 1),
    ("spindle_chair", -2280, -420, 0, -1),
    ("spindle_chair", -880, -420, 0, 1),
    ("napkin_dispenser", -1570, -65, 766, 0),
    ("plate", -1810, -660, 766, 0),
    ("plate", -1350, -660, 766, 0),
    ("cold_brew_glass", -1800, -425, 766, 0),
    ("espresso_cup", -1360, -925, 766, 0),
    ("herb_pot", -1560, -1330, 766, 0),
    *(("worktop_spacer_70mm", x, 1830, 0, 0) for x in (-1785, 775, 2055)),
    *(
        ("worktop_spacer_60mm", x, y, 0, turn)
        for x in (235, 895)
        for y, turn in ((-1270, 0), (-690, 2))
    ),
)

# Opposing runs keep the wet station across the aisle from food preparation.
_GALLEY = (
    *shell(
        "quarry_kitchen_floor",
        "tile_wall picture_bay tile_wall plain_wall",
        "plain_wall panel_door plain_wall",
    ),
    ("refrigerator", -2140, 1510, 0, 0),
    ("drawers", -1470, 1510, 0, 0),
    ("microwave", -1470, 1510, 900, 0),
    *_coffee(-800, 1510),
    ("cabinet", -130, 1510, 0, 0),
    ("cutting_board", -160, 1540, 900, 0),
    ("lemon", 60, 1380, 900, 0),
    ("oven", 540, 1510, 0, 0),
    ("saucepan", 481, 1367, 900.4, 0),
    ("drawers", 1210, 1510, 0, 0),
    ("plate", 1210, 1410, 900, 0),
    ("cabinet", 1880, 1510, 0, 0),
    ("spice_cabinet", 1880, 1630, 900, 0),
    *(("worktop_spacer_70mm", x, 1510, 0, 0) for x in range(-1805, 1546, 670)),
    ("drawers", -1460, -1260, 0, 2),
    ("bowl", -1460, -1190, 900, 2),
    ("dishwasher", -790, -1260, 0, 2),
    ("dish_soap", -675, -1400, 900, 2),
    ("sink", -150, -1260, 0, 2),
    ("cabinet", 490, -1260, 0, 2),
    ("kitchen_towel", 480, -1190, 900, 2),
    ("drawers", 1160, -1260, 0, 2),
    ("herb_pot", 1180, -1360, 900, 2),
    ("worktop_spacer_70mm", -1125, -1260, 0, 2),
    ("worktop_spacer_70mm", 825, -1260, 0, 2),
    ("pantry_drawers", 2420, -1270, 0, 2),
)

# An L-shaped counter turns the working direction toward the side wall.
_CORNER = (
    *shell(
        "oak_apartment_floor",
        "tile_wall tile_wall mullion_bay panel_door",
        "picture_bay tile_wall plain_wall",
    ),
    ("cabinet", -2420, 1830, 0, 0),
    ("herb_pot", -2400, 1950, 900, 0),
    ("drawers", -1750, 1830, 0, 0),
    ("cutting_board", -1750, 1810, 900, 0),
    ("oven", -1080, 1830, 0, 0),
    ("saucepan", -1139, 1687, 900.4, 0),
    ("cabinet", -410, 1830, 0, 0),
    ("plate", -440, 1780, 900, 0),
    ("sink", 230, 1830, 0, 0),
    ("dishwasher", 870, 1830, 0, 0),
    ("dish_soap", 720, 1980, 900, 0),
    *(("worktop_spacer_70mm", x, 1830, 0, 0) for x in (-2085, -1415, -745)),
    ("drawers", -2420, 565, 0, 1),
    ("microwave", -2420, 565, 900, 1),
    *_coffee(-2420, -105, 1),
    ("cabinet", -2420, -775, 0, 1),
    ("bowl", -2400, -775, 900, 0),
    ("refrigerator", -2420, -1445, 0, 1),
    *(("worktop_spacer_70mm", -2420, y, 0, 1) for y in (230, -440, -1110)),
    ("dining_table", 1030, -800, 0, 0),
    *(("spindle_chair", x, y, 0, turn) for x in (530, 1530) for y, turn in ((-100, 0), (-1500, 2))),
    ("plate", 530, -600, 766, 0),
    ("plate", 1530, -1000, 766, 2),
    ("jar", 1030, -800, 766, 0),
    ("apple", 1200, -800, 766, 0),
    ("potted_rubber_tree", 2480, -1850, 0, 0),
)

KITCHENS = {"home_kitchen": _ISLAND, "galley_kitchen": _GALLEY, "corner_kitchen": _CORNER}
