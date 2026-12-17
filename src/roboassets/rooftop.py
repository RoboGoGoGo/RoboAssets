"""Service-roof equipment for visual inspections and a small aircraft landing deck."""

from math import cos, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, shell, slate, visor

_graphite = c.Stock("steel", Finish((47, 58, 66), 0.54, 0.23), 0.57)
_enamel = c.Stock("steel", Finish((212, 214, 203), 0.45, 0.19), 0.52)
_vermilion = c.Stock("steel", Finish((214, 71, 39), 0.38, 0.16), 0.51)


def _pad():
    for x in (-596, 596):
        for y in (-596, 596):
            yield rod(c.rubber, "z", 40, 163, x, y)
            yield rod(c.steel, "z", 49, 136, x, y, 40)
    yield panel(slate, 1410, 1410, 58, 0, 0, 105, 24)
    yield B(_graphite, 1382, 1382, 8, 0, 0, 134, "platform")
    # The skids of the inspection aircraft seat on the coplanar white strips.
    yield B(shell, 143, 73, 2, 0, 0, 142, "top")
    yield from row(2, 214, B(shell, 75, 439, 2, z=142))
    for i in range(32):
        a = radians(i * 11.25)
        yield panel(
            amber if i % 8 else shell, 78, 60, 4, 466 * sin(a), 466 * cos(a), 142, 1, yaw=-i * 11.25
        )
    for s in (-1, 1):
        for x in (-600, 600):
            yield B(shell, 122, 30, 3, x * 11 / 12, 619 * s, 141)
            yield B(shell, 30, 138, 3, x, 563 * s, 141)
            yield B(visor, 64, 104, 25, x, 423 * s, 133)
            yield B(cyan, 42, 61, 9, x, 423 * s, 158)
        yield from row(2, 1120, B(amber, 151, 8, 25, 0, 702 * s, 91))
        yield from row(2, 1120, B(amber, 8, 151, 25, 702 * s, 0, 91), "y")


def _fan(x):
    yield rod(slate, "z", 48, 616, x, 0, 1125)
    yield rod(visor, "z", 11, 562, x, 0, 1173)
    for i in range(7):
        a = 360 * i / 7
        yield panel(
            c.iron,
            223,
            81,
            27,
            x + 144 * cos(radians(a)),
            144 * sin(radians(a)),
            1199,
            12,
            yaw=a + 14,
        )
    yield rod(_graphite, "z", 58, 161, x, 0, 1175)
    yield rod(c.steel, "z", 9, 110, x, 0, 1233)
    for i in range(-5, 6):
        y = i * 44
        length = 2 * (281**2 - y**2) ** 0.5
        yield rod(c.steel, "x", length, 9, x, y, 1240)
    for i in (-1, 1):
        yield rod(slate, "y", 555, 13, x + 71 * i, 0, 1249)
        for s in (-1, 1):
            yield rod(c.steel, "z", 86, 19, x + 71 * i, s * 268, 1167)


def _cooler():
    for x in (-564, 564):
        yield B(c.rubber, 126, 782, 47, x, 0)
        yield B(c.steel, 96, 789, 80, x, 0, 47)
    yield panel(_graphite, 1512, 788, 81, 0, 0, 142, 21)
    yield B(slate, 1468, 730, 925, 0, 0, 174)
    for x in (-698, 698):
        for y in (-367, 367):
            yield B(_enamel, 111, 53, 966, x, y, 155)
        yield from row(11, 69, B(_enamel, 48, 592, 31, x * 1.06, 0, 602), "z")
    for s in (-1, 1):
        for i in range(21):
            yield panel(_enamel, 1017, 40, 22, -109, s * 378, 207 + i * 41, 9, roll=s * 14)
        yield B(_enamel, 225, 46, 929, 516, s * 378, 158)
        yield B(c.iron, 19, 19, 906, 396, s * 402, 180)
    yield B(visor, 146, 17, 224, 522, -404, 570)
    yield B(amber, 111, 6, 32, 522, -415, 721)
    yield from row(3, 31, rod(c.steel, "y", 9, 17, 522, -415, 602))
    yield panel(_enamel, 1544, 814, 98, 0, 0, 1090, 26)
    yield from _fan(-364)
    yield from _fan(364)


def _mast():
    yield B(_graphite, 446, 492, 31)
    for x in (-169, 169):
        for y in (-169, 169):
            yield rod(c.steel, "z", 39, 32, x, y, 31)
    yield rod(slate, "z", 315, 167, z=31)
    yield rod(c.steel, "z", 1831, 87, z=329)
    for z in (721, 1161, 2020):
        yield rod(_vermilion, "z", 88, 99, z=z)
    yield B(_graphite, 191, 212, 296, 0, -91, 837)
    yield panel(shell, 202, 64, 265, 0, -184, 987, 13)
    yield B(visor, 91, 11, 36, 0, -219, 1047)
    yield rod(slate, "x", 620, 45, 15, 0, 1806)
    yield rod(c.steel, "z", 243, 34, 287, 0, 1793)
    yield from row(5, 23, rod(shell, "z", 13, 149, 287, 0, 1951), "z")
    yield rod(visor, "z", 54, 122, -235, 0, 1843)
    yield rod(_enamel, "z", 21, 144, -235, 0, 1897)
    yield rod(c.steel, "z", 255, 47, z=2156)
    yield rod(_vermilion, "z", 96, 83, z=2300)
    for angle in (0, 120, 240):
        a = radians(angle)
        yield panel(c.iron, 187, 17, 19, 109 * cos(a), 109 * sin(a), 2345, 6, yaw=angle)
        yield panel(_graphite, 87, 79, 79, 207 * cos(a), 207 * sin(a), 2345, 35, yaw=angle)
    yield rod(slate, "z", 31, 64, z=2400)
    yield rod(c.red, "z", 65, 56, z=2430)


def _access():
    # A shallow stair enclosure with a clear 0.91 m outward-opening exit.
    yield B(_graphite, 1520, 1174, 102, 0, 0)
    yield B(_enamel, 1492, 74, 2194, 0, 540, 102)
    for s in (-1, 1):
        yield B(_enamel, 94, 1100, 2194, 701 * s, 0, 102)
        yield B(_enamel, 264, 93, 2194, s * 605, -510, 102)
        yield B(slate, 54, 72, 2110, s * 499, -571, 102)
        yield from row(4, 234, B(c.steel, 19, 18, 2120, 749 * s, 0, 128), "y")
    yield B(_enamel, 951, 80, 121, 0, -502, 2175)
    yield B(slate, 1064, 94, 68, 0, -545, 2211)
    yield B(_graphite, 1564, 1284, 104, 0, 0, 2296)
    yield B(c.steel, 1609, 1323, 45, 0, 0, 2400)
    yield B(slate, 1207, 167, 108, 0, -577, 2277)
    yield B(amber, 404, 9, 38, 0, -665, 2312)
    yield Motion(
        "exit_door",
        (0, 0, -1),
        radians(99),
        23500,
        (
            B(c.steel, 167, 28, 35, 294, -650, 1117, "handle"),
            rod(c.steel, "y", 75, 46, 359, -609, 1112),
            B(_vermilion, 910, 55, 2020, 0, -555, 121, "door"),
            B(_graphite, 377, 22, 515, 0, -586, 1435),
            B(visor, 313, 14, 445, 0, -604, 1470),
            B(slate, 820, 11, 141, 0, -588, 175),
            *row(2, 330, B(_enamel, 13, 21, 464, 0, -603, 1461)),
        ),
        4.7,
        (-455, -583, 0),
    )


def _rail():
    for x in (-612, 612):
        yield B(_graphite, 136, 163, 23, x, 0)
        yield B(c.steel, 48, 59, 1125, x, 0, 23)
        yield from row(2, 94, rod(visor, "z", 21, 21, x, 0, 23))
    yield B(slate, 1354, 52, 149, 0, 0, 39)
    yield B(c.steel, 1320, 44, 47, 0, 0, 568)
    yield rod(amber, "x", 1356, 61, 0, 0, 1111)
    yield from row(4, 253, B(amber, 60, 7, 35, 0, -29, 112))


def _roof():
    parts = {}
    add = c.register(parts, "infrastructure", "rooftop_equipment")
    add("drone_landing_deck", 0, "land launch", *_pad())
    add("condenser_unit", 0, "inspect ventilate", *_cooler())
    add("weather_mast", 0, "observe inspect", *_mast())
    add("roof_access", 0, "open close", *_access())
    add("roof_guardrail", 0, "partition", *_rail())
    return parts


ROOFTOP = _roof()
