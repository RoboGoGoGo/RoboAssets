"""Workholding, access, flow and control mechanisms. Dimensions in mm and grams."""

from .construction import Block as B
from .construction import (
    Motion,
    blue,
    brass,
    feet,
    glass,
    green,
    iron,
    orange,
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


def slide(name, axis, stroke, mass, *parts, resistance=0.04):
    return Motion(name, axis, stroke, mass, parts, resistance)


def hinge(name, axis, pivot, angle, mass, *parts, resistance=0.04):
    return Motion(name, axis, angle, mass, parts, resistance, pivot)


add = register(DESIGNS, "assembly", "insertion")


def socket(name, stock, depth, *slots):
    """Machine a plate around rectangular openings (x, y, width, depth).

    Adjacent slices share faces. Material is omitted even in overlapping cuts.
    The 10 mm backing plate stops the key. A contrasting pad stages loose parts.
    """
    cuts = {-68, 68}
    for x, _y, w, _d in slots:
        cuts.update((x - w / 2, x + w / 2))
    edges = sorted(cuts)
    plate = []
    for a, b in zip(edges[:-1], edges[1:], strict=True):
        x = (a + b) / 2
        start = -55
        for low, high in sorted(
            (y - d / 2, y + d / 2) for cx, y, w, d in slots if abs(cx - x) < w / 2
        ):
            if start < low:
                plate.append(B(stock, b - a, low - start, depth, x, (low + start) / 2, 10))
            start = max(start, high)
        if start < 55:
            plate.append(B(stock, b - a, 55 - start, depth, x, (55 + start) / 2, 10))
    add(
        name,
        0,
        "align insert remove",
        B(iron, 228, 130, 10, 39),
        *plate,
        B(rubber, 74, 97, 5, 111, 0, 10, "top"),
        *feet(steel, 128, 102, 2, 6, 10 + depth),
    )


socket("mortise_block", wood, 67, (0, 0, 28, 28))
socket("punch_die", steel, 35, (0, 0, 18, 18))
socket("tee_socket", blue, 56, (0, 0, 25, 21))
socket("cruciform_die", brass, 40, (0, 0, 53, 19), (0, 0, 19, 53))
socket("offset_socket", green, 51, (0, -5, 37, 20), (10, 10, 16, 19))
socket("fork_receiver", teal, 52, (-21, 0, 16, 19), (21, 0, 16, 19))
socket("bridge_jig", wood, 30, (-35.5, 0, 25, 27), (35.5, 0, 25, 27))
socket(
    "cuvette_stand",
    white,
    25,
    *[(i * 30, j * 32, 22, 22) for i in range(-1, 2) for j in range(-1, 2)],
)

add = register(DESIGNS, "assembly", "workholding")
add(
    "parallel_gripper",
    0,
    "grip release",
    B(iron, 163, 66, 32),
    B(steel, 159, 42, 6, 0, 0, 32),
    *[
        slide(
            name,
            (-sign, 0, 0),
            44,
            132,
            B(rubber, 6, 39, 47, sign * 48, 0, 62),
            B(steel, 13, 43, 74, sign * 57.5, 0, 38),
            B(blue, 30, 49, 21, sign * 60, 0, 38),
            *row(2, 22, B(iron, 8, 3, 8, sign * 61, -25, 44)),
        )
        for name, sign in (("left", -1), ("right", 1))
    ],
    behavior="paired",
)
add(
    "pcb_holder",
    0,
    "align clamp",
    B(iron, 232, 147, 12),
    *row(2, 107, B(steel, 225, 16, 9, 0, 0, 12), "y"),
    *[
        slide(
            name,
            (-sign, 0, 0),
            72,
            174,
            B(teal, 20, 132, 35, sign * 93, 0, 21),
            B(iron, 13, 115, 6, sign * 76.5, 0, 39),
            *row(2, 111, B(brass, 12, 12, 9, sign * 93, 0, 56), "y"),
        )
        for name, sign in (("left", -1), ("right", 1))
    ],
    behavior="paired",
)
add(
    "centering_jig",
    0,
    "center clamp",
    B(blue, 184, 232, 13),
    B(steel, 128, 227, 7, 0, 0, 13),
    *[
        slide(
            name,
            (0, -sign, 0),
            62,
            213,
            B(orange, 138, 22, 32, 0, sign * 91, 20),
            *row(2, 98, B(rubber, 17, 16, 32, 0, sign * 72, 20)),
            B(iron, 51, 12, 21, 0, sign * 108, 20),
        )
        for name, sign in (("front", -1), ("back", 1))
    ],
    behavior="paired",
)
add(
    "expanding_mandrel",
    0,
    "expand grip",
    B(steel, 118, 111, 24),
    B(iron, 102, 65, 12, 0, 0, 24),
    *[
        slide(
            name,
            (sign, 0, 0),
            26,
            86,
            B(brass, 11, 20, 58, sign * 6, 0, 36),
            B(rubber, 3, 20, 47, sign * 13, 0, 42),
            B(steel, 21, 37, 11, sign * 11, 0, 36),
        )
        for name, sign in (("left", -1), ("right", 1))
    ],
    behavior="paired",
)

add = register(DESIGNS, "workshop", "presses")
add(
    "bench_vise",
    0,
    "clamp release",
    B(iron, 254, 153, 29),
    B(blue, 217, 78, 48, 0, 0, 29),
    B(blue, 45, 116, 77, -86, 0, 77),
    B(steel, 9, 128, 37, -59, 0, 117),
    slide(
        "jaw",
        (-1, 0, 0),
        114,
        1270,
        B(blue, 45, 116, 77, 91, 0, 77),
        B(steel, 9, 128, 37, 64, 0, 117),
        rod(steel, "x", 48, 22, 137.5, 0, 93),
        rod(iron, "y", 143, 12, 155, 0, 98),
        *row(2, 141, B(rubber, 20, 19, 21, 155, 0, 94), "y"),
    ),
)
add(
    "arbor_press",
    0,
    "press release",
    B(iron, 167, 243, 32),
    B(steel, 137, 134, 13, 0, -41, 32),
    B(green, 81, 61, 329, 0, 83, 32),
    B(green, 84, 101, 63, 0, 48.5, 298),
    *rim(green, 84, 84, 63, 21, y=-44, z=298),
    slide(
        "ram",
        (0, 0, -1),
        127,
        990,
        B(orange, 108, 77, 27, 0, -44, 173),
        rod(steel, "z", 251, 37, 0, -44, 200),
        rod(iron, "z", 12, 39, 0, -44, 451),
        resistance=10.5,
    ),
)
add(
    "book_press",
    0,
    "press flatten",
    B(wood, 457, 352, 62),
    *row(2, 409, B(iron, 26, 303, 276, 0, 0, 62)),
    *row(2, 261, B(iron, 201, 86, 43, 0, 0, 338)),
    *row(2, 73, B(iron, 60, 13, 43, 0, 0, 338), "y"),
    slide(
        "platen",
        (0, 0, -1),
        161,
        1750,
        B(wood, 373, 320, 47, 0, 0, 224),
        rod(steel, "z", 285, 53, 0, 0, 271),
        rod(wood, "x", 341, 31, 0, 0, 553),
        resistance=18.5,
    ),
)
add(
    "edge_clamp",
    0,
    "clamp release",
    B(steel, 234, 162, 24),
    B(iron, 32, 151, 84, -101, 0, 24),
    B(iron, 39, 151, 84, 97, 0, 24),
    B(rubber, 9, 140, 46, -80.5, 0, 62),
    slide(
        "shoe",
        (-1, 0, 0),
        125,
        281,
        B(orange, 19, 87, 78, 65, 0, 24),
        B(rubber, 6, 87, 53, 52.5, 0, 48),
    ),
)
add(
    "corner_clamp",
    0,
    "align clamp",
    B(iron, 185, 182, 19),
    B(blue, 17, 182, 44, -84, 0, 19),
    B(blue, 168, 17, 44, 8.5, 82.5, 19),
    slide(
        "shoe",
        (-1, 1, 0),
        149,
        324,
        B(orange, 44, 44, 46, 60, -60, 19),
        B(rubber, 5, 44, 34, 35.5, -60, 25),
        B(rubber, 44, 5, 34, 60, -35.5, 25),
    ),
)
add(
    "hold_down",
    0,
    "clamp release",
    B(iron, 155, 221, 18),
    B(steel, 49, 41, 165, 0, 82, 18),
    slide(
        "arm",
        (0, 0, -1),
        84,
        370,
        B(red, 54, 169, 32, 0, -23, 123),
        B(steel, 29, 29, 13, 0, -76, 110),
        B(rubber, 42, 42, 8, 0, -76, 102),
        resistance=4,
    ),
)


add = register(DESIGNS, "electronics", "switches")
add(
    "doorbell_button",
    0,
    "press signal",
    B(white, 82, 36, 125),
    B(iron, 59, 4, 68, 0, -20, 24),
    B(glass, 38, 4, 9, 0, -20, 103),
    slide("control", (0, 1, 0), 7, 32, B(teal, 39, 11, 42, 0, -34.5, 37)),
    behavior="signal",
)
add(
    "emergency_stop",
    0,
    "press signal",
    B(iron, 131, 124, 61),
    B(yellow, 107, 103, 13, 0, 0, 61),
    slide(
        "control",
        (0, 0, -1),
        13,
        99,
        rod(red, "z", 26, 73, 0, 0, 91),
        rod(iron, "z", 4, 44, 0, 0, 87),
    ),
    behavior="signal",
)
add(
    "footswitch",
    0,
    "press signal",
    B(rubber, 123, 219, 14),
    B(steel, 118, 204, 12, 0, 0, 14),
    *row(2, 108, B(iron, 10, 58, 58, 0, 71, 26)),
    hinge(
        "control",
        (1, 0, 0),
        (0, 78, 67),
        0.18,
        224,
        B(blue, 95, 195, 14, 0, -6, 60),
        *row(7, 17, B(rubber, 87, 8, 5, 0, -30, 74), "y"),
    ),
    behavior="signal",
)
add(
    "limit_switch",
    0,
    "press signal",
    B(orange, 54, 79, 36),
    *row(2, 36, B(steel, 8, 8, 4, 0, -29, 36)),
    B(steel, 37, 14, 14, 0, 29, 36),
    hinge(
        "control",
        (1, 0, 0),
        (0, 29, 54),
        0.14,
        13,
        B(iron, 26, 13, 12, 0, -48, 51),
        B(steel, 17, 85, 4, 0, -10, 52),
    ),
    behavior="signal",
)
add(
    "paddle_switch",
    0,
    "tilt signal",
    B(white, 88, 25, 133),
    B(iron, 62, 8, 94, 0, -16, 21),
    hinge(
        "control",
        (-1, 0, 0),
        (0, -32, 67),
        0.14,
        45,
        B(green, 27, 2, 6, 0, -38, 90),
        B(white, 54, 10, 84, 0, -32, 25),
    ),
    behavior="signal",
)
add(
    "toggle_lever",
    0,
    "tilt signal",
    B(iron, 82, 73, 39),
    B(steel, 51, 42, 9, 0, 0, 39),
    *row(2, 29, B(iron, 7, 23, 22, 0, 0, 48)),
    hinge(
        "control",
        (1, 0, 0),
        (0, 0, 62),
        0.79,
        37,
        B(red, 19, 19, 32, 0, 0, 97),
        B(steel, 11, 11, 40, 0, 0, 57),
    ),
    behavior="signal",
)
add(
    "pressure_mat",
    0,
    "press signal",
    B(rubber, 411, 318, 12),
    *rim(yellow, 411, 318, 10, 9, z=12),
    slide(
        "control",
        (0, 0, -1),
        6,
        460,
        B(iron, 386, 294, 12, 0, 0, 18),
        *row(12, 23, B(rubber, 361, 9, 3, 0, 0, 30), "y"),
    ),
    behavior="signal",
)
add(
    "pull_station",
    0,
    "pull signal",
    B(red, 134, 53, 166),
    B(iron, 115, 8, 92, 0, -30, 34),
    B(white, 95, 5, 18, 0, -29, 139),
    slide(
        "control",
        (0, 0, -1),
        44,
        101,
        B(white, 91, 19, 22, 0, -66.5, 92),
        *row(2, 71, B(white, 18, 23, 22, 0, -45.5, 92)),
    ),
    behavior="signal",
)

add = register(DESIGNS, "healthcare", "accessibility")
add(
    "nurse_call",
    0,
    "press signal",
    B(white, 131, 175, 32),
    B(blue, 111, 65, 8, 0, 40, 32),
    *row(5, 16, B(iron, 8, 43, 3, 0, 41, 40)),
    slide(
        "control",
        (0, 0, -1),
        6,
        47,
        B(red, 65, 65, 11, 0, -36, 38),
        B(white, 41, 12, 3, 0, -36, 49),
        B(white, 12, 41, 3, 0, -36, 49),
    ),
    behavior="signal",
)
add(
    "elbow_pad",
    0,
    "press signal",
    B(steel, 122, 26, 261),
    B(blue, 115, 9, 241, 0, -17, 10),
    slide(
        "control",
        (0, 1, 0),
        9,
        150,
        B(white, 92, 19, 210, 0, -40, 25),
        *row(3, 21, B(teal, 65, 4, 8, 0, -51, 130), "z"),
    ),
    behavior="signal",
)

add = register(DESIGNS, "plumbing", "flow_controls")
add(
    "lever_faucet",
    0,
    "turn meter",
    B(steel, 94, 93, 16),
    rod(steel, "z", 253, 52, 0, 0, 16),
    rod(steel, "y", 181, 42, 0, -104, 202),
    B(iron, 36, 36, 17, 0, -176, 185),
    hinge(
        "valve",
        (0, 0, 1),
        (0, 0, 269),
        1.57,
        141,
        B(steel, 29, 128, 14, 0, -40, 284),
        B(steel, 52, 53, 15, 0, 0, 269),
        B(blue, 18, 9, 3, 0, -93, 298),
    ),
    behavior="water",
)
add(
    "garden_spigot",
    0,
    "turn meter",
    B(brass, 125, 42, 197, 0, 0),
    B(brass, 46, 116, 45, 0, -64, 133),
    B(brass, 45, 44, 61, 0, -102, 72),
    *row(3, 11, B(steel, 50, 50, 6, 0, -102, 89), "z"),
    B(brass, 23, 23, 31, 0, -71, 178),
    hinge(
        "valve",
        (0, 0, 1),
        (0, -71, 209),
        3.14,
        110,
        B(red, 17, 21, 16, 50, -71, 209),
        B(red, 117, 19, 14, 0, -71, 209),
        B(red, 19, 88, 14, 0, -71, 209),
        B(steel, 22, 22, 9, 0, -71, 223),
    ),
    behavior="water",
)
add(
    "ball_valve",
    0,
    "turn meter",
    *row(2, 157, B(iron, 37, 89, 73)),
    rod(brass, "x", 274, 48, 0, 0, 55),
    *row(2, 222, rod(steel, "x", 15, 66, 0, 0, 46)),
    rod(brass, "z", 76, 81, 0, 0, 44),
    rod(steel, "z", 31, 24, 0, 0, 120),
    hinge(
        "valve",
        (0, 0, 1),
        (0, 0, 151),
        1.571,
        157,
        B(blue, 102, 31, 19, 94, 0, 151),
        B(steel, 65, 21, 13, 12, 0, 154),
        B(brass, 23, 23, 9, 0, 0, 167),
    ),
    behavior="water",
)
add(
    "gate_valve",
    0,
    "lift meter",
    B(iron, 258, 114, 22),
    *row(2, 167, B(steel, 31, 74, 39, 0, 0, 22)),
    rod(steel, "x", 247, 67, 0, 0, 61),
    B(green, 103, 98, 118, 0, 0, 38),
    slide(
        "valve", (0, 0, 1), 58, 394, B(red, 153, 32, 23, 0, 0, 224), B(steel, 28, 28, 68, 0, 0, 156)
    ),
    behavior="water",
)
add(
    "drinking_fountain",
    0,
    "press meter",
    B(steel, 431, 394, 738),
    B(steel, 512, 463, 46, 0, 0, 738),
    *rim(steel, 512, 463, 52, 29, z=784),
    B(steel, 47, 68, 117, 163, 59, 784),
    B(steel, 95, 53, 38, 126, 54, 880),
    slide("valve", (0, 1, 0), 14, 188, B(iron, 297, 35, 46, 0, -229, 608)),
    behavior="spring_water",
)
add(
    "soap_pump",
    0,
    "press meter",
    B(teal, 111, 96, 153),
    B(steel, 58, 54, 21, 0, 0, 153),
    slide(
        "valve",
        (0, 0, -1),
        19,
        66,
        B(white, 42, 55, 24, 0, 0, 212),
        B(white, 24, 106, 14, 0, -52, 219),
        rod(steel, "z", 19, 21, 0, 0, 193),
    ),
    behavior="spring_water",
)


add = register(DESIGNS, "entryway", "access")
add(
    "safety_gate",
    0,
    "release swing",
    *row(2, 836, B(iron, 68, 111, 826)),
    B(iron, 818, 50, 13),
    *row(2, 622, rod(steel, "z", 63, 21, -391, 0, 394), "z"),
    *row(2, 630, B(steel, 22, 73, 51, 391, 0, 399), "z"),
    slide("release", (0, 0, -1), 16, 85, B(red, 52, 56, 26, 417, 0, 842)),
    hinge(
        "door",
        (0, 0, -1),
        (-382, -17, 0),
        1.46,
        1820,
        B(orange, 45, 68, 108, 349, 0, 617),
        *row(2, 672, B(white, 755, 34, 54, 0, 0, 409), "z"),
        *row(9, 88, B(white, 25, 28, 618, 0, 0, 127)),
    ),
    behavior="latched",
)
add(
    "pet_flap",
    0,
    "swing",
    *row(2, 320, B(white, 44, 81, 427)),
    B(white, 364, 81, 62, 0, 0, 427),
    B(white, 364, 81, 33),
    hinge(
        "flap",
        (-1, 0, 0),
        (0, 0, 419),
        1.45,
        397,
        B(rubber, 272, 28, 27, 0, 0, 41),
        B(glass, 272, 13, 353, 0, 0, 68),
    ),
)
add(
    "swing_barrier",
    0,
    "lift",
    B(iron, 329, 354, 894),
    B(orange, 336, 361, 122, 0, 0, 717),
    B(steel, 64, 103, 89, 0, -228, 771),
    hinge(
        "boom",
        (0, -1, 0),
        (0, -315, 811),
        1.5,
        1040,
        B(red, 131, 73, 81, 1161, -315, 771),
        B(white, 1294, 62, 73, 449, -315, 775),
        *row(4, 231, B(red, 92, 64, 75, 541, -315, 774)),
    ),
)
add(
    "pocket_door",
    0,
    "slide",
    B(wood, 1208, 196, 41),
    B(wood, 586, 151, 1901, 304, 18, 41),
    B(wood, 1208, 196, 61, 0, 0, 1942),
    slide(
        "panel",
        (1, 0, 0),
        550,
        2700,
        B(brass, 31, 26, 167, -531, -116, 901),
        B(wood, 579, 37, 1884, -299, -85, 49),
        B(glass, 421, 7, 1221, -299, -106, 561),
    ),
)
add(
    "saloon_doors",
    0,
    "swing",
    *row(2, 947, B(wood, 83, 119, 1476)),
    B(wood, 924, 99, 15),
    *[rod(brass, "z", 93, 24, x, 0, z) for x in (-442, 442) for z in (577, 1058)],
    hinge(
        "left",
        (0, 0, -1),
        (-423, -18, 0),
        1.36,
        1310,
        B(brass, 47, 14, 98, -57, -25, 838),
        B(wood, 412, 35, 732, -217, 0, 501),
        *row(5, 62, B(iron, 41, 6, 403, -217, -18, 675)),
    ),
    hinge(
        "right",
        (0, 0, 1),
        (423, -18, 0),
        1.36,
        1310,
        B(brass, 47, 14, 98, 57, -25, 838),
        B(wood, 412, 35, 732, 217, 0, 501),
        *row(5, 62, B(iron, 41, 6, 403, 217, -18, 675)),
    ),
)

add = register(DESIGNS, "building", "windows")
add(
    "sash_window",
    0,
    "lift",
    *row(2, 806, B(wood, 65, 163, 1287)),
    *row(2, 1242, B(wood, 745, 163, 45, 0, 0, 621), "z"),
    B(glass, 744, 37, 613, 0, 32, 629),
    slide(
        "sash",
        (0, 0, 1),
        461,
        1750,
        B(brass, 151, 32, 24, 0, -80, 75),
        B(white, 738, 45, 54, 0, -42, 45),
        B(glass, 738, 34, 479, 0, -42, 99),
        B(white, 738, 45, 54, 0, -42, 578),
    ),
)
add(
    "awning_window",
    0,
    "tilt",
    *row(2, 913, B(white, 74, 143, 726)),
    *row(2, 673, B(white, 840, 143, 53, 0, 0, 336.5), "z"),
    hinge(
        "sash",
        (-1, 0, 0),
        (0, -68, 653),
        0.78,
        2100,
        B(steel, 163, 26, 31, 0, -81, 79),
        B(white, 825, 49, 51, 0, -44, 65),
        B(glass, 825, 33, 482, 0, -44, 116),
        B(white, 825, 49, 51, 0, -44, 598),
        resistance=0.6,
    ),
)
add(
    "casement_window",
    0,
    "swing",
    *row(2, 668, B(wood, 62, 112, 912)),
    *row(2, 858, B(wood, 610, 112, 54, 0, 0, 429), "z"),
    hinge(
        "sash",
        (0, 0, -1),
        (-292, -46, 0),
        1.32,
        1650,
        B(brass, 26, 39, 141, 259, -64, 376),
        *row(2, 529, B(wood, 55, 42, 781, 0, -25, 64)),
        B(glass, 474, 19, 781, 0, -25, 64),
        *row(2, 258, B(wood, 474, 28, 29, 0, -25, 444), "z"),
    ),
)
add(
    "sliding_screen",
    0,
    "slide",
    *row(2, 1190, B(iron, 42, 115, 982)),
    *row(2, 931, B(iron, 1149, 115, 51, 0, 0, 465.5), "z"),
    B(glass, 559, 31, 880, -287, 29, 51),
    slide(
        "screen",
        (-1, 0, 0),
        545,
        910,
        B(white, 35, 34, 136, 519, -64, 413),
        *row(2, 505, B(steel, 43, 37, 870, 286, -29, 55)),
        B(glass, 462, 23, 870, 286, -29, 55),
    ),
)

add = register(DESIGNS, "warehouse", "lifting")
add(
    "forklift_mast",
    0,
    "lift support",
    B(iron, 812, 442, 63),
    *row(2, 526, B(iron, 61, 80, 1498, 0, 113, 63)),
    B(steel, 591, 85, 44, 0, 113, 1561),
    slide(
        "carriage",
        (0, 0, 1),
        429,
        1880,
        B(yellow, 665, 42, 208, 0, 50, 65),
        *row(2, 419, B(iron, 86, 734, 31, 0, -338, 65)),
        *row(2, 419, B(iron, 86, 42, 315, 0, 8, 96)),
    ),
)
add(
    "lift_table",
    0,
    "lift support",
    B(iron, 573, 411, 69),
    *row(2, 384, B(blue, 82, 171, 195, 0, 0, 69)),
    slide(
        "deck",
        (0, 0, 1),
        196,
        1860,
        B(steel, 595, 439, 41, 0, 0, 264),
        *rim(yellow, 595, 439, 19, 14, z=305),
    ),
)
add(
    "loading_ramp",
    0,
    "tilt support",
    B(iron, 784, 348, 208),
    *row(2, 724, B(steel, 46, 82, 78, 0, -192, 148)),
    hinge(
        "deck",
        (1, 0, 0),
        (0, -195, 192),
        0.24,
        2030,
        B(yellow, 667, 72, 28, 0, -868, 178),
        B(steel, 667, 645, 28, 0, -510, 178),
        *row(7, 81, B(iron, 638, 13, 5, 0, -504, 206), "y"),
        resistance=8,
    ),
)
add(
    "sorting_pusher",
    0,
    "push sort",
    B(steel, 674, 379, 43),
    *row(2, 352, B(iron, 661, 24, 56, 0, 0, 43), "y"),
    B(blue, 88, 304, 174, -286, 0, 43),
    slide(
        "pusher",
        (1, 0, 0),
        388,
        733,
        B(orange, 29, 259, 112, -215, 0, 48),
        B(rubber, 8, 242, 96, -196.5, 0, 56),
    ),
)
add(
    "pallet_stop",
    0,
    "lift block",
    B(iron, 324, 146, 39),
    *row(2, 265, B(steel, 49, 92, 178, 0, 0, 39)),
    slide(
        "stop",
        (0, 0, 1),
        76,
        588,
        B(yellow, 213, 64, 92, 0, 0, 39),
        *row(3, 67, B(iron, 27, 66, 89, 0, 0, 40)),
    ),
)


# A fixed release on the right jamb unlocks a separate swinging door.
add = register(DESIGNS, "storage", "latching")


def enclosure(name, w, d, h, stock, door, grams, *inside):
    x = w / 2
    y = -d / 2
    add(
        name,
        0,
        "press release swing store",
        *row(2, h - 18, B(stock, w, d, 18, 0, 0, (h - 18) / 2), "z"),
        B(stock, 18, d, h - 36, 18 / 2 - x, 0, 18),
        B(stock, 59, d, h - 36, x - 29.5, 0, 18),
        B(stock, w - 77, 18, h - 36, -20.5, -y - 9, 18),
        *inside,
        slide("release", (0, 1, 0), 9, 42, B(orange, 35, 24, 31, x - 30, y - 21, h / 2 - 15.5)),
        hinge(
            "door",
            (0, 0, -1),
            (-x + 22, y - 25, 0),
            1.46,
            grams,
            B(steel, 19, 23, 103, x - 109, y - 66, h / 2 - 51.5),
            *row(2, 83, B(steel, 19, 30, 16, x - 109, y - 40, h / 2 - 8), "z"),
            B(door, w - 86, 25, h - 44, -21, y - 12.5, 22),
        ),
        behavior="latched",
    )


enclosure(
    "key_safe",
    319,
    165,
    378,
    iron,
    steel,
    830,
    *row(2, 145, B(iron, 225, 26, 25, -21, 52, 175), "z"),
    *[B(brass, 9, 37, 27, x, 27, z) for x in range(-110, 91, 43) for z in (107, 252)],
)
enclosure(
    "medicine_lockbox",
    454,
    233,
    552,
    white,
    glass,
    1280,
    *row(2, 153, B(steel, 377, 192, 15, -20.5, 0, 253), "z"),
    *row(2, 153, B(white, 377, 11, 26, -20.5, -91, 268), "z"),
)
enclosure(
    "parcel_safe", 563, 496, 719, blue, blue, 1910, *row(5, 64, B(rubber, 27, 413, 12, -20, 0, 18))
)
enclosure(
    "network_cabinet",
    572,
    431,
    642,
    iron,
    glass,
    1530,
    *row(2, 438, B(steel, 32, 36, 606, -20.5, -136, 18)),
    *row(3, 96, B(iron, 495, 276, 36, -20, 31, 236), "z"),
    *[B(green, 16, 8, 9, x, -110, z) for x in (-165, -131, -97) for z in (153, 249, 345)],
)
enclosure(
    "tool_locker",
    661,
    464,
    1239,
    teal,
    iron,
    2750,
    *row(3, 266, B(steel, 584, 403, 27, -20.5, 0, 563), "z"),
    *row(4, 135, B(steel, 23, 296, 244, -20.5, 52, 18)),
)

add = register(DESIGNS, "retail", "checkout")
add(
    "locking_till",
    0,
    "press release pull sort",
    B(iron, 416, 427, 14),
    *row(2, 400, B(iron, 16, 427, 92, 0, 0, 14)),
    B(iron, 384, 22, 92, 0, 202.5, 14),
    B(steel, 416, 427, 32, 0, 0, 106),
    slide("release", (0, 1, 0), 6, 36, B(green, 45, 13, 16, 137, -226, 114)),
    slide(
        "door",
        (0, -1, 0),
        288,
        1180,
        B(iron, 147, 24, 23, 0, -220, 47),
        B(steel, 376, 398, 11, 0, -9, 15),
        *rim(iron, 376, 398, 67, 12, y=-9, z=26),
        *row(4, 71, B(iron, 6, 371, 47, 0, -9, 26)),
        B(iron, 351, 7, 47, 0, -73, 26),
    ),
    behavior="latched",
)
add(
    "checkout_lane",
    0,
    "separate slide",
    B(iron, 832, 443, 58),
    B(rubber, 804, 398, 9, 0, 0, 58),
    *row(2, 432, B(steel, 832, 11, 43, 0, 0, 58), "y"),
    slide(
        "divider",
        (1, 0, 0),
        632,
        335,
        B(yellow, 29, 401, 52, -353, 0, 67),
        B(iron, 30, 314, 24, -353, 0, 87),
    ),
)
add(
    "bagging_station",
    0,
    "hang spread",
    B(steel, 543, 412, 31),
    B(iron, 413, 50, 439, 0, 162, 31),
    *[
        slide(
            name,
            (sign, 0, 0),
            117,
            269,
            B(teal, 26, 308, 27, sign * 66, -17, 385),
            B(steel, 26, 22, 64, sign * 66, -160, 412),
        )
        for name, sign in (("left", -1), ("right", 1))
    ],
    behavior="paired",
)


add = register(DESIGNS, "workshop", "rotary_stages")
add(
    "indexing_table",
    0,
    "turn support",
    B(iron, 318, 287, 39),
    rod(steel, "z", 24, 143, 0, 0, 39),
    hinge(
        "stage",
        (0, 0, 1),
        (0, 0, 63),
        6.283185307179586,
        1690,
        rod(orange, "z", 41, 24, 112, 0, 87),
        rod(steel, "z", 24, 274, 0, 0, 63),
        *row(3, 48, B(iron, 151, 7, 2, 0, 0, 87), "y"),
    ),
)
add(
    "pottery_wheel",
    0,
    "turn support",
    B(green, 432, 381, 151),
    rod(iron, "z", 44, 183, 0, 0, 151),
    hinge(
        "wheel",
        (0, 0, 1),
        (0, 0, 195),
        6.283185307179586,
        1850,
        rod(steel, "z", 7, 12, 125, 0, 217),
        rod(steel, "z", 22, 336, 0, 0, 195),
        rod(steel, "z", 7, 12, -125, 0, 217),
    ),
)

add = register(DESIGNS, "warehouse", "routing")
add(
    "diverter_gate",
    0,
    "swing sort",
    B(rubber, 682, 572, 24),
    *row(2, 664, B(steel, 18, 572, 53, 0, 0, 24)),
    rod(steel, "z", 135, 38, 0, 124, 24),
    hinge(
        "guide",
        (0, 0, 1),
        (0, 124, 159),
        0.83,
        924,
        B(orange, 26, 44, 101, 0, -165, 35),
        B(yellow, 23, 228, 101, 0, -29, 35),
        rod(iron, "z", 21, 71, 0, 124, 159),
        B(iron, 20, 307, 21, 0, -17, 159),
        B(iron, 19, 31, 23, 0, -164, 136),
    ),
)
add(
    "carousel_shelf",
    0,
    "turn sort",
    rod(iron, "z", 58, 418),
    rod(steel, "z", 31, 151, 0, 0, 58),
    hinge(
        "rack",
        (0, 0, 1),
        (0, 0, 89),
        6.283185307179586,
        2190,
        rod(red, "z", 74, 23, 195, 0, 116),
        *row(2, 264, rod(wood, "z", 27, 461, 0, 0, 221), "z"),
        rod(steel, "z", 237, 53, 0, 0, 116),
        *row(2, 252, B(iron, 16, 245, 237, 0, 0, 116), "y"),
    ),
)

add = register(DESIGNS, "entryway", "locks")
add(
    "slide_bolt",
    0,
    "slide lock",
    B(steel, 224, 36, 86),
    *row(2, 137, B(iron, 27, 39, 77, 0, -34, 4)),
    slide(
        "bolt",
        (1, 0, 0),
        48,
        199,
        rod(brass, "y", 59, 21, -27, -98, 32),
        rod(steel, "x", 154, 26, -41, -67, 29.5),
    ),
)
add(
    "turn_latch",
    0,
    "turn lock",
    B(wood, 229, 51, 181),
    rod(iron, "y", 19, 51, 0, -35, 93),
    hinge(
        "catch",
        (0, -1, 0),
        (0, -51, 93),
        1.57,
        268,
        rod(brass, "y", 31, 23, 78, -75, 82),
        B(brass, 111, 15, 27, 39, -52, 79.5),
        rod(steel, "y", 9, 13, 0, -64, 87),
    ),
)
add(
    "door_knocker",
    0,
    "lift strike",
    B(wood, 201, 46, 341),
    rod(brass, "y", 17, 67, 0, -31.5, 267),
    rod(brass, "y", 22, 55, 0, -34, 73),
    hinge(
        "knocker",
        (-1, 0, 0),
        (0, -63, 267),
        1.16,
        409,
        rod(brass, "x", 124, 32, 0, -63, 57),
        *row(2, 93, rod(brass, "z", 188, 19, 0, -63, 79)),
        rod(brass, "x", 123, 31, 0, -63, 252),
    ),
)

add = register(DESIGNS, "studio", "controls")
add(
    "talkback_key",
    0,
    "press signal",
    B(iron, 128, 113, 27),
    *row(5, 18, B(steel, 7, 27, 3, 0, 31, 27)),
    hinge(
        "control",
        (1, 0, 0),
        (0, 3, 49),
        0.25,
        87,
        B(green, 78, 21, 14, 0, -43, 42),
        B(iron, 24, 43, 9, 0, -14, 45),
    ),
    behavior="signal",
)
add(
    "shutter_release",
    0,
    "press signal",
    B(iron, 64, 104, 36),
    B(rubber, 61, 51, 7, 0, -24, 36),
    rod(steel, "z", 8, 39, 0, 23, 36),
    slide(
        "control",
        (0, 0, -1),
        5,
        19,
        rod(iron, "z", 12, 31, 0, 23, 49),
        rod(red, "z", 2, 13, 0, 23, 61),
    ),
    behavior="signal",
)
