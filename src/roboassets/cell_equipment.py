"""Bolted automation cell furniture and control stations.

The load surface is unobstructed across the full machine footprint. Controls
and indicators are visual targets. There is no electrical or safety simulation.
"""

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, cylinder, pin, shell, slate, stop, turquoise, visor

DECK_HEIGHT = 680


def _plinth():
    for x in (-567, 567):
        for y in (-485, 485):
            yield rod(c.rubber, "z", 20, 123, x, y)
            yield rod(c.steel, "z", 76, 54, x, y, 20)
            yield B(c.iron, 136, 138, 40, x, y, 70)
    yield B(slate, 1295, 1115, 515, z=110)
    yield from row(2, 623, B(shell, 609, 32, 458, y=-567, z=146))
    yield from row(2, 106, B(slate, 29, 37, 124, y=-592, z=385))
    for x in (-414, 414):
        yield from row(5, 22, B(c.iron, 233, 9, 10, x, -583, 259), "z")
    for x in (-642, 642):
        yield B(turquoise, 22, 996, 363, x, 4, 206)
        yield from row(8, 71, B(slate, 10, 38, 152, x * 1.017, 4, 305), "y")
    yield B(turquoise, 1332, 1174, 21, z=625)
    yield B(c.steel, 1360, 1200, DECK_HEIGHT - 646, z=646, name="top")


def _operator():
    yield B(slate, 458, 375, 31)
    yield B(c.steel, 190, 154, 63, z=31)
    yield B(shell, 165, 137, 901, z=94)
    yield B(slate, 109, 10, 801, y=-70, z=149)
    yield B(turquoise, 31, 7, 725, y=-75, z=187)
    for x in (-183, 183):
        for y in (-154, 154):
            yield rod(c.steel, "z", 14, 29, x, y, 31)
    yield panel(slate, 525, 367, 92, 0, -65, 1031, 18)
    yield B(shell, 503, 327, 10, y=-60, z=1077)
    yield from stop(176, -151, 1087)
    for i, paint in enumerate((c.red, c.green, cyan)):
        x = -172 + i * 82
        yield rod(visor, "z", 12, 52, x, -158, 1087)
        yield rod(paint, "z", 14, 39, x, -158, 1099)
    yield B(c.steel, 109, 97, 211, y=39, z=1087)
    yield panel(slate, 540, 100, 391, 0, 15, 1431, 24)
    yield B(visor, 494, 11, 310, y=-40, z=1281, name="monitor")
    yield B(cyan, 183, 4, 23, -110, -47, 1521)
    for i, w in enumerate((180, 272, 145, 237)):
        z = 1471 - i * 46
        yield B(turquoise, w, 5, 16, w / 2 - 202, -47, z)
        yield rod(amber if i == 2 else cyan, "y", 5, 18, 183, -47, z)
    yield rod(c.steel, "z", 212, 24, 226, 19, 1618)
    for i, paint in enumerate((c.green, amber, c.red)):
        z = 1825 + i * 53
        yield rod(slate, "z", 9, 62, 226, 19, z)
        yield cylinder(f"lamp_{i}", paint, "z", 44, 58, 226, 19, z + 9)
    yield rod(slate, "z", 12, 63, 226, 19, 1984)


def _screen():
    for x in (-701, 701):
        yield B(slate, 188, 390, 21, x)
        yield B(amber, 57, 57, 1883, x, z=21)
        for y in (-147, 147):
            yield rod(c.steel, "z", 12, 34, x, y, 21)
        for z in (176, 1680):
            yield B(slate, 82, 83, 114, x, z=z)
            yield rod(c.steel, "y", 12, 25, x, -43, z + 44)
    yield from row(2, 1664, B(amber, 1350, 51, 43, z=989), "z")
    yield B(c.glass, 1348, 8, 1621, z=200)
    yield from row(2, 40, B(amber, 1347, 16, 65, z=863), "y")
    yield from row(10, 129, panel(slate, 53, 4, 58, 0, -29, 895, 1, pitch=-22))


CELL_EQUIPMENT = {
    "robot_cell_plinth": c.Design(
        "cell_equipment",
        "assembly",
        ("mount", "support"),
        0,
        tuple(_plinth()),
        (),
        None,
        (pin("mount", "top", "mount support"),),
    ),
    "operator_pedestal": c.Design(
        "cell_equipment",
        "assembly",
        ("read", "control"),
        0,
        tuple(_operator()),
        (),
        None,
        (pin("stop", "mushroom", "press"), pin("display", "monitor", "read", (0, -1, 0))),
    ),
    "cell_screen": c.Design(
        "cell_equipment",
        "assembly",
        ("partition",),
        0,
        tuple(_screen()),
        (),
        None,
    ),
}
