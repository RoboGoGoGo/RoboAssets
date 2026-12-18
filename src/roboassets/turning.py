"""Modular lathe, independent chuck jaws and stock handling for the loading cell.

The spindle runs along +X. The axial datum of the chuck is its set of
locating stops, 154 mm in front of the spindle nose. All dimensions in mm.
"""

from dataclasses import replace
from math import cos, pi, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel, turned
from .robots.coupling import carbon, ceramic, copper
from .robots.hardware import amber, coral, cyan, cylinder, pin, slate, visor

BED = 780
AXIS = 400
CHUCK_RADIUS = 170
HEAD = -440
TABLE = 800
POCKET = 55
PITCH = 250

_cast = c.Stock("steel", Finish((40, 104, 107), 0.49, 0.28), 0.65)
_olive = c.Stock("steel", Finish((103, 132, 113), 0.4, 0.33), 0.53)
_clay = c.Stock("steel", Finish((166, 75, 42), 0.43, 0.25), 0.58)
_fog = c.Stock("steel", Finish((212, 219, 207), 0.44, 0.28), 0.5)
_bright = c.Stock("steel", Finish((178, 191, 194), 0.26, 0.62, "brushed"), 0.37)


def _bed():
    for x in (-621, 420):
        yield panel(slate, 426, 842, 86, x, 0, 43, 25)
        yield panel(_cast, 403, 806, 489, x, 0, 312, 31)
        yield panel(_fog, 344, 31, 380, x, -401, 314, 12)
        yield panel(carbon, 93, 33, 32, x + 75, -423, 410, 12)
        yield from row(6, 22, B(slate, 220, 9, 9, x, -417, 252), "z")
        for y in (-348, 348):
            yield from row(2, 340, rod(c.iron, "z", 8, 50, x, y, 70))
    yield panel(_cast, 1572, 953, 101, -113, 0, 560.5, 39)
    yield panel(_olive, 1520, 922, 41, -113, 0, 629.5, 20)
    yield B(slate, 1481, 862, 12, -113, 0, 650)
    yield from row(2, 876, B(_bright, 1500, 24, 43, -113, 0, 650), "y")
    yield from row(2, 1488, B(_bright, 24, 864, 43, -113, 0, 650))
    yield from row(2, 377, B(_cast, 1422, 115, 96, -117, 0, 662), "y")
    yield from row(2, 377, B(c.steel, 1433, 126, 22, -117, 0, 758), "y")
    yield rod(_cast, "x", 1421, 52, -117, -334, 678)
    yield rod(c.steel, "x", 1340, 53, -117, -334, 677.5)
    yield from row(2, 1372, B(slate, 76, 92, 121, -117, -334, 662))
    for x in range(-741, 555, 33):
        yield rod(c.iron, "x", 6, 56, x, -334, 676)
    yield panel(carbon, 266, 18, 69, -107, -477, 562, 7)
    yield from row(9, 23, B(amber, 14, 4, 19, -107, -486, 552))


def _headstock():
    yield panel(slate, 642, 638, 92, 0, 0, 46, 32)
    yield panel(_cast, 593, 591, 596, -18, 0, 347, 48)
    yield panel(_fog, 503, 622, 431, -48, 0, 407, 42)
    yield panel(_cast, 432, 637, 325, -64, 0, 410, 23)
    yield from row(9, 22, panel(slate, 205, 21, 11, -121, -320, 420, 5), "z")
    for i, stock in enumerate((carbon, amber, coral)):
        x = 64 + 59 * i
        yield rod(_bright, "y", 24, 47, x, -306, 376.5)
        yield rod(stock, "y", 21, 37, x, -327, 381.5)
    yield panel(carbon, 223, 28, 75, -63, -297, 137, 8)
    yield from row(6, 24, B(cyan, 16, 5, 22, -85, -313, 132))
    yield rod(_cast, "x", 173, 369, -332, 0, AXIS - 184.5)
    for i in range(5):
        yield rod(slate, "x", 11, 392, -316 - i * 21, 0, AXIS - 196)
    yield rod(carbon, "x", 14, 290, -420, 0, AXIS - 145)
    yield cylinder("nose", c.iron, "x", 18, 382, 277, 0, AXIS - 191)
    # The outboard bearing saddle seats the chuck's rear register.
    yield B(_cast, 92, 147, 62, 275, 0, 142)
    yield B(slate, 35, 126, 74.5, 304.5, 0, 204)
    yield panel(_olive, 625, 639, 48, -39, 0, 664, 19)
    yield B(_fog, 535, 496, 12, -39, 0, 688, "top")
    yield rod(carbon, "z", 34, 75, -292, 259, 688)
    for i, stock in enumerate((coral, amber, cyan)):
        yield rod(stock, "z", 35, 61, -292, 259, 722 + i * 42)
        yield rod(carbon, "z", 7, 64, -292, 259, 757 + i * 42)


def _chuck():
    h = CHUCK_RADIUS
    yield cylinder("hub", _cast, "x", 42, 243, -133, 0, h - 121.5)
    yield cylinder("top", c.iron, "x", 62, 340, -81, 0, 0)
    yield rod(_bright, "x", 37, 330, -75, 0, h - 165)
    yield rod(_bright, "x", 18, 326, -42, 0, h - 163)
    yield rod(slate, "x", 5, 206, -34, 0, h - 103)
    yield rod(c.steel, "x", 6, 161, -32, 0, h - 80.5)
    yield rod(c.iron, "x", 3, 81, -28, 0, h - 40.5)
    for i in range(8):
        a = (i + 0.5) * pi / 4
        y = 133 * cos(a)
        z = h + 133 * sin(a)
        yield rod(slate, "x", 6, 24, -32, y, z - 12)
        yield rod(_bright, "x", 5, 17, -29, y, z - 8.5)
        yield rod(carbon, "x", 3, 9, -26, y, z - 4.5)
    for key, y, z in (("upper", 0, 1), ("lower", 0, -1), ("near", -1, 0), ("far", 1, 0)):

        def block(stock, start, end, w, a, b, label="", y=y, z=z):
            # Start and end measured radially from the spindle axis.
            r = (start + end) / 2
            dy, dz = (end - start, w) if y else (w, end - start)
            return B(stock, b - a, dy, dz, (a + b) / 2, r * y, h + z * r - dz / 2, label)

        for s in (-1, 1):
            rail = block(slate, 40, 154, 9, -34, -22)
            yield replace(rail, y=rail.y + z * s * 21, z=rail.z + y * s * 21)
        yield block(copper, 20, 27, 11, -33, 0, key + "_stop")
        yield Motion(
            key + "_jaw",
            (0, -y, -z),
            24,
            480,
            (
                block(_bright, 75, 149, 32, -22, 10),
                block(c.iron, 57, 127, 31, 6, 25),
                block(_bright, 47, 63, 20, 1.5, 19, key + "_face"),
                block(_clay, 111, 132, 24, 21, 35),
                rod(carbon, "x", 6, 12, 34, 122 * y, h + z * 122 - 6),
            ),
            13,
        )


def _turret():
    # Retracted tool slide leaves a clear path for the spherical wrist.
    yield panel(_cast, 350, 640, 79, 0, 0, 39.5, 24)
    yield from row(2, 232, B(c.steel, 62, 643, 21, 0, 0, 79))
    yield B(carbon, 314, 302, 41, 0, 177, 100)
    yield panel(_cast, 283, 289, 303, 0, 184, 279.5, 29)
    yield panel(_olive, 309, 246, 131, 0, 187, 396, 38)
    yield rod(c.iron, "x", 74, 222, -160, 179, AXIS - 111)
    yield rod(c.steel, "x", 19, 185, 144, 179, AXIS - 92.5)
    yield rod(_clay, "x", 42, 98, 172, 179, AXIS - 49)
    yield B(_cast, 174, 221, 10, 0, 179, 461.5, "top")
    disc = [
        rod(_cast, "x", 43, 230, -218.5, 179, AXIS - 115),
        rod(c.iron, "x", 12, 176, -243, 179, AXIS - 88),
        rod(copper, "x", 11, 117, -251, 179, AXIS - 58.5),
        rod(carbon, "x", 16, 77, -261, 179, AXIS - 38.5),
    ]
    for i in range(6):
        a = i * pi / 3
        y, z = 179 + 91 * cos(a), AXIS + 91 * sin(a)
        disc.extend(
            (
                rod(c.steel, "x", 51, 46, -247, y, z - 23),
                rod(slate, "x", 8, 32, -274, y, z - 16),
                rod(_bright, "x", 57 - 4 * i, 17, -301 + 2 * i, y, z - 8.5),
                rod(amber, "x", 10, 19, -333 + 4 * i, y, z - 9.5),
            )
        )
    # Turn using the first socket collar, away from the central cap.
    yield Motion(
        "index", (1, 0, 0), pi / 3, 2500, tuple(disc), 1.1, (-197, 179, AXIS), handle_member=5
    )


def _return():
    yield panel(_cast, 340, 522, 398, 0, 0, 199, 24)
    yield panel(_bright, 354, 540, 43, 0, 0, 412, 15)
    yield panel(carbon, 121, 22, 261, 48, -259, 199, 9)
    yield B(cyan, 15, 6, 143, 48, -271, 92)
    yield from row(8, 26, B(c.steel, 38, 4, 6, 14, -271, 200), "z")
    yield rod(_clay, "z", 25, 151, 4, 79, 433)
    yield rod(slate, "z", 167, 120, 4, 79, 458)
    for i in range(6):
        yield rod(c.steel, "z", 5, 137, 4, 79, 490 + i * 19)
    yield rod(visor, "z", 31, 111, 4, 79, 625)
    yield rod(_bright, "z", 91, 53, 4, -130, 433)
    yield rod(copper, "z", 9, 67, 4, -130, 521)
    yield rod(carbon, "y", 172, 28, 4, -54, 485)
    yield rod(c.iron, "z", 17, 112, -103, -191, 433)


def _carousel():
    yield rod(slate, "z", 39, 611)
    yield rod(_cast, "z", 40, 476, z=39)
    yield turned(
        _fog,
        0,
        0,
        79,
        ((0, 0), (238, 0), (201, 49), (157, 135), (157, 482), (215, 588), (233, 604), (0, 604)),
    )
    yield panel(_cast, 111, 44, 240, 0, -158, 370, 18)
    yield panel(visor, 98, 19, 93, 0, -181, 395, 7)
    yield from row(4, 17, B(cyan, 11, 3, 14, 0, -191, 407))
    yield rod(_cast, "z", 37, 518, z=683)
    yield cylinder("top", slate, "z", 38, 672, z=720)
    yield rod(amber, "z", 12, 675, z=737)
    deck = [rod(_bright, "z", 39, 671, z=758), rod(_olive, "z", 3, 663, z=797)]
    for i in range(8):
        a = i * pi / 4
        x, y = 300 * cos(a), 300 * sin(a)
        deck.append(rod(c.iron, "z", 4, 23, x, y, 796))
        if i % 2:
            deck.append(rod(copper, "z", 5, 56, 198 * cos(a), 198 * sin(a), 795))
    # The first rim pin defines the hand position for indexing.
    yield Motion("index", (0, 0, 1), pi / 2, 3750, tuple(deck), 1.1, (0, 0, 758), handle_member=2)


def _nest():
    yield rod(carbon, "z", 9, 130)
    yield cylinder("datum", _bright, "z", 17, 116, z=9)
    yield cylinder("top", _cast, "z", 9, 104, z=26)
    for x, y in ((1, 0), (-1, 0), (0, -1), (0, 1)):
        yield B(c.steel, 14 if x else 12, 12 if x else 14, 16, x * 28, y * 28, 35)
        yield B(copper, 5 if x else 10, 10 if x else 5, 4, x * 23, y * 23, 51)
        yield rod(c.iron, "z", 6, 11, x * 44, y * 44, 35)


def _guard():
    yield B(_cast, 1500, 119, 46, 0, 0)
    yield from row(2, 1400, B(slate, 65, 86, 941, 0, 0, 46))
    yield panel(_fog, 1398, 32, 873, 0, 25, 516, 9)
    for i in range(10):
        yield B(_olive, 1389, 31, 9, 0, 3, 121 + i * 77)
    yield panel(_cast, 1451, 185, 81, 0, -41, 994.5, 22)
    yield B(carbon, 1189, 65, 21, 0, -95, 934)
    yield from row(4, 278, B(ceramic, 245, 49, 12, 0, -95, 922))
    yield from row(2, 622, B(slate, 36, 38, 36, 0, -11, 509))


def _catalog():
    items = {}
    register = c.register(items, "manufacturing", "turning_equipment")

    def add(name, grams, actions, members, *sites):
        register(name, grams, actions, *members)
        if sites:
            items[name] = replace(items[name], sites=sites)

    add("lathe_bed", 0, "support align", _bed())
    add(
        "spindle_headstock",
        0,
        "mount drive",
        _headstock(),
        pin("spindle", "nose", "mount", (1, 0, 0)),
    )
    add(
        "independent_lathe_chuck",
        0,
        "clamp release",
        _chuck(),
        *(
            pin(k + "_pad", k + "_face", "clamp", normal)
            for k, normal in (
                ("near", (0, 1, 0)),
                ("far", (0, -1, 0)),
                ("lower", (0, 0, 1)),
                ("upper", (0, 0, -1)),
            )
        ),
    )
    add("indexing_turret", 0, "index cut", _turret())
    add("coolant_reservoir", 0, "fill pump", _return())
    add("lathe_splashback", 0, "shield illuminate", _guard())
    add("stock_carousel", 0, "index present", _carousel())
    add("bushing_nest", 0, "seat locate", _nest(), pin("axis", "datum", "locate"))
    return items


TURNING = _catalog()
