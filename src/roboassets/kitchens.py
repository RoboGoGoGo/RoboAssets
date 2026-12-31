"""Domestic kitchen layouts in millimetres, with independent counter modules."""

from . import refrigerators
from .collection.pans import PANS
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
        support = f"shelf_{level}" if isinstance(level, int) else level
        yield key, x + dx, y + dy, shelves[support], turn


def _cooktop(x, y, front, rear):
    """Centre each vessel on a large ring, with handles pointing across the hob."""
    # Body centre relative to the complete model, including the handle.
    offsets = {
        **{key: pan.offset for key, pan in PANS.items()},
        "pbr_hemlagad_saucepan": 105.75,
        "pbr_enameled_dutch_oven": 0,
    }
    yield "oven", x, y, 0, 0
    yield front, x - 145 + offsets[front], y - 143, 900.4, 0
    yield rear, x + 145 - offsets[rear], y + 143, 900.4, 2


def _spice_shelves(x, y):
    """Store jars below the next rail, preserving travel of the glass front."""
    for shelf, contents in (
        (996, ("salt_jar", "tomato_paste", "spice_jar")),
        (1138.75, ("cinnamon_jar", "tuna_tin", "honey_jar")),
        (1272.5, ("jam_jar", "corn_tin", "soup_tin")),
        (1406.25, ("tea_box", "espresso_cup", "tea_cup")),
    ):
        for dx, key in zip((-115, 0, 115), contents, strict=True):
            yield key, x + dx, y - 24, shelf, 0


def _pantry_top(x, y, turn):
    for key, u, v in (
        ("oats", -129, 94),
        ("cereal", 91, 103),
        ("baking_mix", -132, -85),
        ("rice_box", 26, -84),
        ("crackers", 162, -90),
    ):
        for _ in range(turn):
            u, v = -v, u
        yield key, x + u, y + v, 1443, turn


def _silverware(x, y, turn):
    for key, u in (("dinner_fork", -142), ("butter_spreader", 142)):
        dx, dy = u, 0
        for _ in range(turn):
            dx, dy = -dy, dx
        yield key, x + dx, y + dy, 766, turn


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
            ("apple_juice", "floor_partition", -285, -135),
            ("apple_juice", "floor_partition", -175, -135),
            ("chocolate_milk", "floor_partition", -70, -135),
            ("juice_bottle", "floor_partition", 145, -110),
            ("juice_bottle", "floor_partition", 265, -110),
            ("yogurt_four_pack", 0, -220, -85),
            ("tofu_pack", 0, 70, -90),
            ("cheddar_block", 0, 270, -110),
            ("kefir", 1, -250, -100),
            ("heavy_cream", 1, -140, -90),
            ("iced_coffee", 1, 180, -90),
            ("whole_milk", 1, -15, -95),
            ("orange_juice", 1, 335, -80),
            ("egg_dozen", 2, -175, -120),
            ("jam_jar", 2, 110, -100),
            ("apple", 2, 245, -85),
            ("apple", 2, 345, -120),
            ("juice_bottle", 2, 45, 90),
            ("milk_bottle", 2, 160, 95),
            ("tomato", 0, -45, 85),
            ("tomato", 0, -155, 70),
            ("lemon", 0, -270, 85),
        ),
    ),
    ("cabinet", -1450, 2210, 0, 0),
    ("microwave", -1450, 2200, 900, 0),
    ("dishwasher", -840, 2210, 0, 0),
    ("sink", -200, 2210, 0, 0),
    ("drawers", 440, 2210, 0, 0),
    *_coffee(1110, 2210),
    *_cooktop(1720, 2210, "pbr_frying_pan", "pbr_hemlagad_saucepan"),
    ("cabinet", 2390, 2210, 0, 0),
    ("pantry_drawers", -3190, 860, 0, 1),
    ("spice_cabinet", 2390, 2330, 900, 0),
    ("dish_soap", -640, 2370, 900, 0),
    ("kitchen_towel", -830, 2060, 900, 0),
    ("herb_pot", 290, 2390, 900, 0),
    ("plate", 440, 2080, 900, 0),
    ("olive_oil", 495, 2395, 900, 0),
    ("vinegar", 602, 2405, 900, 0),
    ("salt_jar", 665, 2245, 900, 0),
    ("pbr_balloon_whisk", 2130, 2110, 900, 0),
    ("kitchen_timer", 2380, 2000, 900, 0),
    ("potted_rubber_tree", 3210, -2090, 0, 0),
    ("plate", -235, -1390, 490, 0),
    ("bowl", 5, -1380, 490, 0),
    ("tea_cup", 1100, -1390, 490, 0),
    ("tea_cup", 1240, -1390, 490, 0),
    ("tea_cup", 1380, -1390, 490, 0),
    # Heavy cookware on the lower decks, with room to grasp each handle.
    ("pbr_cast_iron_skillet", -85, -1295, 96, 0),
    ("pbr_enameled_dutch_oven", 1225, -1300, 96, 0),
    ("cereal", -1590, 2110, 490, 0),
    ("tea_box", -1360, 2125, 490, 0),
    ("nut_butter", -1240, 2110, 490, 0),
    ("pasta_box", -1605, 2080, 96, 0),
    ("pasta_sauce", -1460, 2090, 96, 0),
    ("soup_tin", -1350, 2090, 96, 0),
    # A 580 mm wok clears the side panels diagonally, with the grip at the back.
    ("pbr_steel_wok", 2427, 2253, 96, 0.5),
    ("soup_bowl", 2260, 2145, 490, 0),
    ("soup_bowl", 2505, 2145, 490, 0),
    ("plate", -145, -660, 490, 2),
    ("bowl", 1170, -625, 490, 2),
    ("tea_tin", 940, 2110, 490, 0),
    ("sugar_jar", 1100, 2100, 490, 0),
    ("honey_jar", 1250, 2110, 490, 0),
    ("pbr_moka_pot", -180, -1375, 900, 0),
    ("sugar_jar", -200, -1185, 900, 0),
    ("espresso_cup", 130, -1375, 900, 0),
    ("espresso_cup", 950, -1380, 900, 0),
    ("tea_cloth", 1350, -1310, 900, 0),
    ("tomato", 875, -755, 900, 0),
    ("tomato", 902, -630, 900, 0),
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
    *_spice_shelves(2390, 2330),
    *_pantry_top(-3190, 860, 1),
    *_silverware(-2490, -970, 1),
    *_silverware(-2030, -970, 3),
    ("maple_syrup", -2260, -785, 766, 0),
    ("pbr_croissant", -2250, -1260, 766, 0),
    ("slot_toaster", 548, -1260, 900, 0),
    ("toast_tongs", 540, -1460, 900, 1),
    ("kitchen_sieve", 1255, -588, 96, 2),
    ("rice_bowl", -80, -666, 96, 2),
    ("lemon_zester", 1390, -620, 900, 2),
    ("garlic", 312, -795, 900, 0),
    ("red_onion", 407, -866, 900, 0),
    ("sponge", -818, 2360, 900, 0),
    ("dishcloth", -1025, 2340, 900, 0),
    ("coffee_tin", 1090, 2320, 490, 0),
    ("biscuits", 1260, 2325, 490, 0),
    ("tuna_tin", -1450, 2330, 96, 0),
    ("beans_tin", -1610, 2330, 96, 0),
    ("corn_tin", -1300, 2330, 96, 0),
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
            ("juice_bottle", "base", -200, -135),
            ("juice_bottle", "base", -85, -120),
            ("apple_juice", "base", 50, -135),
            ("chocolate_milk", "base", 155, -100),
            ("cheddar_block", 1, -110, -85),
            ("yogurt_four_pack", 1, 175, -100),
            ("kefir", 2, -185, -130),
            ("kefir", 2, -85, -130),
            ("heavy_cream", 2, 120, -90),
            ("whole_milk", 2, 5, -110),
            ("orange_juice", 2, 240, -100),
            ("egg_dozen", 3, -125, -95),
            ("jam_jar", 3, 115, -120),
            ("iced_coffee", 3, 226, 80),
            ("tofu_pack", 0, -175, -110),
            ("apple", 0, -5, -85),
            ("apple", 0, 102, -105),
            ("lemon", 0, 220, -90),
            ("tomato", 1, -155, 100),
            ("tomato", 1, -50, 90),
        ),
    ),
    ("drawers", -1470, 2200, 0, 0),
    ("microwave", -1470, 2200, 900, 0),
    *_coffee(-800, 2200),
    ("cabinet", -130, 2200, 0, 0),
    ("cutting_board", -160, 2230, 900, 0),
    ("lemon", 60, 2070, 900, 0),
    *_cooktop(540, 2200, "pbr_cast_iron_skillet", "pbr_enameled_dutch_oven"),
    ("olive_oil", 1030, 2380, 900, 0),
    ("salt_jar", 1140, 2355, 900, 0),
    ("vinegar", 1235, 2375, 900, 0),
    ("pbr_swivel_peeler", 970, 2110, 900, 0),
    ("tomato", -235, 2050, 900, 0),
    ("tomato", -135, 2050, 900, 0),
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
    ("pbr_frying_pan", -130, 2175, 96, 0),
    ("pbr_hemlagad_saucepan", -130, 2100, 490, 2),
    ("pbr_steel_wok", 1843, 2169, 96, 2.5),
    ("tea_tin", 1750, 2110, 490, 0),
    ("sugar_jar", 1910, 2110, 490, 0),
    ("tea_cup", -905, 2090, 490, 0),
    ("tea_cup", -735, 2090, 490, 0),
    ("pbr_moka_pot", 1340, -1860, 900, 2),
    ("espresso_cup", 1335, -1645, 900, 2),
    ("honey_jar", 955, -1865, 900, 2),
    ("apple", -1270, -1790, 900, 2),
    ("apple", -1325, -1910, 900, 2),
    *_spice_shelves(1880, 2320),
    *_pantry_top(2850, -1800, 2),
    ("electric_kettle", 475, -1915, 900, 2),
    ("tea_sachet", 687, -1840, 900, 2),
    ("juice_cup", 285, -1920, 900, 2),
    ("coffee_tin", -995, 2320, 490, 0),
    ("tea_box", -796, 2320, 490, 0),
    ("biscuits", -616, 2320, 490, 0),
    ("pasta_box", -928, 2120, 96, 0),
    ("pasta_sauce", -782, 2120, 96, 0),
    ("soup_tin", -636, 2120, 96, 0),
    ("flour_jar", 2070, 2110, 490, 0),
    ("sponge", -835, -1950, 900, 2),
    ("dishcloth", -970, -1745, 900, 2),
    ("pbr_kitchen_shears", 1460, 2170, 900, 0),
    ("slotted_spatula", 1740, 2020, 900, 1),
    ("garlic", 95, 2390, 900, 0),
    ("butter_spreader", -2730, -1420, 900, 1),
    ("nut_butter", -2840, -1310, 900, 1),
    ("maple_syrup", -3020, -1300, 900, 1),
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
    *_cooktop(-1810, 2190, "pbr_hemlagad_saucepan", "pbr_frying_pan"),
    ("olive_oil", -1340, 2380, 900, 0),
    ("salt_jar", -1230, 2370, 900, 0),
    ("pbr_garlic_press", -2245, 2160, 900, 0),
    ("tomato", -2650, 2365, 900, 0),
    ("tomato", -2545, 2365, 900, 0),
    ("lemon", -2385, 2375, 900, 0),
    ("kitchen_towel", 210, 2070, 900, 0),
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
            ("juice_bottle", "floor_partition", -205, -95),
            ("apple_juice", "floor_partition", -85, -95),
            ("tomato", "floor_partition", 65, -75),
            ("tomato", "floor_partition", 180, -105),
            ("tofu_pack", 0, 110, -80),
            ("yogurt_four_pack", 0, -155, -105),
            ("iced_coffee", 1, -130, -80),
            ("heavy_cream", 1, 125, -95),
            ("whole_milk", 1, 5, -95),
            ("kefir", 1, 240, -90),
            ("milk_bottle", 1, 140, 90),
            ("egg_dozen", 2, -110, -90),
            ("orange_juice", 2, 235, -80),
            ("jam_jar", 2, 105, -110),
            ("apple", 0, -165, 95),
            ("apple", 0, -45, 95),
            ("cheddar_block", 0, 130, 95),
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
    ("pbr_cast_iron_skillet", -3130, -415, 96, 1),
    ("pbr_enameled_dutch_oven", -1140, 2150, 96, 0),
    ("pbr_steel_wok", -3113, 2233, 96, 0.5),
    ("soup_bowl", -1270, 2100, 490, 0),
    ("soup_bowl", -1020, 2100, 490, 0),
    ("tea_tin", -3265, -540, 900, 1),
    ("sugar_jar", -3275, -280, 900, 1),
    ("honey_jar", -3255, -120, 900, 1),
    ("pbr_moka_pot", -3140, 2040, 900, 0),
    ("espresso_cup", -2930, 2045, 900, 0),
    ("plate", 890, -1200, 766, 2),
    ("plate", 1890, -800, 766, 0),
    ("juice_cup", 685, -800, 766, 0),
    ("juice_cup", 1095, -1200, 766, 2),
    ("juice_cup", 1690, -800, 766, 0),
    ("juice_cup", 2100, -1200, 766, 2),
    *_pantry_top(1190, 2210, 0),
    *(
        _item
        for x in (890, 1890)
        for y, turn in ((-800, 2), (-1200, 0))
        for _item in _silverware(x, y, turn)
    ),
    ("pbr_bagel", 1250, -820, 766, 0),
    ("jam_jar", 1240, -1180, 766, 0),
    ("nut_butter", 1500, -1180, 766, 0),
    ("maple_syrup", 1510, -820, 766, 0),
    ("electric_kettle", -1025, 2350, 900, 0),
    ("sponge", 137, 2350, 900, 0),
    ("dishcloth", 325, 2340, 900, 0),
    ("garlic", -2270, 2360, 900, 0),
    ("coffee_tin", -3270, 125, 490, 1),
    ("tea_box", -3280, 313, 490, 1),
    ("rice_jar", -3090, 391, 96, 1),
    ("flour_jar", -3090, 183, 96, 1),
    ("baking_mix", -3270, 181, 96, 1),
    ("pasta_box", -3280, 364, 96, 1),
    ("pasta_sauce", -3270, 58, 96, 1),
    ("soup_tin", -3280, 2240, 490, 0),
    ("corn_tin", -3140, 2240, 490, 0),
    ("beans_tin", -3010, 2240, 490, 0),
    ("kitchen_timer", -2960, -562, 900, 1),
    ("pbr_measuring_spoons", -2960, -255, 900, 1),
)

KITCHENS = {"home_kitchen": _ISLAND, "galley_kitchen": _GALLEY, "corner_kitchen": _CORNER}
