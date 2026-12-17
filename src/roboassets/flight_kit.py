"""Portable ground equipment sized to the inspection aircraft's removable pack."""

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, shell, slate, visor


def _controller():
    yield panel(slate, 241, 119, 49, 0, 0, 34, 19)
    yield panel(shell, 236, 114, 26, 0, 0, 59, 12)
    yield panel(visor, 122, 78, 11, 0, 0, 74, 5, "screen")
    yield B(c.teal, 109, 47, 2, 0, 10, 79)
    yield B(cyan, 105, 3, 2, 0, 1, 81)
    yield B(cyan, 4, 28, 2, 0, 7, 81)
    yield from row(4, 25, B(shell, 13, 5, 1, 0, -25, 79))
    yield from row(5, 8, B(c.green, 5, 3, 2, 0, -45, 71))
    for s in (-1, 1):
        x = s * 92
        yield panel(c.rubber, 58, 117, 54, x, -19, 27, 22)
        yield rod(slate, "z", 14, 48, x, 16, 70)
        yield rod(visor, "z", 8, 31, x, 16, 80)
        yield rod(c.steel, "z", 18, 7, x, 16, 88)
        yield rod(c.rubber, "z", 8, 19, x, 16, 105)
        yield rod(slate, "z", 8, 15, x, -29, 70)
        yield rod(amber, "z", 4, 11, x, -29, 78)
        yield rod(slate, "x", 31, 30, x, 61, 31)
        yield panel(slate, 16, 28, 102, s * 50, 72, 83, 7, roll=-23)
        yield panel(visor, 17, 29, 15, s * 50, 93, 130, 6)
        yield rod(slate, "x", 29, 23, s * 50, 57, 31)


def _battery():
    yield panel(slate, 91, 126, 19, 0, 0, 9.5, 8, "shell")
    yield B(visor, 62, 86, 2, 0, 4, 19)
    yield from row(4, 13, B(cyan, 9, 5, 1, 0, 41, 21))
    yield rod(visor, "z", 2, 18, 0, 8, 21)
    yield rod(cyan, "z", 1, 8, 0, 8, 23)
    yield from row(5, 10, B(c.brass, 6, 11, 2, 0, -53, 18))


def _charger():
    yield panel(slate, 343, 177, 36, 0, 0, 18, 13)
    yield B(shell, 327, 166, 9, 0, 0, 36, "bed")
    for x in (-106, 0, 106):
        yield B(visor, 82, 15, 17, x, -73, 45)
        yield B(cyan, 49, 7, 3, x, -73, 61)
        yield B(slate, 82, 9, 19, x, 71, 45)
    yield from row(4, 106, B(slate, 9, 142, 18, z=45))
    yield from row(11, 11, B(visor, 6, 3, 15, y=-88, z=13))
    yield B(visor, 32, 6, 12, 105, -86, 17)


def _stand():
    for x in (-433, 433):
        for s in (-1, 1):
            yield B(c.rubber, 72, 94, 20, x, s * 217)
            yield panel(c.steel, 36, 39, 865, x + s * 20, 0, 394, 14, roll=s * 30)
        yield rod(visor, "x", 95, 55, x, 0, 366.5)
        yield rod(c.steel, "x", 102, 33, x, 0, 377)
    yield from row(2, 432, B(slate, 1009, 71, 43, z=764), "y")
    yield panel(shell, 1058, 577, 44, 0, 0, 827, 16, "top")
    yield rod(c.steel, "x", 878, 24, 0, 0, 382)
    yield B(visor, 143, 13, 21, 0, -286, 817)
    yield from row(4, 19, B(amber, 9, 4, 13, 0, -293, 821))


def _models():
    models = {}
    add = c.register(models, "inspection", "flight_equipment")
    add("drone_controller", 788, "hold pilot inspect", *_controller())
    add("flight_battery", 254, "insert charge", *_battery())
    add("three_bay_charger", 1270, "charge", *_charger())
    add("folding_field_table", 0, "support", *_stand())
    return models


FLIGHT_KIT = _models()
