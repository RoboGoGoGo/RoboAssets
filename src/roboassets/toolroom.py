"""Lathe operator equipment, interchangeable toolholders and setting gauges."""

from dataclasses import replace
from math import cos, pi, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .robots.bodywork import panel, turned
from .robots.coupling import carbon, ceramic, copper
from .robots.hardware import amber, coral, cyan, cylinder, pin, slate, visor
from .turning import _bright, _cast, _clay, _fog, _olive

HOLDER_BASE = 84
RACK_TOP = 101
POCKETS = (-180, -60, 60, 180)
TOOLS = (
    "insert_boring_bar",
    "parting_blade_holder",
    "threading_insert_holder",
    "chamfer_mill_holder",
)


def _digits(number, x, z):
    # Seven-segment readout recessed into the operator panel.
    for n, digit in enumerate(number):
        u = x + 33 * n
        segments = {"0": "abcdef", "2": "abged", "8": "abcdefg", "4": "fgbc", "6": "afedcg"}
        for key, dz in (("a", 21), ("g", 0), ("d", -21)):
            if key in segments[digit]:
                yield B(cyan, 18, 3, 4, u, -124, z + dz - 2)
        for key, dx, dz in (("b", 11, 11), ("c", 11, -11), ("f", -11, 11), ("e", -11, -11)):
            if key in segments[digit]:
                yield B(cyan, 4, 3, 17, u + dx, -124, z + dz - 8.5)


def _pendant():
    yield panel(slate, 502, 456, 64, 0, 0, 32, 29)
    yield panel(_cast, 372, 317, 54, 0, 0, 83, 26)
    yield panel(_fog, 114, 141, 905, 0, 0, 507.5, 28)
    yield panel(_cast, 102, 47, 679, 0, -55, 481, 21)
    yield from row(4, 23, rod(_bright, "y", 12, 9, 0, -78, 342))
    yield rod(slate, "z", 58, 173, z=841)
    yield panel(_cast, 459, 180, 658, 0, 3, 1196, 46)
    yield panel(_fog, 421, 44, 615, 0, -83, 1200, 15)
    yield B(slate, 374, 22, 218, 0, -103, 1256)
    yield B(visor, 337, 13, 173, 0, -117, 1279)
    yield from _digits("0280", -130, 1401)
    yield from _digits("0466", -130, 1329)
    for i in range(6):
        yield B(_olive, 124, 3, 12, 87, -124, 1305 + 22 * i)
        yield B(cyan, 22 + i * 9, 2, 8, 40 + i * 4.5, -126, 1307 + 22 * i)
    for i in range(6):
        yield panel(carbon, 53, 17, 28, -148 + i * 59, -108, 1228, 5)
    for i in range(4):
        for j in range(5):
            yield panel(
                ceramic if j < 4 else amber, 36, 24, 30, 46 + 37 * i, -112, 1156 - 39 * j, 5
            )
    yield rod(slate, "y", 24, 164, -92, -110, 1006)
    yield Motion(
        "jog",
        (0, 1, 0),
        pi,
        245,
        (
            rod(carbon, "y", 21, 141, -92, -132.5, 1017.5),
            rod(_bright, "y", 7, 96, -92, -146, 1040),
            rod(c.iron, "y", 15, 55, -92, -153, 1060.5),
            rod(slate, "y", 46, 23, -147, -166, 1076.5),
            rod(_olive, "y", 27, 24, -147, -180, 1076),
        ),
        0.26,
        (-92, -122, 1088),
        handle_member=-1,  # Crank grip
    )
    # Recess the stop stem into the yellow bezel during its 8 mm stroke.
    yield rod(amber, "y", 16, 79, -137, -110.5, 901.5)
    yield from row(2, 53, B(amber, 13, 10, 40, -137, -123.5, 921))
    yield from row(2, 53, B(amber, 40, 10, 13, -137, -123.5, 934.5), "z")
    yield Motion(
        "stop",
        (0, 1, 0),
        8,
        55,
        (
            rod(coral, "y", 17, 63, -137, -148, 909.5),
            rod(_clay, "y", 14, 37, -137, -133.5, 922.5),
        ),
        5,
    )
    for i, stock in enumerate((_olive, _cast, coral)):
        yield rod(slate, "y", 23, 48, 27 + 59 * i, -109, 917)
        yield rod(stock, "y", 15, 34, 27 + 59 * i, -127, 924)
    yield from row(2, 408, rod(carbon, "z", 182, 19, 0, -118, 997))
    for z in (1000, 1155):
        yield from row(2, 408, rod(carbon, "y", 53, 21, 0, -102, z))


def _rack():
    yield B(_cast, 496, 179, 14, 0, 0, 0)
    yield from row(2, 147, B(_cast, 492, 24, 79, 0, 0, 14), "y")
    yield from row(2, 467, B(_fog, 22, 133, 70, 0, 0, 14))
    yield from row(2, 105, B(_bright, 488, 66, 17, 0, 0, 84), "y")
    yield from row(3, 120, B(_bright, 81, 39, 17, 0, 0, 84))
    yield from row(2, 443.5, B(_bright, 44.5, 39, 17, 0, 0, 84))
    yield from row(4, 120, B(amber, 54, 3, 16, 0, -86, 55))
    yield from row(4, 120, B(carbon, 33, 4, 4, 0, -87, 60))


def _holder(index):
    yield turned(
        _bright,
        0,
        0,
        0,
        ((0, 0), (10, 0), (12, 3), (12, 17), (15.5, 28), (18, 78), (18, 84), (0, 84)),
    )
    yield cylinder("flange", slate, "z", 10, 69, z=HOLDER_BASE)
    yield rod(_bright, "z", 9, 57, z=94)
    yield rod(c.iron, "z", 8, 69, z=103)
    yield rod((_clay, amber, cyan, _olive)[index], "z", 5, 67, z=109)
    yield rod(slate, "z", 17, 53, z=114)
    for angle in (0, pi / 2, pi, 3 * pi / 2):
        yield rod(c.steel, "z", 3, 6, 30 * cos(angle), 30 * sin(angle), 114)


def _cutter(index):
    yield from _holder(index)
    if index == 0:
        yield rod(c.steel, "z", 32, 39, z=131)
        yield rod(_bright, "z", 111, 22, z=163)
        yield B(slate, 27, 19, 34, 2, 0, 260)
        yield B(amber, 12, 6, 13, 12, -9, 282, "tip")
        yield rod(carbon, "y", 4, 5, 11, -12, 286)
    elif index == 1:
        yield panel(_cast, 36, 47, 63, 0, 0, 154.5, 5)
        yield B(_bright, 5, 48, 80, 0, 0, 166)
        yield B(amber, 7, 16, 7, 0, -17, 242, "tip")
        yield from row(2, 29, rod(carbon, "x", 5, 10, 18, 0, 152), "y")
    elif index == 2:
        yield panel(_bright, 30, 29, 93, 0, 0, 173.5, 3)
        yield panel(slate, 44, 34, 32, -6, 0, 214, 6)
        # Keep the cutting corner sharp. The bevel shortens the 45° tip by 62 µm.
        yield panel(copper, 19, 8, 19, -18, -14, 224, 0.15, "tip", pitch=45)
        yield rod(carbon, "y", 6, 7, -18, -18, 220.5)
        yield from row(3, 6, B(carbon, 23, 2, 2, 0, -14, 166), "z")
    else:
        yield rod(c.iron, "z", 45, 38, z=131)
        yield rod(_bright, "z", 47, 24, z=175)
        yield turned(copper, 0, 0, 222, ((0, 0), (27, 0), (27, 5), (4, 28), (0, 28)), "tip")
        for i in (-1, 1):
            yield panel(c.iron, 8, 15, 28, i * 12, 0, 236, 1.8, pitch=-i * 45)


def _plug():
    # GO and NO GO diameters straddle the nominal 36 mm bore by 0.05 mm.
    yield panel(carbon, 93, 41, 42, 0, 0, 21, 5, "grip")
    for s, stock, key, d in ((-1, _olive, "go", 35.95), (1, coral, "no_go", 36.05)):
        yield rod(stock, "x", 14, 40, 48 * s, 0, 1)
        yield rod(slate, "x", 19, 26, 64 * s, 0, 8)
        yield cylinder(key, _bright, "x", 30, d, 88 * s, 0, 21 - d / 2)
        yield rod(c.steel, "x", 3, 34, 104 * s, 0, 4)
    yield from row(8, 9, B(c.steel, 2, 2, 24, 0, -20, 9))


def _bore_gauge():
    yield rod(slate, "z", 21, 178)
    yield rod(_olive, "z", 13, 159, z=21)
    yield cylinder("column", _bright, "z", 272, 33, 0, 47, 34)
    yield rod(carbon, "z", 9, 34, 0, 47, 306)
    yield panel(_cast, 61, 162, 42, 0, -15, 250, 15)
    yield rod(copper, "z", 17, 44, 0, -78, 225)
    yield rod(_bright, "z", 130, 18, 0, -78, 98)
    yield rod(carbon, "z", 19, 29, 0, -78, 92)
    yield cylinder("anvil", c.steel, "x", 32, 12, 0, -78, 88)
    yield Motion("probe", (1, 0, 0), 6, 31, (rod(copper, "x", 9, 10, 20.5, -78, 89),), 2)
    yield rod(slate, "y", 43, 130, 0, -78, 264)
    yield rod(_bright, "y", 10, 128, 0, -103, 265)
    yield rod(ceramic, "y", 6, 114, 0, -110, 272)
    for i in range(40):
        a = i * pi / 20
        yield rod(carbon, "y", 2, 4 if i % 5 == 0 else 2, 50 * sin(a), -114, 328 + 50 * cos(a))
    yield panel(coral, 3, 3, 51, 13, -116, 347, 1, pitch=34)
    yield rod(slate, "y", 5, 14, 0, -117, 322)
    yield B(_cast, 59, 55, 10, 0, 53, 315, "top")


def _bin():
    for x in (-303, 303):
        for y in (-147, 147):
            yield rod(c.rubber, "x", 43, 112, x, y)
            yield rod(_bright, "x", 49, 64, x, y, 24)
            yield from row(2, 54, B(slate, 7, 42, 84, x, y, 54))
            yield rod(slate, "z", 14, 78, x, y, 137)
    yield panel(_cast, 804, 467, 54, 0, 0, 175, 19)
    yield B(c.steel, 771, 432, 12, 0, 0, 202)
    yield from row(2, 401, B(_olive, 772, 26, 366, 0, 0, 214), "y")
    yield from row(2, 732, B(_olive, 42, 382, 366, 0, 0, 214))
    yield from row(2, 421, B(_bright, 814, 28, 32, 0, 0, 562), "y")
    yield from row(2, 776, B(_bright, 38, 423, 32, 0, 0, 562))
    yield from row(4, 166, B(_cast, 26, 24, 316, 0, -220, 228))
    yield from row(2, 265, B(slate, 41, 32, 102, 374, 0, 554), "y")
    yield rod(carbon, "y", 337, 36, 377, 0, 643)
    yield B(amber, 115, 7, 44, 0, -214, 368)


def _items():
    items = {}
    add = c.register(items, "manufacturing", "toolroom_equipment")
    add("cnc_operator_station", 0, "stop control jog", *_pendant())
    add("toolholder_rack", 0, "store locate", *_rack())
    for i, key in enumerate(TOOLS):
        add(key, (1860, 1580, 1530, 1680)[i], "install cut store", *_cutter(i))
        items[key] = replace(
            items[key],
            sites=(pin("seat", "flange", "install", (0, 0, -1)), pin("edge", "tip", "cut")),
        )
    add("limit_plug_gauge", 451, "align measure insert", *_plug())
    items["limit_plug_gauge"] = replace(
        items["limit_plug_gauge"],
        sites=(pin("go", "go", "insert", (-1, 0, 0)), pin("no_go", "no_go", "insert", (1, 0, 0))),
    )
    add("dial_bore_gauge", 0, "measure compare", *_bore_gauge())
    add("swarf_hopper", 25900, "collect push roll", *_bin())
    return items


TOOLROOM = _items()
