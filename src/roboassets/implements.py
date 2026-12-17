"""Individual models specified in millimetres. See construction for part conventions."""

from .construction import Block as B
from .construction import (
    blue,
    brass,
    fabric,
    feet,
    glass,
    green,
    iron,
    leather,
    linen,
    mint,
    orange,
    porcelain,
    purple,
    red,
    register,
    rim,
    rod,
    row,
    rubber,
    steel,
    teal,
    white,
    wood,
    yellow,
)

DESIGNS = {}

add = register(DESIGNS, "kitchen", "cutlery")
add(
    "dinner_fork",
    58,
    "lift",
    B(steel, 17, 124, 5, 0, -26, 0),
    B(steel, 10, 63, 4, 0, 43, 0),
    B(steel, 26, 13, 4, 0, 73, 0),
    *row(4, 7, B(steel, 4, 38, 4, 0, 98)),
    B(iron, 10, 107, 2, 0, -27, 5),
)
add(
    "slotted_spatula",
    124,
    "turn lift",
    B(rubber, 28, 132, 18, 0, -84),
    B(steel, 18, 99, 5, 0, 23, 5),
    B(steel, 82, 17, 4, 0, 75, 5),
    *row(6, 14, B(steel, 12, 91, 4, 0, 127, 5)),
    B(steel, 82, 10, 4, 0, 175, 5),
    B(orange, 30, 12, 19, 0, -23),
)
add(
    "pasta_server",
    98,
    "scoop drain",
    B(red, 25, 164, 16, 0, -57),
    B(steel, 16, 81, 4, 0, 63, 6),
    B(steel, 56, 76, 6, 0, 130, 6),
    *row(2, 50, B(steel, 6, 66, 13, 0, 133, 12)),
    *row(5, 12, B(steel, 6, 6, 22, 0, 165, 12)),
)
add(
    "toast_tongs",
    67,
    "grasp",
    B(wood, 55, 19, 14, 0, -94),
    *row(2, 42, B(wood, 13, 200, 14)),
    *row(2, 34, B(rubber, 9, 46, 12, 0, 77, 1)),
)
add(
    "cheese_plane",
    116,
    "slide",
    B(wood, 27, 123, 23, 0, -57),
    B(steel, 18, 68, 5, 0, 33, 9),
    B(steel, 76, 16, 4, 0, 70, 9),
    *row(2, 68, B(steel, 8, 24, 4, 0, 89, 9)),
    B(steel, 76, 49, 4, 0, 124, 9),
    B(steel, 61, 6, 4, 0, 104, 13),
)
add(
    "pie_server",
    83,
    "lift",
    B(steel, 22, 143, 9, 0, -46),
    B(leather, 24, 105, 11, 0, -66),
    B(steel, 66, 39, 3, 0, 44, 3),
    B(steel, 49, 36, 3, 0, 81, 3),
    B(steel, 28, 34, 3, 0, 116, 3),
    B(steel, 12, 17, 3, 0, 141, 3),
)
add(
    "butter_spreader",
    63,
    "slide",
    B(steel, 24, 106, 4, 0, 47, 4),
    B(wood, 20, 102, 12, 0, -51),
    *row(2, 61, B(brass, 6, 6, 2, 0, -51, 12), "y"),
)
add(
    "salad_paddle",
    94,
    "scoop",
    B(wood, 25, 191, 14, 0, -63),
    B(wood, 74, 94, 9, 0, 76, 3),
    *row(2, 65, B(wood, 9, 75, 8, 0, 82, 12)),
    B(wood, 56, 9, 8, 0, 115, 12),
)

add = register(DESIGNS, "kitchen", "food_prep")
add(
    "box_grater",
    302,
    "grasp",
    *rim(steel, 104, 76, 175, 5),
    *rim(rubber, 112, 84, 9, 8),
    *row(2, 94, B(steel, 12, 23, 26, 0, 0, 175)),
    B(rubber, 106, 24, 17, 0, 0, 201),
    *row(9, 16, B(iron, 76, 3, 5, 0, -39, 86), "z"),
)
add(
    "rolling_pin",
    563,
    "push",
    rod(wood, "x", 254, 54),
    *row(2, 331, rod(wood, "x", 82, 29, 0, 0, 12.5)),
    *row(2, 258, rod(steel, "x", 11, 38, 0, 0, 8)),
)
add(
    "kitchen_sieve",
    194,
    "strain",
    *rim(steel, 152, 141, 29, 6),
    *row(13, 11, B(steel, 2, 134, 2, 0, 0, 2)),
    *row(12, 10, B(steel, 146, 2, 2, 0, 0, 4), "y"),
    B(iron, 25, 142, 15, 0, -139, 7),
)
add(
    "garlic_masher",
    178,
    "press",
    *row(7, 12, B(steel, 6, 69, 6)),
    *row(2, 64, B(steel, 81, 6, 6), "y"),
    *row(2, 74, B(steel, 7, 10, 67)),
    B(steel, 80, 11, 8, 0, 0, 64),
    B(rubber, 26, 24, 105, 0, 0, 70),
)
add(
    "lemon_zester",
    78,
    "slide",
    *row(5, 7, B(steel, 4, 26, 6, 0, 98)),
    B(steel, 32, 43, 5, 0, 66),
    B(red, 22, 130, 16, 0, -18),
)
add(
    "pizza_peel",
    649,
    "transfer",
    B(wood, 288, 286, 10),
    B(wood, 103, 46, 11, 0, -162),
    B(wood, 38, 278, 25, 0, -318),
    *row(2, 26, B(brass, 6, 6, 2, 0, -159, 11), "y"),
)
add(
    "pastry_blender",
    224,
    "press",
    *row(5, 11, B(steel, 91, 3, 8)),
    *row(2, 88, B(steel, 5, 51, 94)),
    B(wood, 112, 28, 26, 0, 0, 84),
)
add(
    "herb_stripper",
    55,
    "strip",
    B(steel, 134, 17, 4),
    *row(6, 23, B(steel, 9, 26, 4, 0, 19)),
    B(steel, 134, 9, 4, 0, 34),
    B(green, 52, 56, 10, -86, 11),
)

add = register(DESIGNS, "kitchen", "serving")
add(
    "gravy_boat",
    410,
    "tilt",
    *rim(porcelain, 133, 81, 61, 6),
    B(porcelain, 133, 81, 6),
    *row(2, 37, B(porcelain, 42, 11, 10, 84, 0, 51), "y"),
    B(porcelain, 36, 43, 5, 84, 0, 51),
    *row(2, 41, B(porcelain, 35, 13, 9, -82, 0, 29), "z"),
    B(porcelain, 9, 12, 50, -96, 0, 9),
)
add(
    "tea_strainer",
    61,
    "carry",
    *rim(steel, 74, 74, 32, 4),
    *row(9, 8, B(steel, 3, 70, 3)),
    *row(2, 117, B(steel, 46, 12, 5, 0, 0, 26)),
)
add(
    "saucepan",
    832,
    "carry fill",
    *rim(steel, 178, 164, 94, 6),
    B(steel, 178, 164, 8),
    B(steel, 66, 25, 14, 117, 0, 62),
    B(rubber, 114, 32, 24, 204, 0, 57),
)
add(
    "casserole",
    1240,
    "carry fill",
    *rim(red, 244, 170, 77, 9),
    B(porcelain, 244, 170, 10),
    *row(2, 270, B(red, 33, 68, 12, 0, 0, 65)),
)
add(
    "serving_cloche",
    496,
    "cover",
    B(steel, 236, 180, 7, 0, 0, 92),
    *rim(steel, 236, 180, 92, 4),
    B(brass, 28, 25, 22, 0, 0, 99),
    B(wood, 65, 29, 14, 0, 0, 121),
)
add(
    "condiment_caddy",
    342,
    "carry sort",
    B(wood, 190, 103, 9),
    *rim(wood, 190, 103, 44, 7, z=9),
    B(wood, 6, 91, 54, 0, 0, 9),
    *row(2, 181, B(wood, 9, 23, 98, 0, 0, 53)),
    B(wood, 190, 24, 18, 0, 0, 151),
)
add(
    "toast_rack",
    204,
    "sort",
    *row(2, 82, B(steel, 182, 9, 9), "y"),
    *row(7, 29, B(steel, 5, 91, 52, 0, 0, 9)),
    *row(2, 179, B(brass, 7, 92, 9)),
)
add("sushi_mold", 217, "mold", *rim(wood, 173, 66, 48, 8), *row(3, 39, B(wood, 4, 52, 48)))
add(
    "ice_cube_tray",
    178,
    "fill sort",
    B(mint, 244, 107, 5),
    *rim(mint, 244, 107, 32, 4, z=5),
    *row(5, 39, B(mint, 4, 99, 32, 0, 0, 5)),
    B(mint, 236, 4, 32, 0, 0, 5),
)

add = register(DESIGNS, "bathroom", "grooming")
add(
    "toothbrush",
    27,
    "sweep",
    B(white, 15, 145, 12, 0, -10),
    B(blue, 17, 86, 6, 0, -26, 12),
    B(white, 11, 40, 8, 0, 78, 2),
    *row(8, 4, B(mint, 10, 3, 11, 0, 81, 10), "y"),
)
add(
    "wide_tooth_comb",
    32,
    "sweep",
    B(purple, 148, 13, 6),
    *row(14, 10, B(purple, 5, 41, 5, 0, -27)),
    *row(2, 141, B(purple, 7, 48, 6, 0, -24)),
)
add(
    "hairbrush",
    114,
    "sweep",
    B(wood, 34, 119, 21, 0, -71),
    B(wood, 72, 112, 19, 0, 42),
    B(rubber, 62, 104, 11, 0, 42, 19),
    *row(7, 8, B(iron, 3, 91, 18, 0, 42, 30)),
)
add(
    "safety_razor",
    63,
    "slide",
    B(steel, 14, 106, 14),
    B(rubber, 18, 71, 17, 0, -13),
    B(steel, 49, 18, 13, 0, 57),
    B(white, 45, 4, 3, 0, 60, 13),
)
add("nail_file", 19, "file", B(iron, 17, 133, 4), B(purple, 21, 52, 8, 0, -81))
add(
    "hand_mirror",
    231,
    "grasp",
    *rim(white, 101, 132, 10, 7, y=29),
    B(glass, 88, 119, 7, 0, 29),
    B(white, 23, 97, 12, 0, -85),
)
add(
    "soap_dish",
    172,
    "carry",
    B(porcelain, 111, 83, 9),
    *rim(porcelain, 111, 83, 19, 7, z=9),
    *row(5, 16, B(porcelain, 6, 67, 6, 0, 0, 9)),
)
add(
    "toothbrush_holder",
    252,
    "sort",
    *rim(porcelain, 81, 69, 88, 7),
    B(porcelain, 81, 69, 9),
    B(porcelain, 7, 56, 86),
    B(porcelain, 68, 7, 86),
)

add = register(DESIGNS, "laundry", "garment_care")
add(
    "clothes_hanger",
    107,
    "hang",
    B(wood, 392, 18, 19),
    B(wood, 143, 18, 16, 0, 0, 19),
    B(steel, 8, 10, 62, 0, 0, 35),
    B(steel, 48, 10, 8, 20, 0, 97),
    B(steel, 8, 10, 26, 40, 0, 71),
)
add(
    "lint_brush",
    108,
    "sweep",
    B(red, 74, 145, 23, 0, 40),
    B(fabric, 64, 132, 8, 0, 40, 23),
    B(white, 29, 124, 21, 0, -89),
)
add(
    "clothes_iron",
    1057,
    "press",
    B(steel, 118, 217, 12),
    B(white, 108, 178, 64, 0, -17, 12),
    *row(2, 128, B(teal, 36, 28, 45, 0, -17, 76), "y"),
    B(teal, 36, 153, 23, 0, -17, 121),
)
add(
    "sweater_folding_board",
    504,
    "align",
    B(blue, 243, 348, 7),
    *row(2, 82, B(blue, 161, 8, 7, 0, 177), "x"),
)
add(
    "laundry_scoop",
    139,
    "scoop",
    B(mint, 101, 118, 5),
    *rim(mint, 101, 118, 71, 4, z=5),
    B(mint, 28, 105, 11, 0, -110, 61),
)
add(
    "shoe_last",
    297,
    "support",
    B(wood, 83, 241, 42),
    B(wood, 76, 140, 38, 0, -46),
    B(wood, 72, 111, 31, 0, -63, 42),
    B(brass, 37, 24, 31, 0, -87, 73),
)
add(
    "clothes_peg",
    14,
    "grasp",
    *row(2, 16, B(wood, 13, 77, 9)),
    B(steel, 30, 17, 5, 0, -8, 9),
    B(wood, 10, 14, 8, 0, -7),
)


add = register(DESIGNS, "workshop", "hand_tools")
add("allen_key", 38, "insert turn", B(steel, 8, 112, 8), B(steel, 40, 8, 8, 24, -52))
add(
    "open_end_wrench",
    162,
    "turn",
    B(steel, 22, 146, 9),
    B(steel, 47, 21, 12, 0, 76),
    *row(2, 34, B(steel, 13, 26, 12, 0, 99)),
    B(steel, 37, 16, 10, 0, -76),
    *row(2, 26, B(steel, 10, 21, 10, 0, -94)),
)
add(
    "socket_driver",
    207,
    "turn",
    B(iron, 34, 95, 30, 0, -68),
    B(steel, 12, 98, 12, 0, 22, 9),
    B(steel, 28, 34, 24, 0, 81, 3),
    *row(2, 22, B(steel, 6, 21, 24, 0, 108, 3)),
    *row(2, 18, B(steel, 17, 21, 6, 0, 108, 12), "z"),
)
add(
    "cross_driver",
    96,
    "insert turn",
    B(rubber, 32, 101, 29, 0, -78),
    *row(4, 18, B(red, 34, 6, 31, 0, -79), "y"),
    B(steel, 7, 117, 7, 0, 30, 11),
    B(steel, 10, 12, 3, 0, 93, 13),
    B(steel, 3, 12, 10, 0, 93, 10),
)
add(
    "cat_paw_bar",
    410,
    "pry",
    B(iron, 21, 287, 15),
    B(red, 28, 82, 21, 0, -99),
    *row(2, 18, B(iron, 13, 47, 9, 0, 163)),
    B(iron, 36, 17, 34, 0, -150),
    B(iron, 36, 34, 8, 0, -175, 26),
)
add(
    "claw_hammer",
    633,
    "strike pry",
    B(wood, 34, 284, 28),
    B(steel, 38, 92, 38, 0, 136),
    B(steel, 122, 34, 37, 0, 141),
    *row(2, 23, B(steel, 43, 14, 19, 77, 141, 9), "y"),
    rod(iron, "x", 21, 42, -68, 141),
    rod(steel, "x", 5, 44, -81, 141),
    rod(brass, "z", 4, 15, 0, 141, 38),
)
add(
    "t_bar_handle",
    163,
    "turn",
    B(rubber, 154, 25, 27),
    B(steel, 12, 133, 12, 0, 73, 7),
    B(steel, 7, 22, 7, 0, 149, 10),
    *row(2, 121, B(orange, 12, 27, 29)),
)
add(
    "hex_bit_holder",
    116,
    "sort",
    B(iron, 141, 33, 10),
    *row(9, 15, B(steel, 11, 12, 19, 0, 0, 10)),
    *row(9, 15, B(brass, 5, 6, 12, 0, 0, 29)),
)
add(
    "coping_saw",
    312,
    "grip",
    B(steel, 16, 168, 14, -98),
    B(steel, 208, 13, 14, 0, 84),
    B(steel, 16, 168, 14, 98),
    B(steel, 203, 4, 3, 0, -82, 5),
    B(wood, 112, 29, 23, -154, -82),
)

add = register(DESIGNS, "workshop", "layout_tools")
add(
    "try_square",
    186,
    "align",
    B(wood, 41, 216, 21),
    B(steel, 245, 28, 6, 141, 91, 8),
    *row(14, 14, B(iron, 1, 11, 1, 152, 97, 14)),
    *row(3, 47, B(brass, 9, 9, 2, 0, 0, 21), "y"),
)
add(
    "carpenter_square",
    243,
    "align",
    B(steel, 310, 31, 5),
    B(steel, 36, 193, 5, -137, -112),
    *row(17, 16, B(iron, 2, 11, 1, 5, 10, 5)),
    *row(9, 19, B(iron, 12, 2, 1, -127, -109, 5), "y"),
)
add(
    "marking_gauge",
    223,
    "align",
    B(wood, 20, 221, 21),
    B(wood, 126, 37, 51, 0, 19),
    B(brass, 23, 28, 13, 0, 19, 51),
    B(steel, 7, 13, 28, 0, 101),
)
add(
    "caliper",
    161,
    "align",
    B(steel, 221, 19, 6),
    B(iron, 16, 97, 9, -99, -23),
    B(steel, 39, 32, 13, -19),
    B(steel, 16, 87, 9, -30, -27),
    B(glass, 27, 22, 4, -19, 0, 13),
    *row(13, 9, B(iron, 1, 7, 1, 48, 2, 6)),
)
add(
    "depth_gauge",
    127,
    "align",
    B(steel, 114, 22, 11),
    B(steel, 12, 197, 7, 0, 15, 11),
    B(brass, 25, 27, 13, 0, 0, 18),
    *row(8, 11, B(iron, 6, 1, 1, 1, 65, 18), "y"),
)
add(
    "tape_measure",
    212,
    "hook",
    B(yellow, 73, 64, 31),
    B(rubber, 77, 17, 34, 0, -28),
    B(steel, 21, 102, 2, 0, -84, 4),
    B(steel, 26, 5, 16, 0, -135, 1),
    B(iron, 28, 23, 7, 0, 4, 31),
)
add(
    "mitre_box",
    776,
    "guide",
    B(wood, 312, 112, 20),
    *row(2, 93, B(wood, 92, 19, 73, -110, 0, 20), "y"),
    *row(2, 93, B(wood, 92, 19, 73, 110, 0, 20), "y"),
    *row(2, 93, B(wood, 112, 19, 73, 0, 0, 20), "y"),
)
add(
    "spirit_square",
    278,
    "align",
    B(yellow, 162, 37, 20),
    B(yellow, 37, 138, 20, -62, -84),
    *row(2, 82, B(iron, 53, 22, 4, 0, 0, 20)),
    *row(2, 82, B(green, 44, 13, 5, 0, 0, 24)),
)

add = register(DESIGNS, "garden", "groundskeeping")
add(
    "garden_rake",
    553,
    "drag",
    B(wood, 29, 790, 29),
    B(steel, 261, 27, 19, 0, 394),
    *row(10, 27, B(steel, 9, 14, 54, 0, 394, 19)),
)
add(
    "hand_cultivator",
    224,
    "drag",
    B(wood, 32, 147, 31, 0, -77),
    B(iron, 13, 135, 12, 0, 57, 9),
    B(iron, 98, 14, 12, 0, 121, 9),
    *row(3, 42, B(iron, 12, 61, 13, 0, 154, 9)),
    *row(3, 42, B(iron, 12, 12, 48, 0, 179, 9)),
)
add(
    "garden_fork",
    1011,
    "lift",
    B(wood, 31, 622, 31),
    B(steel, 194, 26, 19, 0, 315),
    *row(4, 56, B(steel, 17, 231, 19, 0, 438)),
    *row(2, 115, B(iron, 15, 99, 18, 0, -349)),
    B(iron, 127, 18, 18, 0, -309),
    B(rubber, 137, 27, 24, 0, -399),
)
add(
    "transplant_spade",
    343,
    "scoop",
    B(green, 37, 149, 32, 0, -108),
    B(steel, 24, 87, 12, 0, -8, 7),
    B(steel, 103, 113, 8, 0, 85),
    *row(2, 96, B(steel, 7, 112, 22, 0, 85, 7)),
    B(steel, 71, 35, 7, 0, 158),
    B(steel, 31, 23, 7, 0, 187),
)
add(
    "pruning_saw",
    301,
    "grip",
    B(iron, 49, 244, 6, 0, 89),
    B(wood, 41, 148, 26, 0, -104),
    *row(17, 13, B(iron, 11, 7, 6, 29, 94), "y"),
)
add(
    "hoe",
    930,
    "drag",
    rod(wood, "y", 849, 33),
    B(iron, 152, 19, 96, 0, 423),
    B(iron, 173, 19, 19, 0, 423, 95),
)
add(
    "seed_dibber",
    227,
    "insert",
    B(wood, 42, 149, 42),
    B(wood, 32, 51, 32, 0, 99, 5),
    B(wood, 19, 33, 19, 0, 141, 11),
    B(rubber, 122, 36, 44, 0, -77),
    *row(5, 20, B(iron, 44, 3, 46, 0, 16), "y"),
)

add = register(DESIGNS, "janitorial", "cleaning")
add(
    "hand_broom",
    186,
    "sweep",
    B(wood, 32, 188, 26, 0, -101),
    B(wood, 104, 108, 23, 0, 43),
    *row(11, 9, B(iron, 7, 76, 29, 0, 129)),
)
add(
    "dustpan",
    252,
    "scoop",
    B(blue, 263, 205, 6),
    *row(2, 254, B(blue, 9, 177, 46, 0, -14, 6)),
    B(blue, 254, 10, 51, 0, -97, 6),
    B(iron, 39, 144, 25, 0, -169, 23),
    B(rubber, 41, 66, 27, 0, -212, 22),
)
add(
    "floor_mop",
    871,
    "wipe",
    rod(steel, "y", 1014, 27),
    B(teal, 303, 93, 23, 0, 520),
    *row(22, 13, B(linen, 12, 146, 25, 0, 625)),
)
add(
    "scrub_brush",
    148,
    "sweep",
    *row(9, 13, B(white, 11, 52, 24)),
    B(wood, 134, 64, 17, 0, 0, 24),
    *row(2, 88, B(wood, 14, 22, 35, 0, 0, 41)),
    B(rubber, 111, 26, 24, 0, 0, 76),
)
add(
    "toilet_brush",
    182,
    "grip",
    rod(white, "y", 274, 27),
    *row(6, 13, B(mint, 69, 10, 54, 0, 133), "y"),
    B(white, 17, 69, 24, 0, 158),
)
add(
    "window_washer",
    336,
    "wipe",
    B(rubber, 31, 168, 29),
    B(steel, 191, 26, 24, 0, 87),
    *row(2, 107, B(steel, 15, 34, 24, 0, 112)),
    B(fabric, 237, 46, 41, 0, 145),
)
add(
    "carpet_beater",
    341,
    "strike",
    B(wood, 24, 302, 21),
    *rim(wood, 156, 188, 18, 17, y=239),
    B(wood, 18, 167, 18, 0, 239),
    B(wood, 138, 15, 18, 0, 239),
)
add(
    "dust_mitt",
    96,
    "wipe",
    B(fabric, 124, 171, 26),
    B(mint, 65, 47, 22, 78, 22),
    B(linen, 123, 38, 27, 0, -102),
)

add = register(DESIGNS, "office", "desk_supplies")
add(
    "clipboard",
    273,
    "carry",
    B(wood, 230, 313, 6),
    B(steel, 114, 31, 11, 0, 131, 6),
    B(iron, 98, 26, 8, 0, 126, 17),
    *row(2, 81, B(brass, 8, 8, 2, 0, 132, 25)),
)
add(
    "binder_clip",
    29,
    "grip",
    B(iron, 51, 26, 24),
    *rim(steel, 35, 47, 4, 4, y=32, z=20),
    *rim(steel, 35, 47, 4, 4, y=-32),
)
add(
    "letter_opener",
    78,
    "insert",
    B(brass, 17, 116, 5, 0, 48),
    B(brass, 11, 25, 4, 0, 118),
    B(brass, 45, 12, 10, 0, -14),
    B(wood, 22, 76, 13, 0, -55),
)
add(
    "tape_dispenser",
    398,
    "carry",
    B(iron, 68, 145, 21),
    *row(2, 56, B(blue, 11, 71, 57, 0, 29, 21)),
    B(white, 44, 68, 62, 0, 29, 21),
    B(blue, 66, 19, 52, 0, -62, 21),
    B(steel, 53, 7, 9, 0, -66, 73),
)
add(
    "index_card_box",
    283,
    "sort",
    B(wood, 136, 89, 8),
    *rim(wood, 136, 89, 64, 6, z=8),
    *row(5, 15, B(white, 120, 3, 81, 0, 0, 8), "y"),
    *row(5, 15, B(blue, 27, 4, 11, 39, 0, 89), "y"),
)
add(
    "staple_remover",
    41,
    "pry",
    *row(2, 23, B(iron, 9, 63, 15)),
    B(steel, 33, 18, 12, 0, -24, 6),
    *row(2, 23, B(steel, 8, 11, 22, 0, 29, 9)),
)
add(
    "pencil_tray",
    159,
    "sort",
    *rim(wood, 243, 113, 28, 6),
    B(wood, 243, 113, 5),
    *row(3, 24, B(wood, 225, 5, 23, 0, 0, 5)),
)
add(
    "pen_stand",
    312,
    "support",
    B(rubber, 114, 89, 12),
    B(brass, 97, 74, 8, 0, 0, 12),
    *rim(brass, 36, 32, 74, 6, x=-21, z=20),
    *rim(iron, 31, 29, 42, 5, x=23, z=20),
)


add = register(DESIGNS, "electronics", "connections")
add(
    "two_pin_plug",
    64,
    "insert remove",
    B(white, 39, 39, 23),
    *row(2, 19, B(brass, 6, 19, 6, 0, 29, 8)),
    B(rubber, 17, 22, 16, 0, -29, 3),
    *row(3, 5, B(iron, 21, 2, 18, 0, -31, 2), "y"),
)
add(
    "grounded_plug",
    93,
    "insert remove",
    B(iron, 50, 44, 34),
    *row(2, 22, B(brass, 7, 18, 5, 0, 31, 8)),
    B(steel, 7, 24, 6, 0, 34, 22),
    B(rubber, 22, 26, 21, 0, -32, 6),
)
add(
    "data_connector",
    23,
    "insert",
    B(white, 21, 38, 12),
    B(steel, 15, 14, 7, 0, 25, 2),
    *row(4, 3, B(brass, 1, 9, 1, 0, 27, 9)),
    B(rubber, 12, 19, 11, 0, -27),
)
add(
    "ribbon_header",
    32,
    "insert",
    B(iron, 57, 15, 11),
    *row(10, 5, B(brass, 2, 2, 17, 0, 3, 11)),
    *row(10, 5, B(brass, 2, 2, 17, 0, -3, 11)),
    B(red, 5, 4, 8, -25, -9),
)
add(
    "network_plug",
    16,
    "insert",
    B(blue, 18, 29, 16),
    B(glass, 15, 22, 12, 0, 24),
    *row(8, 1.7, B(brass, 1, 12, 1, 0, 29, 12)),
    B(white, 6, 19, 5, 0, 17, 12),
)
add(
    "blade_fuse",
    9,
    "insert remove",
    *row(2, 13, B(steel, 5, 13, 4, 0, 16, 2)),
    B(red, 23, 21, 9),
    *row(2, 13, B(steel, 5, 5, 2, 0, -6, 9)),
)
add(
    "memory_module",
    52,
    "insert",
    B(green, 134, 34, 3),
    *row(8, 15, B(iron, 12, 18, 3, 0, 3, 3)),
    *row(25, 5, B(brass, 3, 7, 1, 0, -14, 3)),
)
add(
    "power_adapter",
    215,
    "insert",
    B(iron, 71, 65, 39),
    *row(2, 18, B(steel, 6, 18, 5, 0, 41, 11)),
    B(rubber, 21, 24, 19, 0, -41, 9),
    B(white, 44, 30, 1, 0, 0, 39),
)
add(
    "battery_pack",
    311,
    "insert",
    B(rubber, 78, 106, 34),
    B(yellow, 74, 101, 24, 0, 0, 34),
    *row(2, 59, B(iron, 8, 94, 8, 0, 0, 58)),
    *row(4, 9, B(brass, 5, 25, 2, 0, 27, 58)),
    B(red, 41, 14, 9, 0, -46, 53),
)

add = register(DESIGNS, "electronics", "components")
add(
    "circuit_board",
    114,
    "align",
    B(green, 117, 82, 3),
    B(iron, 36, 36, 6, -22, -6, 3),
    *row(4, 9, B(iron, 6, 22, 7, 22, 6, 3)),
    *row(11, 5, B(brass, 2, 4, 16, 0, 34, 3)),
    B(steel, 18, 14, 12, 43, -32, 3),
    *row(3, 16, B(blue, 12, 7, 8, 0, -33, 3)),
)
add(
    "heat_sink",
    217,
    "grasp",
    B(steel, 91, 68, 7),
    *row(12, 7, B(steel, 3, 68, 34, 0, 0, 7)),
    *row(2, 79, B(brass, 8, 64, 2, 0, 0, 41)),
)
add(
    "transformer_block",
    413,
    "carry",
    B(iron, 61, 48, 8),
    *row(2, 41, B(iron, 12, 43, 45, 0, 0, 8)),
    *row(8, 5, B(brass, 32, 38, 4, 0, 0, 30), "z"),
    B(iron, 56, 47, 9, 0, 0, 53),
    *row(4, 10, B(steel, 5, 12, 7, 0, -27, 4)),
)
add(
    "relay_cube",
    46,
    "insert",
    *feet(steel, 30, 27, 13, 4),
    B(iron, 36, 31, 6, 0, 0, 13),
    B(blue, 34, 30, 31, 0, 0, 19),
    B(white, 22, 14, 1, 0, 0, 50),
)
add(
    "development_board",
    83,
    "carry",
    B(blue, 93, 61, 4),
    *row(2, 51, B(iron, 76, 6, 9, 0, 0, 4), "y"),
    B(steel, 21, 16, 14, -39, -7, 4),
    B(iron, 22, 22, 5, 0, 0, 4),
    *row(4, 6, B(green, 4, 5, 3, 31, 0, 4), "y"),
)
add(
    "terminal_strip",
    79,
    "insert",
    B(white, 102, 23, 13),
    *row(6, 16, B(brass, 12, 18, 4, 0, 0, 13)),
    *row(7, 16, B(white, 3, 23, 16, 0, 0, 13)),
    *row(6, 16, B(iron, 8, 8, 4, 0, 0, 17)),
)
add(
    "server_drive",
    517,
    "insert",
    B(iron, 102, 147, 24),
    B(steel, 98, 143, 4, 0, 0, 24),
    B(white, 82, 91, 1, 0, -17, 28),
    *row(2, 88, B(steel, 9, 13, 4, 0, 59, 28)),
    B(brass, 46, 9, 8, 19, 76, 7),
)
add(
    "power_bank",
    264,
    "carry",
    B(iron, 72, 139, 18),
    B(steel, 73, 111, 19),
    B(white, 17, 2, 8, 12, 70, 5),
    *row(4, 7, B(mint, 3, 3, 2, 0, 46, 19)),
)

add = register(DESIGNS, "assembly", "alignment")
add("square_dowel", 65, "insert", B(wood, 24, 24, 103), B(brass, 24, 24, 11, 0, 0, 103))
add(
    "stepped_punch",
    103,
    "insert",
    B(steel, 15, 15, 43),
    B(steel, 26, 26, 41, 0, 0, 43),
    B(brass, 36, 36, 12, 0, 0, 84),
)
add(
    "tee_key",
    91,
    "insert turn",
    B(steel, 22, 18, 67),
    B(rubber, 85, 24, 18, 0, 0, 67),
    *row(2, 63, B(orange, 9, 25, 19, 0, 0, 67)),
)
add(
    "cross_key",
    147,
    "insert",
    B(iron, 49, 15, 48),
    B(iron, 15, 49, 48),
    B(steel, 58, 58, 8, 0, 0, 48),
    *rim(red, 39, 39, 19, 7, z=56),
)
add(
    "offset_key",
    114,
    "insert",
    B(steel, 33, 16, 68),
    B(steel, 12, 15, 68, 10, 15),
    B(brass, 53, 53, 13, 0, 5, 68),
)
add(
    "fork_pin",
    89,
    "insert",
    *row(2, 42, B(steel, 12, 15, 58)),
    B(iron, 61, 22, 12, 0, 0, 58),
    B(blue, 31, 17, 18, 0, 0, 70),
)
add(
    "bridge_key",
    132,
    "insert",
    *row(2, 71, B(wood, 21, 23, 36)),
    B(wood, 106, 32, 17, 0, 0, 36),
    B(brass, 33, 23, 7, 0, 0, 53),
)
add("guide_bushing", 151, "thread", *rim(brass, 49, 49, 24, 10), *rim(steel, 62, 62, 7, 15))
add(
    "slotted_shim", 74, "slide", B(steel, 74, 23, 8, 0, 27), *row(2, 54, B(steel, 20, 48, 8, 0, -8))
)
add(
    "dowel_block",
    207,
    "insert",
    B(wood, 104, 79, 20),
    *feet(wood, 76, 59, 36, 17, 20),
    B(wood, 27, 26, 24, 0, 0, 20),
)

add = register(DESIGNS, "assembly", "mounting")
add(
    "angle_bracket",
    163,
    "mount",
    B(steel, 64, 66, 8),
    B(steel, 64, 9, 73, 0, 28, 8),
    *row(2, 46, B(steel, 7, 38, 25, 0, 8, 8)),
)
add(
    "channel_section",
    210,
    "slide",
    B(iron, 116, 62, 7),
    *row(2, 54, B(iron, 116, 8, 37, 0, 0, 7), "y"),
)
add("tee_rail", 285, "slide", B(steel, 136, 58, 9), B(steel, 136, 9, 36, 0, 0, 9))
add("box_section", 286, "thread", *rim(steel, 61, 48, 124, 6))
add(
    "corner_gusset",
    97,
    "align",
    B(steel, 89, 11, 19),
    B(steel, 11, 76, 19, -39, 43),
    B(steel, 34, 34, 17, -24, 16),
    *row(3, 19, B(brass, 7, 7, 4, 18, 0, 19)),
)
add(
    "pipe_saddle",
    172,
    "clamp",
    *row(2, 79, B(steel, 39, 49, 8)),
    *row(2, 52, B(steel, 9, 49, 41)),
    B(steel, 61, 49, 10, 0, 0, 41),
)
add(
    "wall_cleat",
    216,
    "hang",
    B(wood, 184, 23, 47),
    B(wood, 167, 17, 20, 0, -19, 36),
    *row(2, 136, B(steel, 9, 9, 3, 0, 4, 47)),
)
add(
    "mounting_plate",
    310,
    "align",
    B(steel, 124, 89, 8),
    *feet(brass, 107, 73, 12, 11, 8),
    *rim(iron, 57, 44, 9, 6, z=8),
)
add(
    "latch_striker",
    63,
    "insert",
    *rim(steel, 43, 72, 9, 10),
    B(steel, 56, 14, 17, 0, -32),
    *row(2, 28, B(brass, 7, 7, 3, 0, 28, 9)),
)

add = register(DESIGNS, "warehouse", "load_handling")
add(
    "hand_truck",
    4800,
    "tilt",
    B(iron, 318, 204, 19),
    *row(2, 327, rod(steel, "x", 14, 67, 0, 109, 20.5)),
    *row(2, 341, rod(blue, "x", 6, 29, 0, 109, 39.5)),
    *row(2, 239, B(blue, 23, 31, 772, 0, 85, 19)),
    *row(4, 157, rod(blue, "x", 237, 27, 0, 86, 411), "z"),
    *row(2, 277, rod(rubber, "x", 54, 108, 0, 109)),
    *row(2, 239, rod(rubber, "y", 127, 31, 0, 131, 770)),
)
add(
    "wire_tote",
    861,
    "carry",
    *rim(steel, 298, 206, 9, 9),
    *row(13, 23, B(steel, 6, 201, 6)),
    *feet(steel, 298, 206, 160, 10),
    *rim(steel, 298, 206, 14, 13, z=156),
    *rim(steel, 298, 206, 8, 8, z=81),
)
add(
    "pallet_fork",
    3700,
    "lift",
    B(iron, 287, 42, 48, 0, 129),
    *row(2, 162, B(steel, 58, 359, 14, 0, -47)),
    *row(2, 162, B(iron, 58, 34, 205, 0, 131)),
    B(iron, 245, 28, 28, 0, 131, 172),
)
add(
    "corner_guard",
    317,
    "protect",
    B(yellow, 116, 12, 193),
    B(yellow, 12, 116, 193, -52, 52),
    *row(3, 64, B(iron, 117, 13, 18, 0, 0, 88), "z"),
)
add(
    "strap_buckle",
    117,
    "thread",
    *rim(steel, 81, 49, 9, 8),
    B(brass, 8, 38, 12),
    B(iron, 8, 38, 12, 19),
)
add(
    "packing_dispenser",
    461,
    "grip",
    B(red, 54, 174, 47),
    *row(2, 46, B(iron, 11, 91, 86, 0, 44)),
    B(white, 51, 83, 81, 0, 53, 9),
    B(rubber, 47, 46, 91, 0, -53, 33),
    B(steel, 54, 23, 37, 0, 93),
)
add(
    "slip_sheet_grip",
    638,
    "grip",
    B(iron, 214, 26, 21),
    *row(2, 145, B(steel, 23, 91, 17, 0, 42)),
    B(rubber, 173, 23, 26, 0, 84),
)
add(
    "stacking_corner",
    310,
    "stack",
    B(wood, 106, 96, 9),
    B(wood, 106, 9, 105, 0, 43, 9),
    B(wood, 9, 88, 105, -48, -4, 9),
    *rim(iron, 56, 52, 13, 7, x=13, y=-6, z=9),
)


add = register(DESIGNS, "healthcare", "patient_care")
add(
    "bedpan",
    512,
    "carry",
    *rim(white, 273, 188, 61, 11),
    B(white, 273, 188, 7),
    *rim(white, 287, 201, 17, 22, z=55),
    B(mint, 87, 75, 21, 0, -127, 24),
)
add(
    "medicine_organizer",
    108,
    "sort",
    B(white, 183, 57, 4),
    *rim(blue, 183, 57, 23, 4, z=4),
    *row(6, 25, B(blue, 3, 51, 23, 0, 0, 4)),
    *row(7, 25, B(mint, 17, 7, 3, 0, 27, 27)),
)
add("tongue_depressor", 8, "press", B(wood, 18, 152, 3), B(wood, 19, 26, 3, 0, -68))
add(
    "instrument_tray",
    397,
    "carry",
    B(steel, 236, 166, 6),
    *rim(steel, 236, 166, 27, 5, z=6),
    *row(5, 34, B(mint, 24, 109, 5, 0, 0, 6)),
    *row(2, 178, B(steel, 45, 9, 7, 0, -81, 33)),
)
add(
    "walking_frame",
    2280,
    "support",
    *feet(steel, 504, 361, 751, 23),
    *feet(rubber, 510, 368, 49, 37),
    *rim(steel, 504, 361, 31, 23, z=744),
    *row(2, 478, rod(rubber, "y", 211, 37, 0, -15, 775)),
    B(steel, 495, 26, 23, 0, 168, 329),
)
add(
    "crutch",
    621,
    "support",
    rod(steel, "z", 548, 29),
    rod(rubber, "z", 47, 45),
    *row(2, 138, rod(steel, "z", 672, 26, 0, 0, 508)),
    B(steel, 158, 29, 48, 0, 0, 506),
    B(rubber, 156, 37, 34, 0, 0, 788),
    B(rubber, 212, 54, 61, 0, 0, 1172),
)
add(
    "forearm_splint",
    212,
    "support",
    B(blue, 95, 286, 12),
    B(linen, 83, 266, 11, 0, 0, 12),
    *row(2, 94, B(blue, 12, 263, 38)),
    *row(2, 158, B(fabric, 107, 38, 6, 0, 0, 38), "y"),
)

add = register(DESIGNS, "laboratory", "lab_supplies")
add(
    "slide_holder",
    97,
    "sort",
    B(white, 93, 135, 7),
    *rim(blue, 93, 135, 35, 5, z=7),
    *row(10, 12, B(blue, 81, 3, 22, 0, 0, 7), "y"),
)
add(
    "microplate",
    51,
    "align",
    B(white, 128, 86, 5),
    *rim(white, 128, 86, 8, 4, z=5),
    *row(11, 10, B(white, 2, 78, 7, 0, 0, 5)),
    *row(7, 10, B(white, 119, 2, 7, 0, 0, 5), "y"),
)
add(
    "lab_tube_rack",
    223,
    "insert",
    *feet(blue, 173, 83, 66, 8),
    B(blue, 173, 83, 7),
    *rim(white, 173, 83, 9, 7, z=62),
    *row(5, 27, B(white, 5, 72, 9, 0, 0, 62)),
    B(white, 161, 7, 9, 0, 0, 62),
)
add(
    "weigh_boat",
    19,
    "carry",
    B(white, 89, 62, 3),
    *rim(white, 89, 62, 18, 3, z=3),
    B(white, 20, 16, 3, 0, -36),
)
add(
    "centrifuge_carrier",
    416,
    "insert",
    *rim(steel, 119, 73, 89, 8),
    B(steel, 119, 73, 7),
    *row(2, 35, B(steel, 7, 60, 89)),
    *row(2, 123, B(iron, 17, 31, 19, 0, 0, 63)),
)
add("glass_slide", 6, "align", B(glass, 76, 26, 2), B(white, 21, 26, 1, -27, 0, 2))
add(
    "sample_cuvette",
    13,
    "fill",
    *rim(glass, 18, 18, 52, 3),
    B(glass, 18, 18, 4),
    *rim(white, 21, 21, 7, 4, z=45),
)
add(
    "weighing_spatula",
    23,
    "scoop",
    B(steel, 12, 155, 4),
    B(steel, 24, 49, 4, 0, 95),
    *row(2, 21, B(steel, 3, 43, 9, 0, 98)),
    B(blue, 15, 65, 8, 0, -47),
)

add = register(DESIGNS, "retail", "checkout")
add(
    "price_gun",
    272,
    "grip",
    B(iron, 62, 127, 68),
    B(red, 46, 44, 103, 0, -21, 62),
    B(rubber, 48, 47, 22, 0, -21, 159),
    B(yellow, 22, 39, 39, 0, 11, 65),
    B(white, 51, 25, 22, 0, 62),
)
add(
    "card_reader",
    306,
    "insert",
    B(iron, 87, 161, 23),
    B(glass, 67, 53, 6, 0, 43, 23),
    *row(4, 19, B(white, 15, 66, 7, 0, -25, 23)),
    *row(2, 61, B(iron, 17, 17, 19, 0, -78, 19)),
    B(iron, 79, 21, 7, 0, -76, 36),
)
add(
    "label_roll_holder",
    368,
    "grasp",
    B(iron, 109, 153, 11),
    *row(2, 91, B(blue, 14, 47, 98, 0, 19, 11)),
    B(steel, 109, 21, 19, 0, 19, 84),
    B(white, 78, 89, 82, 0, 19, 24),
)
add(
    "cash_tray",
    453,
    "sort",
    B(iron, 297, 228, 9),
    *rim(iron, 297, 228, 43, 6, z=9),
    *row(4, 56, B(iron, 5, 212, 41, 0, 0, 9)),
    B(iron, 289, 6, 43, 0, -28, 9),
    *row(5, 57, B(steel, 18, 79, 7, 0, 53, 9)),
)
add(
    "receipt_printer",
    1064,
    "grasp",
    B(white, 131, 164, 73),
    B(iron, 127, 93, 45, 0, 32, 73),
    B(white, 114, 51, 32, 0, -49, 73),
    B(white, 83, 4, 56, 0, -18, 73),
    *row(3, 24, B(teal, 13, 12, 7, 0, -49, 105)),
)
add(
    "shopping_divider",
    139,
    "separate",
    B(rubber, 334, 41, 8),
    B(yellow, 332, 29, 24),
    B(yellow, 321, 16, 14, 0, 0, 24),
    B(iron, 247, 3, 13, 0, -15, 10),
)
add(
    "display_hook",
    117,
    "hang",
    B(steel, 12, 177, 11),
    B(steel, 12, 13, 38, 0, 83),
    B(steel, 51, 14, 57, 0, -84),
    *row(2, 37, B(steel, 9, 26, 11, 0, -95, 43)),
)

add = register(DESIGNS, "music", "instruments")
add(
    "xylophone",
    963,
    "strike",
    *row(2, 118, B(wood, 322, 22, 20), "y"),
    *row(8, 39, B(blue, 34, 161, 12, 0, 0, 20)),
    *row(8, 39, B(brass, 8, 8, 4, 0, 61, 32)),
    *row(8, 39, B(steel, 8, 8, 4, 0, -61, 32)),
)
add(
    "tuning_fork",
    89,
    "strike",
    B(steel, 13, 79, 11, 0, -44),
    B(steel, 47, 18, 11),
    *row(2, 38, B(steel, 9, 112, 11, 0, 63)),
)
add(
    "hand_bell",
    192,
    "shake",
    B(brass, 77, 71, 12),
    *rim(brass, 77, 71, 44, 7),
    B(brass, 71, 64, 21, 0, 0, 44),
    rod(wood, "z", 72, 24, 0, 0, 65),
)
add(
    "wood_block",
    226,
    "strike",
    *rim(wood, 152, 63, 38, 14),
    B(wood, 152, 63, 9, 0, 0, 38),
    B(wood, 152, 63, 8),
)
add(
    "tambourine",
    243,
    "shake",
    *rim(wood, 180, 166, 33, 15),
    *row(3, 54, B(brass, 27, 43, 6, 0, 81, 17)),
    *row(3, 54, B(brass, 27, 43, 6, 0, -81, 17)),
)
add(
    "harmonica",
    126,
    "grip",
    B(steel, 107, 28, 6),
    *row(11, 10, B(iron, 4, 26, 7, 0, 0, 6)),
    B(steel, 107, 28, 6, 0, 0, 13),
    *row(2, 90, B(brass, 7, 7, 3, 0, 0, 19)),
)
add(
    "thumb_piano",
    322,
    "press",
    B(wood, 129, 174, 29),
    B(steel, 111, 9, 12, 0, 22, 29),
    *row(11, 10, B(steel, 6, 89, 3, 0, 14, 41)),
    B(brass, 114, 8, 5, 0, 33, 44),
)

add = register(DESIGNS, "playroom", "toys")
add(
    "toy_train",
    349,
    "push",
    B(wood, 152, 61, 19, 0, 0, 15),
    *[rod(iron, "y", 14, 34, x, y, 0) for x in (-51, 51) for y in (-35, 35)],
    *[rod(brass, "y", 4, 19, x, y, 7.5) for x in (-51, 51) for y in (-43, 43)],
    *row(2, 57, B(glass, 29, 3, 22, -47, 0, 58), "y"),
    B(blue, 53, 57, 57, -47, 0, 34),
    rod(red, "x", 95, 44, 26, 0, 34),
    rod(iron, "z", 25, 21, 43, 0, 75),
    rod(iron, "z", 6, 28, 43, 0, 100),
    rod(brass, "x", 6, 32, 74, 0, 40),
    B(yellow, 62, 63, 9, -47, 0, 91),
)
add(
    "toy_airplane",
    177,
    "carry",
    B(red, 39, 187, 39),
    B(wood, 211, 48, 12, 0, 22, 31),
    B(wood, 79, 21, 9, 0, -72, 34),
    B(red, 9, 44, 39, 0, -71, 42),
    *row(2, 83, B(white, 24, 46, 3, 0, 22, 43)),
)
add(
    "toy_robot",
    267,
    "stack",
    *row(2, 47, B(iron, 31, 51, 24)),
    B(blue, 73, 44, 75, 0, 0, 24),
    B(white, 58, 48, 42, 0, 0, 99),
    *row(2, 91, B(red, 19, 34, 62, 0, 0, 33)),
    *row(2, 26, B(iron, 13, 6, 9, 0, -24, 121)),
)
add(
    "toy_sailboat",
    168,
    "carry",
    B(wood, 93, 194, 27),
    B(blue, 69, 119, 21, 0, -11, 27),
    B(wood, 8, 8, 148, 0, 0, 48),
    B(white, 9, 59, 76, 0, 30, 64),
    B(white, 9, 34, 44, 0, 17, 140),
)
add(
    "building_arch",
    142,
    "bridge",
    *row(2, 91, B(wood, 27, 51, 71)),
    B(red, 118, 51, 31, 0, 0, 71),
    B(yellow, 71, 51, 16, 0, 0, 102),
)
add(
    "toy_house",
    357,
    "insert",
    B(wood, 121, 99, 11),
    *row(2, 106, B(blue, 15, 96, 81, 0, 0, 11)),
    B(blue, 102, 16, 81, 0, 41, 11),
    B(red, 137, 115, 17, 0, 0, 92),
    B(red, 91, 104, 21, 0, 0, 109),
    B(red, 49, 101, 17, 0, 0, 130),
)
add(
    "doll_bed",
    479,
    "support",
    B(wood, 181, 322, 17, 0, 0, 34),
    *feet(wood, 181, 322, 61, 18),
    B(linen, 151, 285, 22, 0, 0, 51),
    B(wood, 178, 17, 116, 0, 148, 50),
    B(fabric, 129, 71, 29, 0, 93, 73),
)
add(
    "rocking_horse",
    811,
    "grip",
    *row(2, 105, B(wood, 16, 224, 22)),
    *feet(wood, 121, 151, 85, 19, 22),
    B(wood, 136, 187, 23, 0, 0, 107),
    B(wood, 54, 47, 96, 0, 67, 130),
    B(wood, 61, 91, 38, 0, 44, 226),
    B(leather, 89, 104, 14, 0, -19, 130),
)

add = register(DESIGNS, "outdoors", "camping")
add(
    "tent_stake",
    92,
    "insert",
    rod(steel, "z", 241, 15),
    B(steel, 61, 15, 18, 20, 0, 226),
    B(steel, 12, 15, 31, 45, 0, 208),
)
add(
    "camp_lantern",
    590,
    "carry",
    rod(iron, "z", 33, 127),
    rod(glass, "z", 119, 89, 0, 0, 33),
    *feet(steel, 111, 93, 119, 9, 33),
    rod(iron, "z", 24, 128, 0, 0, 152),
    *row(2, 86, B(steel, 8, 12, 53, 0, 0, 175)),
    B(leather, 99, 16, 14, 0, 0, 226),
)
add(
    "camp_stool",
    1540,
    "support",
    *feet(iron, 278, 249, 329, 22),
    *rim(iron, 296, 261, 27, 24, z=312),
    B(fabric, 296, 261, 29, 0, 0, 339),
    *row(2, 228, B(steel, 263, 21, 19, 0, 0, 112), "y"),
)
add(
    "fire_grate",
    1620,
    "support",
    *feet(iron, 322, 208, 67, 20),
    *rim(iron, 322, 208, 17, 17, z=67),
    *row(11, 27, B(iron, 9, 186, 14, 0, 0, 67)),
)
add(
    "camp_shovel",
    731,
    "scoop",
    B(iron, 157, 192, 14, 0, 128),
    *row(2, 143, B(iron, 14, 174, 24, 0, 128, 13)),
    rod(wood, "y", 291, 31, 0, -83),
    *row(2, 76, B(steel, 17, 81, 19, 0, -242)),
    B(steel, 93, 16, 19, 0, -205),
    B(rubber, 104, 22, 27, 0, -286),
)
add(
    "folding_map",
    128,
    "carry",
    *row(5, 2, B(linen, 111, 198, 2, 0, 0, 4), "z"),
    B(green, 113, 198, 2, 0, 0, 10),
    B(white, 54, 134, 1, 0, 0, 12),
)
add(
    "trail_sign",
    711,
    "align",
    B(wood, 327, 84, 17),
    B(white, 211, 23, 5, 0, 0, 17),
    B(white, 18, 62, 5, 95, 0, 17),
    *row(2, 287, B(iron, 11, 11, 6, 0, 0, 17)),
)


add = register(DESIGNS, "garage", "automotive")
add(
    "brake_rotor",
    5620,
    "lift align",
    rod(steel, "z", 21, 267),
    rod(iron, "z", 28, 129, 0, 0, 21),
    rod(steel, "z", 7, 71, 0, 0, 49),
    *feet(iron, 84, 84, 8, 14, 49),
)
add(
    "spark_plug",
    49,
    "insert turn",
    rod(steel, "z", 21, 13),
    *row(7, 2, rod(iron, "z", 1, 15, 0, 0, 10), "z"),
    B(steel, 18, 18, 12, 0, 0, 21),
    rod(porcelain, "z", 33, 14, 0, 0, 33),
    *row(5, 4, rod(porcelain, "z", 2, 17, 0, 0, 51), "z"),
    rod(steel, "z", 9, 8, 0, 0, 66),
)
add(
    "jumper_clamp",
    170,
    "grip",
    *row(2, 31, B(red, 22, 103, 29, 0, -45)),
    B(steel, 47, 37, 19, 0, 11, 4),
    *row(2, 28, B(brass, 12, 63, 23, 0, 45, 3)),
    rod(steel, "z", 26, 18, 0, 11),
)
add(
    "lug_wrench",
    1520,
    "turn",
    rod(steel, "x", 372, 19, 0, 0, 7),
    rod(steel, "y", 372, 19, 0, 0, 7),
    *row(2, 375, rod(steel, "x", 52, 33)),
    *row(2, 380, rod(steel, "y", 44, 31, 0, 0, 1), "y"),
)
add(
    "tire_gauge",
    141,
    "press",
    rod(iron, "z", 24, 62),
    rod(white, "z", 3, 53, 0, 0, 24),
    B(red, 3, 23, 2, 0, 9, 27),
    rod(brass, "y", 98, 13, 0, -75, 5),
    rod(steel, "y", 26, 22, 0, -131, 2),
)
add(
    "ignition_coil",
    263,
    "insert",
    rod(rubber, "z", 114, 27),
    rod(iron, "z", 28, 44, 0, 0, 114),
    B(iron, 57, 52, 46, 0, 0, 142),
    B(blue, 36, 34, 27, 0, -38, 151),
    *row(3, 8, B(brass, 3, 18, 5, 0, -63, 162)),
)
add(
    "starter_battery",
    13800,
    "lift connect",
    B(iron, 240, 174, 173),
    B(blue, 245, 176, 28, 0, 0, 173),
    *row(2, 186, rod(steel, "z", 24, 21, 0, -58, 201)),
    B(red, 38, 39, 8, 93, -58, 201),
    *row(2, 156, B(iron, 13, 24, 57, 0, 0, 201)),
    B(rubber, 169, 25, 19, 0, 0, 258),
)
add(
    "car_key",
    44,
    "insert turn",
    B(iron, 37, 62, 18, 0, -21),
    B(steel, 12, 54, 5, 0, 31, 7),
    *row(4, 9, B(steel, 6, 5, 5, 8, 37, 7), "y"),
    *row(2, 18, B(rubber, 23, 14, 3, 0, -20, 18), "y"),
    *rim(steel, 28, 23, 5, 4, y=-60, z=6),
)

add = register(DESIGNS, "studio", "optics")
add(
    "binoculars",
    614,
    "grip align",
    *row(2, 67, rod(iron, "y", 127, 57)),
    *row(2, 67, rod(glass, "y", 6, 49, 0, 65, 4)),
    *row(2, 67, rod(rubber, "y", 32, 36, 0, -74, 11)),
    B(steel, 89, 48, 14, 0, 0, 21),
    rod(iron, "y", 41, 27, 0, -35, 14),
)
add(
    "spotting_scope",
    812,
    "align",
    rod(green, "y", 234, 59, 0, 0, 19),
    rod(iron, "y", 52, 72, 0, 111, 12),
    rod(glass, "y", 7, 65, 0, 138, 15),
    rod(rubber, "y", 68, 38, 0, -143, 29),
    B(steel, 54, 61, 26),
)
add(
    "flash_unit",
    358,
    "mount",
    B(iron, 43, 34, 11),
    B(iron, 68, 55, 141, 0, 0, 11),
    B(iron, 82, 82, 62, 0, -9, 152),
    B(white, 72, 7, 47, 0, -52, 160),
    *row(6, 7, B(linen, 70, 3, 3, 0, -57, 182), "z"),
    B(glass, 41, 6, 28, 0, 27, 78),
)
add(
    "camera_cage",
    313,
    "mount grasp",
    *rim(iron, 165, 119, 19, 13),
    *row(2, 151, B(iron, 14, 52, 109, 0, 0, 19)),
    B(iron, 165, 52, 14, 0, 0, 128),
    *row(5, 27, rod(steel, "z", 4, 12, 0, 0, 142)),
    *row(2, 99, B(iron, 14, 29, 36, 0, 0, 142)),
    B(leather, 129, 31, 24, 0, 0, 178),
)
add(
    "light_meter",
    123,
    "align",
    B(iron, 64, 123, 29),
    B(glass, 48, 42, 6, 0, -26, 29),
    rod(steel, "z", 9, 48, 0, 31, 29),
    rod(white, "z", 18, 36, 0, 31, 38),
    *row(3, 17, rod(blue, "z", 5, 11, 0, -55, 29)),
)
add(
    "film_cartridge",
    32,
    "insert",
    rod(iron, "z", 49, 26),
    rod(steel, "z", 4, 29),
    rod(steel, "z", 4, 29, 0, 0, 45),
    rod(iron, "z", 8, 11, 0, 0, 49),
    B(yellow, 15, 5, 45, 14, 0, 2),
)
add(
    "tripod_plate",
    97,
    "mount slide",
    B(iron, 82, 53, 9),
    B(steel, 71, 42, 9, 0, 0, 9),
    *row(2, 43, B(rubber, 25, 34, 4, 0, 0, 18)),
    rod(steel, "z", 11, 7, 0, 0, 18),
)

add = register(DESIGNS, "studio", "audio")
add(
    "vocal_microphone",
    297,
    "grip",
    rod(iron, "y", 149, 26, 0, -32, 13),
    rod(steel, "y", 17, 34, 0, 42, 9),
    rod(iron, "y", 47, 51, 0, 73, 1),
    rod(steel, "y", 5, 53, 0, 74),
    B(rubber, 13, 31, 4, 0, 1, 37),
)
add(
    "studio_monitor",
    4900,
    "support",
    B(wood, 221, 243, 338),
    B(iron, 216, 12, 331, 0, -126, 3),
    rod(rubber, "y", 15, 169, 0, -138, 29),
    rod(iron, "y", 12, 125, 0, -149, 51),
    rod(steel, "y", 13, 42, 0, -161, 92),
    rod(iron, "y", 13, 79, 0, -137, 217),
    rod(brass, "y", 9, 39, 0, -146, 237),
)
add(
    "mixing_console",
    1420,
    "press slide",
    B(iron, 311, 247, 42),
    *row(7, 39, B(steel, 6, 101, 3, 0, -49, 42)),
    *row(7, 39, B(white, 24, 18, 13, 0, -57, 45)),
    *row(7, 39, rod(blue, "z", 19, 24, 0, 31, 42)),
    *row(7, 39, rod(rubber, "z", 19, 24, 0, 67, 42)),
    *row(7, 39, B(red, 19, 15, 7, 0, 101, 42)),
)
add(
    "cassette_tape",
    59,
    "insert",
    B(iron, 101, 64, 12),
    B(glass, 69, 22, 2, 0, 4, 12),
    *row(2, 42, rod(white, "z", 4, 18, 0, 4, 12)),
    *row(2, 42, rod(iron, "z", 2, 8, 0, 4, 16)),
    B(linen, 81, 11, 1, 0, -18, 12),
)
add(
    "headphones",
    317,
    "hang grip",
    B(leather, 163, 38, 19, 0, 83),
    *row(2, 146, B(steel, 15, 131, 14, 0, 7, 3)),
    *row(2, 139, rod(iron, "x", 29, 81, 0, -71, 0)),
    *row(2, 98, rod(leather, "x", 22, 79, 0, -71, 1)),
)
add(
    "audio_jack",
    32,
    "insert",
    rod(rubber, "y", 41, 13, 0, -13),
    rod(brass, "y", 32, 6, 0, 22, 3.5),
    *row(2, 9, rod(iron, "y", 2, 7, 0, 27, 3), "y"),
    rod(iron, "y", 17, 8, 0, -39, 2.5),
)
add(
    "drum_pedal_beater",
    87,
    "strike",
    rod(steel, "y", 167, 7, 0, -31, 16),
    rod(iron, "x", 32, 19, 0, 51, 10),
    rod(linen, "x", 36, 39, 0, 64),
)

add = register(DESIGNS, "gym", "equipment")
add(
    "dumbbell",
    4500,
    "lift",
    rod(steel, "x", 276, 29, 0, 0, 49),
    *row(2, 189, rod(iron, "x", 54, 127)),
    *row(2, 251, rod(steel, "x", 18, 55, 0, 0, 36)),
)
add(
    "kettlebell",
    8000,
    "lift carry",
    rod(iron, "z", 148, 175),
    *row(2, 141, rod(iron, "z", 97, 35, 0, 0, 137)),
    rod(iron, "x", 176, 35, 0, 0, 219),
    rod(yellow, "y", 9, 65, 0, -85, 43),
)
add(
    "push_up_bar",
    714,
    "support grip",
    *row(2, 171, rod(rubber, "y", 161, 28)),
    *row(2, 171, rod(steel, "z", 97, 27, 0, 0, 14)),
    rod(steel, "x", 197, 26, 0, 0, 97),
    rod(rubber, "x", 152, 37, 0, 0, 91),
)
add(
    "foam_roller",
    531,
    "push",
    rod(blue, "x", 344, 141, 0, 0, 3),
    *row(13, 26, rod(teal, "x", 12, 147)),
)
add(
    "ab_wheel",
    590,
    "push",
    rod(steel, "x", 285, 25, 0, 0, 75),
    rod(rubber, "x", 67, 176),
    *row(2, 74, rod(orange, "x", 11, 135, 0, 0, 20)),
    *row(2, 191, rod(rubber, "x", 107, 37, 0, 0, 69)),
)
add(
    "yoga_block",
    251,
    "support",
    B(purple, 229, 153, 95),
    *row(2, 72, B(mint, 231, 155, 6, 0, 0, 45), "z"),
)
add(
    "balance_board",
    1491,
    "tilt",
    B(wood, 453, 271, 29, 0, 0, 92),
    rod(wood, "y", 236, 109),
    *row(2, 285, B(rubber, 114, 225, 7, 0, 0, 121)),
)

add = register(DESIGNS, "playroom", "table_games")
add(
    "chess_rook",
    52,
    "stack",
    rod(iron, "z", 9, 42),
    rod(iron, "z", 11, 34, 0, 0, 9),
    rod(iron, "z", 31, 26, 0, 0, 20),
    rod(iron, "z", 11, 38, 0, 0, 51),
    *feet(iron, 28, 28, 9, 8, 62),
)
add(
    "chess_king",
    83,
    "stack",
    rod(wood, "z", 13, 49),
    rod(wood, "z", 21, 38, 0, 0, 13),
    rod(wood, "z", 39, 27, 0, 0, 34),
    rod(wood, "z", 13, 41, 0, 0, 73),
    B(brass, 7, 7, 28, 0, 0, 86),
    B(brass, 24, 7, 7, 0, 0, 99),
)
add(
    "domino_tile",
    19,
    "stack align",
    B(white, 26, 51, 8),
    B(iron, 25, 2, 1, 0, 0, 8),
    *row(2, 13, rod(iron, "z", 1, 4, 0, 13, 8)),
    rod(iron, "z", 1, 4, 0, -13, 8),
)
add(
    "air_hockey_striker",
    178,
    "push",
    rod(red, "z", 17, 94),
    rod(red, "z", 46, 33, 0, 0, 17),
    rod(rubber, "z", 11, 44, 0, 0, 63),
)
add(
    "table_tennis_paddle",
    172,
    "strike",
    rod(wood, "z", 9, 151, 0, 42, 3),
    rod(red, "z", 3, 151, 0, 42, 12),
    rod(iron, "z", 3, 151, 0, 42),
    B(wood, 31, 114, 18, 0, -78),
)
add(
    "dice_cup",
    201,
    "cover shake",
    *rim(leather, 79, 79, 103, 6),
    B(wood, 79, 79, 9),
    *rim(brass, 81, 81, 5, 7, z=93),
)
add(
    "cribbage_board",
    302,
    "align",
    B(wood, 306, 91, 21),
    *row(14, 18, rod(iron, "z", 2, 7, 0, 21, 21)),
    *row(14, 18, rod(iron, "z", 2, 7, 0, -21, 21)),
    B(brass, 273, 3, 2, 0, 0, 21),
)
