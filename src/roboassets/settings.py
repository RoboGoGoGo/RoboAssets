"""Individual models specified in millimetres. See construction for part conventions."""

from .construction import Block as B
from .construction import (
    blue,
    brass,
    fabric,
    feet,
    glass,
    iron,
    leather,
    linen,
    orange,
    porcelain,
    register,
    rim,
    rod,
    row,
    rubber,
    steel,
    white,
    wood,
    yellow,
)

DESIGNS = {}

add = register(DESIGNS, "living_room", "lounge")
add(
    "sectional_sofa",
    0,
    "support",
    *feet(wood, 1960, 805, 96, 73),
    B(wood, 2020, 863, 145, 0, 0, 96),
    *row(3, 578, B(fabric, 571, 679, 169, 0, -68, 241)),
    B(fabric, 2020, 149, 577, 0, 356, 241),
    *row(2, 1880, B(fabric, 140, 721, 380, 0, -71, 241)),
    B(fabric, 570, 587, 310, 578, -724, 100),
    *row(2, 465, B(wood, 60, 60, 100, 578, -970)),
)
add(
    "reading_armchair",
    0,
    "support",
    *feet(wood, 764, 718, 148, 64),
    B(leather, 801, 752, 163, 0, 0, 148),
    B(linen, 589, 589, 128, 0, -63, 311),
    *row(2, 696, B(leather, 105, 672, 341, 0, -34, 311)),
    B(leather, 804, 137, 682, 0, 307, 311),
    B(linen, 530, 107, 345, 0, 185, 439),
)
add(
    "ottoman",
    0,
    "support",
    *feet(wood, 505, 483, 76, 69),
    B(leather, 544, 517, 282, 0, 0, 76),
    B(brass, 546, 519, 15, 0, 0, 358),
    B(linen, 552, 528, 81, 0, 0, 373),
)
add(
    "daybed",
    0,
    "support",
    *feet(iron, 1840, 720, 251, 49),
    B(wood, 1884, 776, 92, 0, 0, 251),
    B(fabric, 1792, 733, 159, 0, 0, 343),
    *row(2, 1850, B(wood, 71, 774, 433, 0, 0, 343)),
    *row(2, 1590, B(linen, 172, 644, 145, 0, 0, 502)),
)
add(
    "tv_stand",
    0,
    "support",
    *feet(iron, 1290, 406, 125, 42),
    B(wood, 1340, 437, 36, 0, 0, 125),
    *row(4, 432, B(wood, 22, 414, 287, 0, 0, 161)),
    B(iron, 1340, 448, 42, 0, 0, 448),
    B(glass, 963, 57, 556, 0, 88, 574),
    B(iron, 385, 176, 23, 0, 91, 490),
    B(iron, 112, 56, 81, 0, 89, 513),
)
add(
    "reading_nook",
    0,
    "support",
    B(wood, 1280, 635, 320),
    B(linen, 1180, 587, 116, 0, 0, 320),
    *row(2, 1230, B(wood, 50, 635, 1700)),
    B(wood, 1280, 635, 54, 0, 0, 1700),
    B(wood, 1190, 43, 1380, 0, 296, 320),
    *row(2, 850, B(fabric, 276, 179, 321, 0, 168, 436)),
)

add = register(DESIGNS, "bedroom", "sleeping")
add(
    "double_bed",
    0,
    "support",
    *feet(wood, 1480, 1960, 205, 87),
    B(wood, 1550, 2050, 163, 0, 0, 205),
    B(linen, 1512, 1991, 215, 0, 0, 368),
    B(wood, 1580, 86, 1010, 0, 1030),
    B(fabric, 1533, 1290, 75, 0, -391, 583),
    *row(2, 681, B(linen, 641, 418, 118, 0, 713, 583)),
)
add(
    "bunk_bed",
    0,
    "support",
    *feet(wood, 1030, 2020, 1730, 67),
    *row(2, 989, B(wood, 1030, 2020, 111, 0, 0, 745.5), "z"),
    *row(2, 989, B(linen, 891, 1874, 159, 0, 0, 856.5), "z"),
    *row(2, 1924, B(wood, 997, 49, 92, 0, 0, 1610), "y"),
    *row(2, 362, B(wood, 42, 61, 1724, -281, -1037)),
    *row(6, 241, rod(wood, "x", 325, 50, -281, -1037, 784), "z"),
)
add(
    "crib",
    0,
    "support",
    *feet(wood, 747, 1296, 981, 58),
    B(wood, 731, 1288, 109, 0, 0, 347),
    B(linen, 646, 1196, 115, 0, 0, 456),
    *rim(wood, 747, 1296, 71, 61, z=981),
    *row(13, 87, B(wood, 24, 32, 540, -354, 0, 448), "y"),
    *row(13, 87, B(wood, 24, 32, 540, 354, 0, 448), "y"),
    *row(2, 1245, B(wood, 685, 38, 578, 0, 0, 416), "y"),
)
add(
    "vanity_table",
    0,
    "support",
    *feet(wood, 1060, 452, 719, 54),
    B(wood, 1110, 487, 45, 0, 0, 719),
    *row(2, 767, B(wood, 51, 39, 810, 0, 181, 764)),
    B(glass, 721, 34, 716, 0, 184, 839),
    B(wood, 831, 76, 43, 0, 181, 1555),
)
add(
    "wardrobe_rail",
    0,
    "hang",
    *row(2, 967, B(iron, 75, 522, 43)),
    *row(2, 967, B(iron, 42, 42, 1590, 0, 0, 43)),
    B(steel, 1084, 54, 39, 0, 0, 1576),
    B(wood, 1014, 438, 28, 0, 0, 131),
)
add(
    "valet_stand",
    0,
    "hang",
    B(wood, 418, 331, 61),
    B(wood, 55, 58, 1117, 0, 0, 61),
    B(brass, 452, 41, 52, 0, 0, 1178),
    B(wood, 348, 119, 22, 0, -53, 936),
    B(steel, 307, 24, 24, 0, -105, 679),
    B(steel, 24, 98, 24, 0, -62, 679),
)

add = register(DESIGNS, "bathroom", "sanitary")
add(
    "wash_basin",
    0,
    "contain",
    B(porcelain, 305, 376, 648),
    B(porcelain, 631, 492, 51, 0, 0, 648),
    *rim(porcelain, 631, 492, 132, 46, z=699),
    B(porcelain, 535, 71, 132, 0, 168, 699),
    rod(steel, "z", 144, 46, 0, 167, 831),
    *row(2, 234, rod(steel, "z", 39, 51, 0, 168, 831)),
    rod(iron, "z", 4, 61, 0, -31, 699),
    rod(steel, "y", 159, 38, 0, 107, 950),
    rod(steel, "z", 24, 35, 0, 36, 934),
)
add(
    "shower_pan",
    0,
    "contain",
    B(porcelain, 896, 915, 37),
    *rim(white, 896, 915, 88, 55, z=37),
    B(steel, 107, 107, 6, 246, 251, 37),
    *row(6, 14, B(iron, 76, 5, 2, 246, 251, 43), "y"),
)
add(
    "bath_tub",
    0,
    "contain",
    B(porcelain, 1608, 731, 108),
    *rim(porcelain, 1608, 731, 411, 68, z=108),
    *rim(white, 1640, 763, 32, 92, z=519),
    *row(2, 144, B(steel, 41, 41, 47, 742, 0, 551), "y"),
)
add(
    "toilet",
    0,
    "support",
    B(porcelain, 307, 447, 329),
    B(porcelain, 394, 578, 67, 0, -37, 329),
    *rim(white, 389, 467, 32, 61, y=-73, z=396),
    B(porcelain, 377, 178, 452, 0, 196, 396),
    B(porcelain, 411, 197, 29, 0, 196, 848),
    B(steel, 52, 35, 9, 103, 192, 877),
)
add(
    "towel_tree",
    0,
    "hang",
    B(steel, 372, 335, 48),
    rod(iron, "z", 1108, 44, 0, 0, 48),
    B(steel, 543, 52, 35, 0, 0, 1156),
    rod(steel, "x", 439, 39, 43, 0, 763),
    *row(2, 503, B(brass, 31, 44, 67, 0, 0, 1124)),
)
add(
    "shower_bench",
    0,
    "support",
    *feet(steel, 518, 349, 421, 38),
    *feet(rubber, 536, 366, 37, 57),
    *row(4, 91, B(white, 551, 83, 36, 0, 0, 421), "y"),
    *row(2, 466, B(steel, 32, 348, 32, 0, 0, 392)),
)

add = register(DESIGNS, "office", "workplace")
add(
    "printer_station",
    0,
    "support",
    *feet(iron, 740, 594, 92, 55),
    B(white, 761, 606, 592, 0, 0, 92),
    *row(3, 142, B(iron, 519, 31, 39, 0, -301, 359), "z"),
    B(iron, 745, 589, 43, 0, 0, 684),
    B(white, 641, 116, 221, 0, 234, 727),
    B(white, 96, 492, 214, -312, -39, 727),
    B(white, 739, 602, 87, 0, 0, 941),
    B(glass, 209, 113, 17, 182, -202, 1028),
)
add(
    "mail_sorter",
    0,
    "sort",
    B(wood, 787, 347, 23),
    *row(5, 191, B(wood, 22, 347, 716, 0, 0, 23)),
    *row(6, 116, B(wood, 776, 347, 18, 0, 0, 416), "z"),
    B(iron, 787, 22, 741, 0, 171),
    B(wood, 795, 363, 24, 0, 0, 741),
)
add(
    "standing_lectern",
    0,
    "support",
    B(iron, 574, 471, 48),
    B(wood, 319, 132, 1019, 0, 0, 48),
    B(wood, 632, 477, 64, 0, 0, 1067),
    B(brass, 569, 31, 28, 0, -219, 1131),
)
add(
    "filing_trolley",
    0,
    "sort",
    *feet(rubber, 617, 448, 69, 54),
    B(steel, 644, 476, 49, 0, 0, 69),
    *feet(steel, 644, 476, 745, 31, 118),
    *rim(iron, 644, 476, 54, 32, z=815),
    *row(2, 367, B(steel, 594, 28, 44, 0, 0, 815), "y"),
    B(white, 590, 421, 19, 0, 0, 174),
)
add(
    "conference_table",
    0,
    "support",
    *row(2, 1161, B(iron, 398, 691, 37)),
    *row(2, 1161, B(steel, 172, 318, 666, 0, 0, 37)),
    B(wood, 2251, 987, 64, 0, 0, 703),
    B(iron, 374, 124, 7, 0, 0, 767),
)
add(
    "whiteboard_stand",
    0,
    "support",
    *row(2, 1044, B(steel, 71, 546, 43)),
    *row(2, 1044, B(steel, 36, 47, 1840)),
    B(white, 1203, 42, 912, 0, 0, 856),
    *row(2, 920, B(iron, 1224, 57, 27, 0, 0, 1305), "z"),
    B(steel, 669, 114, 22, 0, -66, 834),
)

add = register(DESIGNS, "street", "streetscape")
add(
    "bus_shelter",
    0,
    "shelter",
    *row(2, 2450, B(iron, 109, 1270, 71)),
    *row(2, 2450, B(iron, 84, 91, 2281, 0, 523)),
    B(glass, 2380, 43, 1984, 0, 527, 144),
    B(iron, 2670, 1522, 91, 0, 0, 2281),
    *row(2, 1390, B(iron, 104, 343, 422, 0, 305)),
    B(wood, 1884, 402, 61, 0, 306, 422),
)
add(
    "bollard",
    0,
    "block",
    B(iron, 217, 217, 78),
    B(yellow, 148, 148, 846, 0, 0, 78),
    *row(2, 152, B(iron, 154, 154, 65, 0, 0, 633), "z"),
    B(steel, 160, 160, 26, 0, 0, 924),
)
add(
    "parcel_drop",
    0,
    "insert",
    B(blue, 482, 413, 876),
    B(blue, 477, 218, 239, 0, 95, 876),
    *row(2, 438, B(blue, 42, 193, 239, 0, -110, 876)),
    B(blue, 509, 441, 66, 0, 0, 1115),
    B(iron, 412, 51, 23, 0, -214, 883),
)
add(
    "bike_stand",
    0,
    "insert",
    *row(2, 578, B(steel, 122, 491, 34)),
    *row(2, 578, B(steel, 57, 52, 774, 0, 0, 34)),
    B(steel, 635, 75, 65, 0, 0, 808),
    B(steel, 559, 32, 39, 0, 0, 327),
)
add(
    "street_kiosk",
    0,
    "support",
    B(iron, 604, 534, 104),
    B(steel, 412, 305, 1058, 0, 0, 104),
    B(iron, 577, 387, 662, 0, 0, 1162),
    B(glass, 483, 22, 482, 0, -196, 1261),
    B(steel, 340, 182, 33, 0, -231, 1112),
)
add(
    "traffic_barrier",
    0,
    "block",
    *row(2, 1348, B(rubber, 182, 489, 72)),
    *row(2, 1348, B(iron, 85, 69, 991)),
    B(orange, 1653, 78, 211, 0, 0, 709),
    *row(6, 259, B(white, 108, 81, 209, 0, 0, 710)),
)
add(
    "park_bench",
    0,
    "support",
    *row(2, 1160, B(iron, 115, 493, 412)),
    *row(4, 112, B(wood, 1570, 105, 44, 0, 0, 412), "y"),
    *row(2, 1160, B(iron, 64, 69, 493, 0, 199, 391)),
    *row(3, 124, B(wood, 1570, 55, 105, 0, 172, 673), "z"),
)
