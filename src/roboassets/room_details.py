"""Small domestic furnishings for the entry, guest suite and reading areas."""

from math import cos, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .finishes import STONE, TEAL
from .model import Finish
from .robots.bodywork import casing, panel
from .robots.hardware import amber, cyan, indigo, shell, slate, turquoise, visor

_cream = c.Stock("paper", Finish((233, 222, 189), 0.78), 0.42)
_clay = c.Stock("ceramic", Finish((182, 87, 57), 0.58), 0.5)
_sage = c.Stock("polymer", Finish((93, 145, 80), 0.62), 0.5)
_evergreen = c.Stock("polymer", Finish((33, 104, 70), 0.54), 0.5)


def _plant():
    yield rod(c.rubber, "z", 25, 309)
    yield rod(_clay, "z", 309, 366, z=22)
    yield rod(_cream, "z", 24, 372, z=251)
    yield rod(_clay, "z", 55, 404, z=293)
    yield rod(c.leather, "z", 16, 366, z=344)
    yield rod(c.wood, "z", 917, 35, z=352)
    # Solid stems and flattened elliptical leaves. Each tip is oriented along
    # its own stem to keep the plant dimensional in a side or overhead view.
    for k in range(13):
        a = k * 2.39996
        p = radians(23 + (k % 4) * 9)
        length = 257 - (k % 3) * 31
        start = 545 + k * 54

        def point(distance, a=a, p=p, start=start):
            return (
                cos(a) * cos(p) * distance,
                sin(a) * cos(p) * distance,
                start + sin(p) * distance,
            )

        yield casing(
            _evergreen, "cylinder", (14, 14, length), point(length / 2), (0, pi / 2 - p, a), 5, ""
        )
        yield casing(
            _sage if k % 3 else _evergreen,
            "ellipsoid",
            (237, 117, 39),
            point(length),
            (0.24 * (k % 3 - 1), -p, a),
            0,
            "",
        )
    yield casing(_sage, "ellipsoid", (92, 76, 253), (0, 0, 1352), (0, 0, 0), 0, "")


def _volumes():
    # A bookend and an ordered set of cloth-bound reference volumes.
    yield B(slate, 307, 179, 8)
    for side in (-1, 1):
        yield B(slate, 6, 179, 156, x=side * 150, z=8)
    x = -146
    for color, w, h in (
        (c.fabric, 31, 240),
        (c.green, 47, 224),
        (c.leather, 34, 257),
        (c.linen, 40, 209),
        (c.red, 28, 211),
        (slate, 58, 272),
        (c.teal, 46, 238),
    ):
        mid = x + w / 2
        yield B(_cream, w - 5, 172, h - 8, mid, 0, 12)
        yield from row(2, w - 2, B(color, 2, 181, h, mid, 0, 8))
        yield panel(color, w, 13, h, mid, -90, 8 + h / 2, 5)
        yield B(c.brass, w - 6, 2, 3, mid, -97, 25)
        yield B(c.brass, w - 6, 2, 3, mid, -97, h - 6)
        yield B(_cream, w - 10, 2, 20, mid, -97, h - 41)
        x += w + 1


def _shoe():
    yield panel(c.rubber, 104, 272, 21, 0, 0, 10.5, 10)
    yield panel(shell, 109, 278, 22, 0, 0, 28, 10)
    yield panel(indigo, 106, 263, 59, 0, -1, 59, 28)
    yield panel(indigo, 99, 122, 78, 0, 64, 89, 36)
    yield casing(visor, "ellipsoid", (67, 91, 27), (0, 66, 125), (0, 0, 0), 0, "")
    yield from row(2, 98, panel(turquoise, 9, 146, 28, 0, 3, 71, 4))
    yield panel(c.linen, 54, 106, 21, 0, -26, 88, 9)
    for y in range(-57, 6, 15):
        yield rod(shell, "x", 67, 7, 0, y, 98)
    yield panel(turquoise, 24, 9, 52, 0, 123, 107, 4)


def _clock():
    yield panel(c.wood, 220, 82, 24, 0, 0, 12, 10)
    yield rod(c.leather, "y", 63, 196, 0, 0, 15)
    yield rod(c.brass, "y", 9, 182, 0, -33, 22)
    yield rod(c.porcelain, "y", 6, 168, 0, -39, 29)
    for i in range(12):
        angle = i * pi / 6
        yield panel(slate, 4, 3, 13, 72 * sin(angle), -43.5, 113 + 72 * cos(angle), 1, pitch=30 * i)
    for angle, length, y in ((-51, 44, -46), (61, 64, -50)):
        yield panel(
            visor,
            5,
            4,
            length,
            length / 2 * sin(radians(angle)),
            y,
            113 + length / 2 * cos(radians(angle)),
            1.5,
            pitch=angle,
        )
    yield rod(c.brass, "y", 14, 13, 0, -49, 106.5)


def _kitchen_wall():
    yield B(c.white, 2400, 120, 2560, z=80)
    yield B(c.wood, 2400, 132, 80)
    yield B(c.white, 2400, 142, 60, z=2640, name="top")
    for z in range(80, 1680, 400):
        yield from row(6, 400, B(c.porcelain, 397, 14, 396, y=-67, z=z))
    yield B(c.wood, 2270, 154, 837, y=-137, z=1680)
    yield from row(4, 557, B(c.linen, 547, 24, 743, y=-226, z=1720))
    for i in (-1, 1):
        yield from row(2, 105, B(c.brass, 98, 13, 19, x=i * 557, y=-244.5, z=1790))
    yield B(amber, 1910, 46, 11, y=-155, z=1669)
    yield rod(c.steel, "x", 1790, 26, 0, -142, 1470)
    for x in (-845, 845):
        yield B(slate, 41, 79, 81, x, -108, 1433)
    for i in range(5):
        x = -708 + i * 161
        yield rod(slate, "z", 243, 17, x, -151, 1243)
        yield rod(c.steel, "y", 28, 79, x, -151, 1198)


def _designs():
    out = {}
    add = c.register(out, "home", "room_decor")
    add("potted_rubber_tree", 15400, "relocate", *_plant())
    add("reference_volumes", 2710, "shelve arrange", *_volumes())
    add("mantel_clock", 887, "place read", *_clock())
    add("walking_shoe", 288, "store pair", *_shoe())
    add(
        "coir_mat",
        1442,
        "place",
        B(c.rubber, 910, 541, 7),
        B(c.leather, 896, 529, 11, z=7),
        *row(2, 489, B(c.iron, 859, 16, 4, z=18), "y"),
        *row(2, 843, B(c.iron, 16, 473, 4, z=18)),
        *row(12, 61, B(c.linen, 25, 320, 4, z=18)),
    )
    add("kitchen_storage_wall", 0, "partition store", *_kitchen_wall())
    add(
        "tabletop_radio",
        986,
        "tune carry",
        *row(2, 211, B(c.rubber, 33, 127, 10)),
        panel(c.wood, 280, 150, 161, 0, 0, 89, 22),
        panel(slate, 256, 10, 132, 0, -74, 87, 4),
        rod(visor, "y", 12, 114, -56, -80, 31),
        rod(c.steel, "y", 6, 92, -56, -88, 42),
        *row(11, 8, B(slate, 103, 5, 4, -56, -93, 87), "z"),
        B(visor, 96, 7, 43, 66, -81, 97),
        B(cyan, 70, 3, 6, 65, -86, 118),
        *row(2, 53, rod(c.brass, "y", 22, 37, 66, -89, 44)),
    )
    return out


def _spacers():
    out = {}
    # Fill hinge clearances between 900 mm kitchen counters.
    spacer = c.register(out, "kitchen", "fixtures")
    for width in (60, 70):
        spacer(
            f"worktop_spacer_{width}mm",
            0,
            "support",
            B(c.iron, width, 515, 76, y=16, name="plinth"),
            B(c.Stock("wood", TEAL, 0.55), width, 544, 792, y=18, z=76, name="panel"),
            B(c.Stock("stone", STONE, 0.55), width, 580, 32, z=868, name="cap"),
        )
    return out


ROOM_DETAILS = _designs()
WORKTOP_SPACERS = _spacers()
