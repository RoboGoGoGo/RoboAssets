"""Equipment for passenger platforms, delivery aprons and freight terminals."""

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .model import Marking
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, indigo, pin, shell, slate, turquoise, visor


def _tickets():
    yield B(slate, 636, 432, 81)
    yield panel(indigo, 600, 396, 1570, 0, 0, 863, 31)
    yield B(slate, 561, 19, 534, y=-202, z=107)
    yield from row(7, 46, B(visor, 23, 5, 103, y=-213, z=155))
    yield panel(slate, 540, 112, 280, 0, -222, 751, 19)
    yield B(visor, 338, 6, 96, -62, -281, 693, name="slot")
    yield B(amber, 344, 39, 26, -62, -289, 668)
    yield B(cyan, 201, 4, 12, -62, -286, 739)
    yield from row(3, 35, rod(slate, "y", 8, 19, 182, -280, 769), "z")
    yield panel(slate, 550, 53, 460, 0, -204, 1144, 18)
    yield B(visor, 375, 8, 301, -54, -233, 1000)
    yield B(turquoise, 371, 3, 67, -54, -238, 1226, name="screen")
    for i, paint in enumerate((shell, cyan, amber)):
        yield B(paint, 185 + 55 * i, 6, 26, -106 + i * 27.5, -238, 1174 - 60 * i)
        yield rod(paint, "y", 8, 23, 86, -238, 1174 - 60 * i)
    yield B(visor, 101, 30, 156, 198, -239, 1060, name="reader")
    yield rod(turquoise, "y", 6, 74, 198, -256, 1101)
    yield rod(visor, "y", 6, 59, 198, -262, 1108.5)
    yield B(shell, 556, 13, 151, y=-199, z=1449, name="banner")
    yield B(turquoise, 610, 408, 42, z=1634, name="top")


def _routes():
    yield B(slate, 551, 332, 26)
    yield rod(c.steel, "z", 180, 209, z=26)
    yield rod(slate, "z", 2433, 112, z=136)
    yield panel(indigo, 876, 172, 539, 0, -73, 2430, 40)
    yield B(visor, 811, 14, 392, y=-163, z=2223, name="board")
    yield B(amber, 540, 9, 96, -85, -173, 2471, name="direction")
    yield B(visor, 538, 9, 81, -85, -173, 2369, name="first")
    yield B(visor, 538, 9, 81, -85, -173, 2267, name="second")
    yield from row(3, 102, B(cyan, 64, 14, 23, x=306, y=-176, z=2495), "z")
    yield B(slate, 825, 311, 63, y=-111, z=2661, name="top")
    yield B(c.white, 431, 46, 813, y=-75, z=1070)
    yield from row(2, 148, B(turquoise, 12, 5, 676, y=-99, z=1137))
    for i in range(5):
        x = -74 if i < 3 else 74
        yield rod(amber, "y", 11, 42, x, -103, 1158 + i * 135)
        yield B(visor, 88, 5, 13, x + 72, -99, 1172 + i * 135)


def _lamp():
    yield rod(slate, "z", 45, 391)
    yield rod(slate, "z", 620, 204, z=35)
    yield rod(c.steel, "z", 3380, 121, z=569)
    yield rod(slate, "z", 450, 159, z=3560)
    yield from row(2, 306, rod(slate, "y", 1118, 68, y=-484, z=3620), "z")
    yield panel(slate, 281, 723, 171, 0, -994, 3810, 52)
    yield B(shell, 226, 603, 31, y=-1000, z=3706)
    for x in (-142, 142):
        for y in (-81, 81):
            yield rod(c.steel, "z", 28, 42, x, y, 45)
    yield from row(3, 44, rod(amber, "z", 18, 210, z=601), "z")


def _bay():
    # Fixed closed dock opening with resilient side seals and threshold guards.
    yield B(slate, 3598, 134, 3880)
    yield B(c.steel, 2824, 66, 3304, y=-87, z=28)
    yield from row(13, 248, B(shell, 2782, 43, 235, y=-125, z=1551), "z")
    for x in (-897, 0, 897):
        yield panel(slate, 565, 42, 205, x, -162, 1925, 18)
        yield panel(c.glass, 520, 18, 161, x, -184, 1925, 8)
    for side in (-1, 1):
        x = side * 1536
        yield B(c.rubber, 246, 236, 3412, x, -165, 0)
        yield B(amber, 48, 19, 2768, x, -288, 221)
        yield B(visor, 258, 296, 517, x, -198, 31)
        yield from row(5, 47, B(c.rubber, 31, 45, 478, x, -362, 49))
        yield B(amber, 129, 59, 312, side * 1727, -93, 1545)
        for z, paint in ((1598, c.green), (1736, c.red)):
            yield rod(slate, "y", 28, 109, side * 1727, -133, z - 12)
            yield rod(paint, "y", 23, 86, side * 1727, -158, z)
    yield B(c.rubber, 3371, 282, 287, y=-177, z=3326)
    yield B(amber, 1194, 18, 216, y=-72, z=3640, name="sign")
    yield B(slate, 3598, 444, 120, y=-142, z=3880, name="top")


def _siding():
    yield B(c.steel, 1800, 133, 4000)
    yield from row(10, 180, B(shell, 68, 43, 3940, y=-77, z=60))
    yield B(slate, 1800, 240, 440)
    yield B(turquoise, 1800, 178, 249, y=-22, z=3154)
    yield B(slate, 1800, 186, 120, z=3880, name="top")


def _lockers():
    yield B(slate, 1952, 653, 137)
    yield B(visor, 1928, 637, 1930, z=137)
    for col, x in enumerate((-735, -245, 245, 735)):
        if col == 2:
            yield B(turquoise, 440, 30, 779, x, -329, 159)
            yield B(slate, 440, 33, 592, x, -329, 956)
            yield B(visor, 355, 19, 276, x, -353, 1224, name="display")
            yield B(cyan, 186, 12, 39, x, -349, 1107)
            yield B(turquoise, 440, 30, 445, x, -329, 1571)
            continue
        for j in range(5):
            z = 162 + j * 378
            yield B(shell if (j + col) % 3 else indigo, 442, 33, 354, x, -329, z)
            yield B(slate, 51, 15, 119, x + 155, -349, z + 114)
            yield B(cyan, 27, 5, 14, x + 155, -358, z + 195)
            yield from row(3, 34, B(slate, 17, 6, 41, x - 139, -347, z + 254))
    yield B(turquoise, 1996, 844, 94, y=-60, z=2067, name="top")


def _crate():
    yield B(c.wood, 1036, 760, 36)
    yield B(c.wood, 976, 700, 662, z=36)
    yield B(c.wood, 1036, 760, 36, z=698)
    for x in (-469, 469):
        yield B(c.wood, 91, 760, 662, x, z=36)
    for y in (-359, 359):
        yield from row(5, 134, B(c.wood, 851, 36, 126, y=y, z=304), "z")
    for x in (-375, 375):
        yield B(slate, 58, 767, 744, x)
        yield B(c.steel, 64, 18, 72, x, -387, 207)
    yield B(shell, 294, 9, 202, y=-380, z=356, name="waybill")
    yield B(amber, 184, 10, 141, y=-380, z=109, name="handling")
    yield B(c.steel, 820, 35, 43, y=-374, z=643, name="grip")


def _designs():
    items = {}

    def add(name, category, parts, actions, marks=(), sites=(), grams=0):
        items[name] = c.Design(
            category,
            "transport" if category == "transit_stops" else "warehouse",
            tuple(actions.split()),
            grams,
            tuple(parts),
            (),
            None,
            tuple(sites),
            tuple(marks),
        )

    add(
        "ticket_machine",
        "transit_stops",
        _tickets(),
        "read pay collect",
        (
            Marking("header", "banner", "TICKETS", style="badge"),
            Marking("fare", "screen", "SINGLE   DAY PASS", style="display"),
        ),
        (pin("payment", "reader", "pay", (0, -1, 0)), pin("ticket", "slot", "collect", (0, -1, 0))),
    )
    add(
        "departure_board",
        "transit_stops",
        _routes(),
        "read navigate",
        (
            Marking("stop", "direction", "BAY  4", style="warning"),
            Marking("local", "first", "05   CENTRAL   3 min", style="display"),
            Marking("express", "second", "18   AIRPORT   7 min", style="display"),
        ),
        (pin("departures", "board", "read", (0, -1, 0)),),
    )
    add("street_lamp", "transit_stops", _lamp(), "illuminate")
    add(
        "dock_shutter",
        "dock_equipment",
        _bay(),
        "align unload",
        (Marking("header", "sign", "RECEIVING", style="warning"),),
        (pin("dock", "sign", "read", (0, -1, 0)),),
    )
    add("depot_cladding", "dock_equipment", _siding(), "partition")
    add(
        "collection_lockers",
        "dock_equipment",
        _lockers(),
        "read collect",
        (Marking("prompt", "display", "COLLECT", style="display"),),
        (pin("console", "display", "read", (0, -1, 0)),),
    )
    add(
        "banded_freight_crate",
        "dock_equipment",
        _crate(),
        "load transport",
        (
            Marking("shipping", "waybill", "AIR CARGO", style="carton"),
            Marking("care", "handling", "THIS WAY UP", style="warning"),
        ),
        grams=47200,
    )
    return items


SITE_EQUIPMENT = _designs()
