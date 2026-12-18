"""Tool exchange, handling and dimensional inspection equipment, in mm."""

from dataclasses import replace
from math import cos, degrees, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel, turned
from .robots.coupling import carbon
from .robots.hardware import amber, coral, cyan, cylinder, pin, shell, slate, turquoise, visor

SLAB = 820
STAND = 132
RAIL = 902
NEST = 30
_stone = c.Stock("stone", Finish((72, 81, 84), 0.5, pattern="stone"), 0.64)
_ink = c.Stock("steel", Finish((31, 65, 82), 0.36, 0.2), 0.48)
_sand = c.Stock("steel", Finish((224, 221, 207), 0.41, 0.21), 0.41)
_bronze = c.Stock("steel", Finish((202, 131, 50), 0.31, 0.65), 0.45)


def _island():
    # Vibration isolators under each corner carry a single granite slab.
    for x in (-740, 740):
        for y in (-432, 432):
            yield rod(c.rubber, "z", 24, 137, x, y)
            yield rod(c.steel, "z", 58, 65, x, y, 24)
            yield panel(_ink, 135, 135, 591, x, y, 363.5, 14)
            yield rod(slate, "z", 27, 173, x, y, 659)
            yield rod(c.rubber, "z", 35, 149, x, y, 686)
            yield rod(c.steel, "z", 17, 166, x, y, 721)
        yield B(_ink, 122, 853, 111, x, 0, 519)
        yield B(_sand, 119, 810, 67, x, 0, 153)
        yield panel(_sand, 117, 68, 360, x, -480, 357, 8)
        yield from row(3, 31, rod(c.iron, "y", 10, 14, x, -516, 431))
    for y in (-420, 420):
        yield B(_ink, 1380, 90, 97, 0, y, 552)
        yield B(_sand, 1400, 84, 79, 0, y, 139)
    yield B(_sand, 1370, 824, 35, z=195)
    yield panel(_sand, 1040, 168, 143, 0, -410, 577.5, 7)
    for x in (-256, 256):
        yield panel(slate, 500, 22, 121, x, -501, 578, 7)
        yield panel(c.steel, 231, 24, 18, x, -519, 597, 7)
        yield B(turquoise, 105, 3, 20, x, -513, 541)
    yield B(_stone, 1800, 1100, 82, z=738, name="top")
    yield B(amber, 180, 2, 26, 0, -551, 765)
    yield from row(7, 20, B(_ink, 11, 1, 14, 0, -552.5, 771))


def _tool_bench():
    for x in (-842, 842):
        yield B(_ink, 74, 443, 57, x, 0, 21)
        for y in (-178, 178):
            yield rod(c.rubber, "z", 21, 71, x, y)
            yield B(_ink, 58, 58, 760, x, y, 78)
        yield panel(_sand, 40, 326, 703, x, 0, 446.5, 9)
    yield B(_ink, 1700, 64, 85, 0, 177, 287)
    yield B(_sand, 1658, 398, 24, z=136)
    yield B(slate, 1828, 458, 73, z=781)
    yield B(_sand, 1872, 480, 48, z=854, name="top")
    for x in range(-750, 751, 300):
        yield panel(visor, 255, 8, 49, x, -230, 818, 3)
        yield B(turquoise, 64, 2, 18, x, -235, 809)
        yield rod(cyan, "y", 4, 10, x + 95, -235, 813)


def _stand():
    yield panel(slate, 162, 144, 20, 0, 0, 10, 8)
    yield from row(2, 125, rod(c.steel, "z", 5, 9, 0, -48, 20))
    yield turned(_sand, 0, 0, 20, ((0, 0), (62, 0), (62, 7), (51, 15), (33, 74), (33, 90), (0, 90)))
    yield rod(_ink, "z", 12, 92, z=110)
    yield rod(cyan, "z", 3, 94, z=118)
    yield cylinder("top", c.steel, "z", 10, 82, z=122)
    yield panel(amber, 24, 5, 9, 0, -46, 116, 2)


def _nest():
    yield panel(_ink, 154, 122, 16, 0, 0, 8, 4)
    yield B(c.steel, 98, 94, 8, z=16)
    yield B(_sand, 72, 65, 6, z=24, name="top")
    for sign in (-1, 1):
        yield B(turquoise, 46, 7, 13, 0, sign * 25, 30)
        yield from row(2, 82, rod(c.iron, "z", 5, 10, sign * 62, 0, 16), "y")


def _coupon():
    yield B(_bronze, 32, 38, 42, z=5, name="grip")
    for z in (0, 47):
        yield B(c.steel, 32, 40, 4.8 if z else 5, z=z)
    yield B(_ink, 19, 1, 25, 0, -19.2, 14)
    yield from row(4, 3.6, B(c.white, 1.8, 0.5, 14, 0, -19.75, 20))
    yield from row(2, 16, rod(_ink, "z", 1, 6, 0, 0, 51), "y")


def _transducer():
    yield turned(
        c.steel,
        0,
        0,
        0,
        (
            (0, 0),
            (27, 0),
            (30, 2),
            (30, 5),
            (27, 7),
            (27, 9),
            (32, 10),
            (32, 44),
            (30, 47),
            (17, 47),
            (15, 51),
            (0, 51),
        ),
        "body",
    )
    yield rod(_ink, "z", 3, 61, z=5)
    yield rod(_bronze, "z", 4, 31, z=50)
    yield cylinder("plunger", c.steel, "z", 6, 21, z=54)
    for i in range(6):
        a = i * pi / 3
        yield rod(slate, "z", 1, 5, 23 * cos(a), 23 * sin(a), 46.5)


def _plate():
    yield panel(turquoise, 192, 172, 9.95, 0, 0, 4.975, 2, "panel")
    for x in (-88, 88):
        yield from row(2, 155, rod(slate, "z", 1, 7, x, 0, 9), "y")
    yield B(c.steel, 38, 1, 6, 0, -85.5, 2)
    for x in (-63, 63):
        for y in (-54, 54):
            yield turned(shell, x, y, 9.8, ((23, 0), (25, 0), (25, 0.2), (23, 0.2), (23, 0)))
            yield B(shell, 15, 1.3, 0.2, x, y, 9.8)
            yield B(shell, 1.3, 15, 0.2, x, y, 9.8)
    yield from row(7, 5, B(_ink, 1.4, 7, 0.2, 0, 0, 9.8))


def _pendant():
    yield panel(_ink, 144, 215, 38, 0, 0, 21, 16)
    yield panel(slate, 138, 210, 21, 0, 0, 36.5, 10)
    yield panel(visor, 117, 90, 6, 0, 37, 47, 2, "screen")
    yield B(cyan, 59, 4, 1, -18, 70, 50)
    for i, w in enumerate((64, 42, 75, 53)):
        yield B(c.white, w, 3, 1, w / 2 - 48, 54 - i * 11, 50)
    yield B(turquoise, 94, 8, 1, 0, 5, 50)
    yield cylinder("stop", c.red, "z", 12, 32, 42, -75, 54)
    yield rod(amber, "z", 10, 42, 42, -75, 45)
    yield rod(c.rubber, "z", 6, 44, -32, -72, 45)
    yield rod(c.steel, "z", 12, 11, -32, -72, 51)
    yield cylinder("jog", slate, "z", 13, 24, -32, -72, 63)
    for x in (-52, -31, -10, 11, 32, 53):
        yield panel(shell if x < 25 else cyan, 14, 15, 6, x, -28, 48, 2)
    for s in (-1, 1):
        yield panel(c.rubber, 16, 144, 28, 69 * s, 0, 14, 7)
        yield from row(5, 18, B(_ink, 3, 5, 11, s * 76, -10, 8), "y")


def _regulator():
    yield panel(_ink, 240, 122, 26, 0, 0, 13, 7)
    yield B(_sand, 217, 38, 200, 0, 29, 26)
    yield B(_ink, 227, 69, 12, 0, 22, 226, "top")
    yield rod(slate, "y", 60, 104, -38, -2, 106)
    yield rod(c.steel, "y", 14, 98, -38, -35, 109)
    yield cylinder("dial", shell, "y", 4, 88, -38, -42, 114)
    for i in range(11):
        a = (i - 5) * pi / 7
        yield rod(coral if i >= 9 else _ink, "y", 2, 4, -38 + 37 * sin(a), -44, 156 + 37 * cos(a))
    yield panel(coral, 3, 3, 35, -28, -45.5, 171, 1, pitch=36)
    yield rod(slate, "y", 4, 9, -38, -47, 153.5)
    yield rod(c.steel, "z", 61, 30, 64, -10, 32)
    yield rod(turquoise, "z", 36, 56, 64, -10, 93)
    yield rod(_ink, "z", 19, 33, 64, -10, 129)
    yield cylinder("trim", carbon, "z", 34, 42, 64, -10, 148)
    for i in range(12):
        a = i * pi / 6
        yield rod(slate, "z", 29, 4, 64 + 21 * cos(a), -10 + 21 * sin(a), 151)
    for x in (-67, -10):
        yield rod(slate, "y", 41, 34, x, -7, 47)
        yield rod(_bronze, "y", 11, 24, x, -31, 52)
        yield rod(visor, "y", 4, 14, x, -37, 57)


def _comparator():
    yield panel(_stone, 318, 175, 35, 0, 0, 17.5, 9)
    yield B(c.steel, 278, 147, 8, 0, 0, 35, "platen")
    yield rod(_ink, "z", 23, 76, -94, 34, 43)
    yield rod(c.steel, "z", 247, 32, -94, 34, 66)
    yield panel(_ink, 185, 53, 39, -34, 34, 226, 9)
    yield panel(slate, 51, 75, 48, 33, 14, 226, 10)
    yield rod(_ink, "y", 46, 126, 33, -27.5, 161)
    yield rod(c.steel, "y", 21, 119, 33, -41, 164.5)
    yield cylinder("face", shell, "y", 5, 107, 33, -53, 170.5)
    for i in range(24):
        a = i * pi / 12
        yield panel(
            _ink,
            2,
            2,
            11 if i % 3 == 0 else 6,
            33 + 45 * sin(a),
            -56,
            224 + 45 * cos(a),
            0.9,
            pitch=degrees(a),
        )
    yield panel(coral, 3, 3, 63, 43, -58, 237, 1, pitch=38)
    yield rod(slate, "y", 4, 11, 33, -59, 218.5)
    # 9 mm open guide for the 8 mm shaft, behind the dial face.
    yield from c.rim(c.steel, 24, 24, 48, 7.5, x=33, z=121)
    yield Motion(
        "probe",
        (0, 0, -1),
        46,
        86,
        (
            cylinder("collar", slate, "z", 13, 22, 33, 0, 107),
            rod(c.steel, "z", 82, 8, 33, 0, 92),
            cylinder("stylus", _bronze, "z", 6, 11, 33, 0, 89),
        ),
        3,
    )


def _micrometer():
    yield panel(_ink, 336, 116, 29, 0, 0, 14.5, 7)
    yield B(_sand, 257, 99, 9, 0, 0, 29)
    yield panel(turquoise, 46, 73, 86, -118, 0, 80, 12)
    yield rod(turquoise, "x", 44, 74, -118, 0, 74)
    yield panel(turquoise, 46, 73, 58, 89, 0, 66, 12)
    # Split the moving-side support and sleeve around a continuous 20 mm bore.
    for stock, x, length, span in ((turquoise, 89, 44, 74), (slate, 123, 25, 42)):
        wall = (span - 20) / 2
        yield from row(2, 20 + wall, B(stock, length, wall, span, x, 0, 111 - span / 2), "y")
        yield from row(2, 20 + wall, B(stock, length, 20, wall, x, 0, 111 - wall / 2), "z")
    yield rod(c.steel, "x", 61, 27, -86, 0, 97.5)
    yield cylinder("anvil", c.iron, "x", 10, 25, -51, 0, 98.5)
    yield panel(slate, 80, 21, 39, 73, -41, 77, 6)
    yield panel(visor, 66, 4, 27, 73, -52, 77, 1.9, "display")
    yield from row(5, 9, B(cyan, 5, 1, 12, 72, -54, 71))
    yield Motion(
        "spindle",
        (-1, 0, 0),
        66,
        189,
        (
            rod(_bronze, "x", 41, 51, 222, 0, 85.5),
            rod(c.steel, "x", 200, 17, 126, 0, 102.5),
            cylinder("tip", c.iron, "x", 6, 24, 23, 0, 99),
            *row(5, 7, rod(c.iron, "x", 2, 52, 222, 0, 85)),
        ),
        8,
    )


def _case():
    yield panel(_ink, 388, 249, 20, 0, 0, 10, 6)
    yield from c.rim(slate, 388, 249, 47, 12, z=18)
    yield B(c.rubber, 364, 225, 10, z=20)
    for x in (-117, 117):
        yield B(c.steel, 48, 6, 30, x, -125, 27)
        yield B(amber, 34, 5, 12, x, -129, 38)
    yield from row(2, 108, B(slate, 19, 41, 18, 0, -143, 29))
    yield panel(_ink, 129, 18, 24, 0, -163, 38, 7, "handle")
    yield Motion(
        "lid",
        (-1, 0, 0),
        radians(108),
        572,
        (
            B(_ink, 171, 16, 14, 0, -128, 73),
            panel(_ink, 388, 249, 29, 0, 0, 80.5, 8),
            B(slate, 302, 180, 5, z=95),
            *row(5, 51, B(_ink, 17, 175, 7, z=100)),
        ),
        1.9,
        (0, 124.5, 66),
    )


def _catalog():
    index = {}
    register = c.register(index, "manipulation", "grasp_equipment")

    def add(key, grams, actions, members, *sites):
        register(key, grams, actions, *members)
        index[key] = replace(index[key], sites=sites)

    add("metrology_island", 0, "support mount", _island(), pin("mount", "top", "mount"))
    add("tool_exchange_bench", 0, "stage support", _tool_bench(), pin("worktop", "top", "support"))
    add("wrist_tool_stand", 0, "attach release", _stand(), pin("flange", "top", "attach"))
    add("coupon_nest", 0, "align insert", _nest(), pin("datum", "top", "align"))
    add(
        "grip_coupon",
        213,
        "grasp measure transfer",
        _coupon(),
        pin("left", "grip", "grasp", (-1, 0, 0)),
        pin("right", "grip", "grasp", (1, 0, 0)),
    )
    add(
        "compression_load_cell",
        367,
        "press gauge",
        _transducer(),
        pin("button", "plunger", "press"),
    )
    add("vacuum_test_plate", 411, "seal lift", _plate(), pin("lift", "panel", "seal lift"))
    add(
        "teach_pendant",
        698,
        "jog stop",
        _pendant(),
        pin("control", "jog", "jog"),
        pin("stop", "stop", "press"),
    )
    add(
        "vacuum_regulator",
        0,
        "adjust read",
        _regulator(),
        pin("pressure", "dial", "read", (0, -1, 0)),
        pin("adjust", "trim", "turn"),
    )
    add(
        "dial_comparator",
        0,
        "measure probe",
        _comparator(),
        pin("gauge", "face", "read", (0, -1, 0)),
        pin("touch", "stylus", "probe", (0, 0, -1)),
    )
    add(
        "bench_micrometer",
        0,
        "measure clamp",
        _micrometer(),
        pin("fixed", "anvil", "measure", (1, 0, 0)),
        pin("moving", "tip", "measure", (-1, 0, 0)),
    )
    add(
        "instrument_case",
        0,
        "store open close",
        _case(),
        pin("handle", "handle", "grasp", (0, -1, 0)),
    )
    return index


GRASP_EQUIPMENT = _catalog()
