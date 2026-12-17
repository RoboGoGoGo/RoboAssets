"""Dry service bay for an inspection ROV, with separate lifting and test equipment."""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel
from .robots.hardware import amber, coral, cyan, shell, slate, visor

_navy = c.Stock("steel", Finish((26, 62, 88), 0.38, 0.22), 0.52)
_yellow = c.Stock("steel", Finish((242, 178, 24), 0.36, 0.2), 0.49)


def _cradle():
    # The two rails level with the sampling ledge match the ROV's skids.
    for x in (-309, 309):
        for y in (-341, 454):
            yield rod(c.rubber, "z", 39, 114, x, y)
            yield rod(c.steel, "z", 66, 58, x, y, 39)
            yield B(_navy, 73, 73, 451, x, y, 96)
            yield B(_yellow, 85, 85, 51, x, y, 154)
        yield B(_navy, 76, 950, 71, x, 41, 199)
        yield B(_navy, 74, 1119, 61, x, -58, 513)
        yield B(_yellow, 66, 291, 72, x, -489, 486)
    for y in (-341, 454):
        yield B(_navy, 711, 63, 92, 0, y, 457)
    for x in (-174, 174):
        yield B(_yellow, 130, 829, 48, x, 98, 540)
        yield B(c.rubber, 110, 815, 22, x, 98, 588)
    yield panel(slate, 703, 211, 49, 0, -535, 585.5, 12, "top")
    yield from row(2, 483, B(amber, 144, 8, 20, 0, -641, 577))
    yield B(slate, 551, 623, 25, 0, 0, 210)
    yield B(visor, 268, 18, 135, 0, -346, 343)
    yield from row(4, 44, rod(cyan, "y", 13, 20, 0, -359, 401))


def _sample():
    yield rod(slate, "z", 10, 65)
    yield rod(c.steel, "z", 15, 71, z=10)
    yield rod(_yellow, "z", 10, 51, z=25)
    yield B(c.steel, 32, 36, 75, 0, 0, 35, "grip")
    yield rod(c.iron, "z", 9, 55, z=110)
    yield rod(_yellow, "z", 13, 44, z=119)
    yield rod(visor, "z", 2, 18, z=132)


def _reel():
    yield panel(_navy, 876, 654, 62, 0, 0, 31, 18)
    for s in (-1, 1):
        x = 332 * s
        for angle in (-31, 31):
            yield panel(_navy, 47, 72, 477, x, -110 * angle / 31, 245, 13, roll=angle)
        yield rod(_navy, "x", 81, 139, x, 0, 379.5)
        yield rod(c.steel, "x", 67, 86, s * 367, 0, 406)
        yield rod(slate, "x", 27, 682, s * 253, 0, 108)
        yield rod(_yellow, "x", 9, 633, s * 269, 0, 132.5)
        for a in range(0, 360, 45):
            yield rod(
                slate, "x", 12, 88, 274 * s, 223 * sin(radians(a)), 405 + 223 * cos(radians(a))
            )
    yield rod(c.steel, "x", 740, 82, 0, 0, 408)
    yield rod(c.iron, "x", 497, 471, 0, 0, 213.5)
    yield from row(18, 26, rod(coral, "x", 24, 546, 0, 0, 176))
    yield panel(_navy, 131, 177, 240, 379, 0, 362, 29)
    yield from row(8, 17, B(visor, 7, 72, 8, 446, 0, 367), "z")
    yield B(slate, 684, 66, 67, 0, -317, 299)
    yield from row(2, 566, B(_navy, 49, 67, 259, 0, -305, 52))
    yield from row(2, 61, rod(c.steel, "z", 135, 37, 0, -326, 352))
    yield rod(coral, "y", 174, 20, 0, -304, 381)
    yield rod(slate, "y", 80, 41, 0, -398, 370.5)
    yield rod(c.steel, "y", 27, 28, 0, -446, 377)


def _boom():
    # Angular motion about the base pin. Cable and hook swing with the boom.
    yield B(_navy, 173, 83, 47, 174, -48, 1122, "pivot_handle")
    yield rod(_yellow, "z", 821, 250, 0, 0, 870)
    yield rod(_navy, "z", 54, 269, 0, 0, 898)
    yield panel(
        _yellow, 209, 179, hypot(489, 1104), 209, 0, 1871, 28, pitch=degrees(atan2(489, 1104))
    )
    yield panel(_yellow, 1317, 168, 189, 940, 0, 2408, 24)
    yield B(_navy, 347, 181, 111, 1428, 0, 2408)
    yield from row(2, 190, rod(_navy, "y", 27, 206, 1497, 0, 2318), "y")
    yield rod(c.steel, "y", 221, 77, 1497, 0, 2382.5)
    yield panel(_navy, 131, 310, 327, 170, 0, 1631, 23)
    yield rod(slate, "y", 364, 225, 248, 0, 1652)
    yield from row(9, 26, rod(c.steel, "y", 17, 202, 248, 0, 1663))
    yield panel(
        c.steel, hypot(1284, 622), 15, 15, 869, 0, 2075, 6, pitch=-degrees(atan2(622, 1284))
    )
    yield rod(c.iron, "z", 777, 17, 1510, 0, 1641)
    yield rod(_navy, "z", 142, 113, 1510, 0, 1557)
    yield B(_yellow, 38, 54, 83, 1510, 0, 1478)
    yield B(_yellow, 90, 54, 34, 1537, 0, 1451)
    yield B(_yellow, 28, 54, 53, 1570, 0, 1464)


def _davit():
    yield B(_navy, 531, 519, 55)
    yield rod(_yellow, "z", 111, 432, z=55)
    for i in range(8):
        a = i * pi / 4
        yield rod(c.steel, "z", 32, 36, 182 * sin(a), 182 * cos(a), 166)
    yield rod(_navy, "z", 658, 238, z=166)
    yield rod(c.steel, "z", 46, 234, z=824)
    yield Motion("slew", (0, 0, 1), radians(114), 52500, tuple(_boom()), 3.1, (0, 0, 870))


def _console():
    for s in (-1, 1):
        yield B(slate, 164, 679, 36, 492 * s, 0)
        yield B(_navy, 107, 294, 811, 492 * s, 100, 36)
        yield B(_navy, 73, 116, 711, 492 * s, 205, 835)
        yield B(amber, 109, 102, 98, 492 * s, 97, 801)
    yield panel(_navy, 1246, 664, 119, 0, 0, 868, 16, "top")
    yield B(slate, 1079, 88, 204, 0, 195, 1148)
    for x in (-293, 293):
        yield panel(slate, 571, 109, 457, x, 123, 1340, 24)
        yield B(visor, 532, 16, 389, x, 65, 1143)
        yield B(c.teal, 502, 7, 53, x, 54, 1461)
        yield from row(4, 57, B(shell, 39, 4, 11, x - 116, 50, 1481))
        yield from row(6, 61, B(slate, 3, 6, 266, x, 55, 1177))
        yield rod(slate, "z", 69, 111, x * 1.64, -146, 927)
        yield rod(c.steel, "z", 89, 26, x * 1.64, -146, 996)
        yield panel(slate, 58, 56, 86, x * 1.64, -146, 1087, 26)
    for j in range(11):
        yield B(cyan, 22, 17, 77 + 16 * j, -486 + 38 * j, 50, 1181)
    for r, stock in ((217, c.teal), (165, visor), (110, c.teal), (95, visor)):
        yield rod(stock, "y", r * 0.075, r, 303, 36 if r < 105 else 36 + r * 0.065, 1309 - r / 2)
    yield B(cyan, 16, 17, 16, 318, 27, 1338)
    yield panel(visor, 684, 211, 24, 0, -140, 939, 9)
    for y in (-202, -160, -118, -76):
        yield from row(13, 48, B(slate, 41, 27, 8, 0, y, 951))


def _marine():
    index = {}
    add = c.register(index, "marine", "marine_equipment")
    add("rov_service_cradle", 0, "support service", *_cradle())
    add("sampler_test_weight", 467, "grasp lift", *_sample())
    add("tether_reel", 0, "unwind connect", *_reel())
    add("launch_davit", 0, "swing hoist", *_davit())
    add("pilot_console", 0, "steer monitor", *_console())
    return index


MARINE_EQUIPMENT = _marine()
