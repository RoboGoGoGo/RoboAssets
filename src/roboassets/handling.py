"""Storage, retrieval and cart handling equipment for stockroom robots."""

from math import atan2, degrees, hypot

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .model import Marking
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, indigo, pin, shell, slate, turquoise, visor

LEVELS = (178, 579, 980, 1381, 1782)


def _rack():
    for x in (-684, 684):
        for y in (-203, 203):
            yield B(slate, 89, 82, 21, x, y)
            yield B(indigo, 58, 62, 1876, x, y, 21)
            yield B(c.steel, 12, 8, 1832, x, y - 29, 37)
            yield from row(12, 144, B(visor, 10, 6, 25, x, y - 35, 935), "z")
        for z in (71, 926, 1758):
            yield B(indigo, 51, 394, 44, x, 0, z)
    for s in (-1, 1):
        yield panel(
            slate, 38, 19, hypot(1330, 1680), 0, 243, 946, 6, pitch=s * degrees(atan2(1330, 1680))
        )
    for i, z in enumerate(LEVELS):
        yield B(c.steel, 1344, 430, 23, 0, 0, z - 23, f"tier_{i}")
        yield B(amber, 1343, 57, 55, 0, -195, z - 56)
        yield B(slate, 1343, 35, 49, 0, 194, z - 60)
        yield B(slate, 1291, 19, 52, 0, 209, z - 15)
        yield B(visor, 1281, 11, 36, 0, -228, z - 47)
        for x in range(-492, 493, 246):
            yield B(shell, 94, 4, 24, x - 28, -235, z - 41)
            light = cyan if x == 0 and i == 2 else turquoise
            yield B(light, 37, 4, 20, x + 47, -235, z - 39)
    yield B(indigo, 1418, 64, 58, 0, 202, 1874)
    yield B(slate, 688, 18, 109, 0, 172, 1878, "bay_plate")


def _cartridge():
    # Flat faces accept a side pinch below the lip. Both the bottom and
    # top are solid so a second cartridge can rest on the lid.
    yield panel(slate, 84, 109, 13, 0, 0, 6.5, 5)
    yield B(turquoise, 88, 110, 99, 0, 0, 13, "grip")
    yield panel(slate, 94, 118, 13, 0, 0, 114, 5)
    yield panel(amber, 90, 113, 11, 0, 0, 125.5, 4)
    yield B(shell, 72, 3, 41, 0, -56.5, 43, "label")
    yield B(slate, 60, 4, 12, 0, -56.5, 27)
    yield B(slate, 60, 4, 12, 0, 56.5, 27)
    for x in (-31, 31):
        yield B(slate, 11, 5, 17, x, -56, 94)
        yield B(c.steel, 6, 4, 9, x, -57, 97)
    yield from row(4, 13, B(slate, 42, 4, 5, 0, 56, 63), "z")


def _drawbar():
    # A real 50 x 50 opening accommodates the 34 mm pin between hitch plates.
    yield B(c.iron, 102, 22, 28, 0, -1136, 370, "eye_front")
    yield B(c.iron, 102, 22, 28, 0, -1064, 370, "eye_rear")
    for s in (-1, 1):
        yield B(c.iron, 26, 52, 28, 38 * s, -1100, 370)
        yield panel(
            slate, 49, hypot(238, 436), 57, s * 152, -846, 384, 9, yaw=-s * degrees(atan2(238, 436))
        )
        yield rod(c.steel, "z", 13, 29, s * 274, -623, 411)
    yield B(amber, 311, 46, 54, 0, -859, 357)


def _wagon():
    yield from _drawbar()
    for x in (-322, 322):
        for y in (-492, 492):
            yield rod(c.rubber, "x", 71, 229, x, y)
            yield rod(slate, "x", 82, 169, x, y, 30)
            yield rod(c.steel, "x", 114, 96, x, y, 66.5)
            yield rod(c.iron, "x", 143, 53, x, y, 88)
            for side in (-54, 54):
                yield B(slate, 21, 126, 146, x + side, y, 99)
            yield B(slate, 137, 151, 18, x, y, 245)
            yield rod(c.steel, "z", 38, 135, x, y, 263)
            yield B(slate, 147, 166, 30, x, y, 301)
            yield B(slate, 71, 139, 68, x, y, 331)
        yield B(c.iron, 75, 1270, 79, x, 0, 318)
        yield B(amber, 23, 1310, 83, 416 if x > 0 else -416, 0, 359)
    yield panel(slate, 842, 1300, 53, 0, 0, 405.5, 16)
    yield B(c.wood, 803, 1278, 16, 0, 0, 432, "deck")
    for y in (-643, 643):
        yield B(amber, 820, 28, 64, 0, y, 367)
        yield from row(2, 588, B(c.red, 114, 8, 23, 0, y + (-16 if y < 0 else 16), 389))
    for x in (-391, 391):
        yield B(slate, 42, 62, 507, x, 607, 443)
    yield B(slate, 803, 61, 48, 0, 607, 950)
    yield from row(7, 94, rod(c.steel, "z", 508, 24, 0, 607, 445))
    yield B(amber, 749, 37, 44, 0, 607, 670)
    yield B(visor, 502, 17, 152, 0, 626, 621, "tag")


def _scan_gate():
    # A freestanding optical gate straddles a 640 mm belt.
    for x in (-418, 418):
        yield B(slate, 139, 327, 34, x, 0)
        yield B(slate, 87, 140, 214, x, 0, 34)
        yield B(c.steel, 62, 73, 1214, x, 0, 248)
        yield B(amber, 83, 107, 144, x, 0, 795)
        yield B(visor, 98, 65, 42, x, 0, 861)
        yield B(cyan, 105, 23, 23, x, 0, 870)
        yield from row(2, 233, rod(c.iron, "z", 18, 21, x, 0, 34), "y")
    yield panel(amber, 946, 157, 113, 0, 0, 1467, 24)
    yield panel(slate, 503, 124, 105, 0, -28, 1380, 21)
    yield B(visor, 302, 97, 19, 0, -32, 1321, "reader")
    yield from row(2, 245, B(shell, 22, 89, 8, 0, -31, 1314))
    yield rod(c.glass, "z", 11, 49, 0, -32, 1310)
    yield B(visor, 412, 10, 68, 0, -81, 1433, "status")
    yield rod(slate, "z", 73, 73, 389, 0, 1523)
    yield rod(c.red, "z", 48, 63, 389, 0, 1596)
    yield rod(amber, "z", 48, 63, 389, 0, 1644)
    yield rod(c.green, "z", 48, 63, 389, 0, 1692)
    yield rod(slate, "z", 11, 68, 389, 0, 1740)


def _handling():
    def model(parts, grams, actions, sites, marking):
        return c.Design(
            "stock_handling",
            "warehouse",
            tuple(actions.split()),
            grams,
            tuple(parts),
            (),
            None,
            sites,
            (marking,),
        )

    return {
        "indexed_stock_rack": model(
            _rack(),
            0,
            "store pick locate",
            tuple(pin(f"level_{i}", f"tier_{i}", "store pick") for i in range(len(LEVELS))),
            Marking("bay", "bay_plate", "STOCK   /   A3", style="badge"),
        ),
        "stock_cartridge": model(
            _cartridge(),
            386,
            "grasp store read",
            (pin("left", "grip", "grasp", (1, 0, 0)), pin("right", "grip", "grasp", (-1, 0, 0))),
            Marking("code", "label", "A3-14", style="badge"),
        ),
        "tow_wagon": model(
            _wagon(),
            69200,
            "tow couple load",
            (pin("load", "deck", "load"), pin("eye", "eye_front", "tow couple", (0, 1, 0))),
            Marking("wagon", "tag", "CART  08", style="warning", face="back"),
        ),
        "conveyor_scan_gate": model(
            _scan_gate(),
            0,
            "scan inspect",
            (pin("scan", "reader", "scan", (0, 0, -1)),),
            Marking("scanner", "status", "INBOUND  02", style="display"),
        ),
    }


HANDLING = _handling()
