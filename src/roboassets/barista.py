"""Café millwork, coffee service and loose tools in millimetres."""

from dataclasses import replace
from math import cos, degrees, hypot, pi, sin

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .finishes import STONE
from .model import Finish
from .robots.bodywork import casing, panel
from .robots.hardware import cyan, cylinder, pin, visor

_walnut = c.Stock("wood", Finish((125, 75, 48), 0.45, 0, "oak"), 0.57)
_oak = c.Stock("wood", Finish((209, 154, 93), 0.53, 0, "oak"), 0.53)
_counter = c.Stock("stone", STONE, 0.52)
_enamel = c.Stock("steel", Finish((24, 91, 84), 0.25, 0.18), 0.38)
_coffee = c.Stock("food", Finish((88, 49, 27), 0.8), 0.56)
_chalk = c.Stock("wood", Finish((41, 52, 55), 0.96), 0.62)
_russet = c.Stock("steel", Finish((188, 66, 33), 0.35, 0.28), 0.41)
_cork = c.Stock("wood", Finish((194, 142, 84), 0.88), 0.75)


def _bar():
    # A solid worktop on a recessed plinth. Vertical flutes wrap the ends.
    yield panel(c.iron, 2420, 888, 98, 0, 0, 49, 21)
    yield panel(_walnut, 2520, 970, 754, 0, 0, 475, 43)
    for y in (-485, 485):
        yield from row(34, 70, panel(_oak, 51, 30, 714, 0, y, 475, 11))
        yield B(c.brass, 2450, 16, 24, 0, y * 1.02, 97)
        yield B(c.brass, 2450, 16, 24, 0, y * 1.02, 829)
    for s in (-1, 1):
        yield from row(12, 70, panel(_oak, 30, 51, 714, 1260 * s, 0, 475, 11), "y")
        yield B(_enamel, 40, 900, 36, 1260 * s, 0, 847)
    yield panel(_enamel, 2580, 1010, 24, 0, 0, 864, 11)
    yield panel(_counter, 2660, 1100, 36, 0, 0, 894, 16, "top")
    for x in (-990, 0, 990):
        yield rod(c.brass, "y", 119, 32, x, -542, 177)
    yield rod(c.brass, "x", 2370, 44, 0, -600, 171)
    for x in (-1185, 1185):
        yield rod(_walnut, "x", 14, 50, x, -600, 168)


def _dresser():
    yield B(c.iron, 1820, 524, 90)
    yield B(_walnut, 1930, 594, 754, 0, 0, 90)
    for x in (-705, -235, 235, 705):
        yield panel(_enamel, 458, 32, 714, x, -309, 465, 14)
        yield rod(c.brass, "y", 26, 22, x, -338, 733)
        yield rod(_oak, "y", 15, 38, x, -353, 725)
    yield panel(_counter, 2000, 688, 40, 0, 0, 864, 17, "top")
    yield B(_walnut, 1930, 42, 1196, 0, 286, 884)
    for x in (-929, 929):
        yield panel(_oak, 58, 335, 1196, x, 145, 1482, 16)
    for level in (1270, 1640, 2020):
        yield B(_oak, 1800, 286, 36, 0, 122, level)
        yield B(c.brass, 1800, 14, 20, 0, -28, level + 5)
        for x in (-720, 720):
            yield rod(c.brass, "z", 45, 16, x, 6, level + 36)
        yield rod(c.brass, "x", 1456, 13, 0, 6, level + 75)


def _table():
    yield rod(c.rubber, "z", 14, 490)
    yield rod(_enamel, "z", 36, 492, z=14)
    yield rod(c.brass, "z", 93, 178, z=50)
    yield rod(_enamel, "z", 531, 109, z=143)
    yield rod(c.brass, "z", 42, 156, z=649)
    yield rod(_walnut, "z", 26, 688, z=691)
    yield rod(c.brass, "z", 13, 760, z=717)
    yield cylinder("top", _oak, "z", 35, 762, 0, 0, 730)


def _gauge(x, y, z):
    yield rod(c.brass, "y", 16, 71, x, y, z - 35.5)
    yield rod(c.porcelain, "y", 4, 59, x, y - 10, z - 29.5)
    for i in range(-3, 4):
        a = i * pi / 5
        yield panel(
            _russet if i > 1 else c.iron,
            3,
            2,
            8,
            x + 23 * sin(a),
            y - 13,
            z + 23 * cos(a),
            0.85,
            pitch=degrees(a),
        )
    yield panel(c.red, 3, 2, 23, x + 5, y - 15, z + 9, 0.9, pitch=29)
    yield rod(c.iron, "y", 5, 8, x, y - 16, z - 4)


def _machine():
    for y in (-184, 184):
        yield from row(2, 570, rod(c.rubber, "z", 34, 63, 0, y))
    yield panel(_enamel, 685, 480, 75, 0, 0, 71.5, 28)
    yield panel(c.steel, 600, 278, 13, 0, -99, 115.5, 5, "drip_tray")
    yield from row(24, 24, panel(c.iron, 10, 241, 3, 0, -99, 123.5, 1.4))
    yield panel(c.steel, 630, 143, 270, 0, 127, 240, 14)
    yield panel(visor, 582, 32, 161, 0, 52, 227, 10)
    for x in (-313, 313):
        yield panel(_enamel, 78, 251, 327, x, 110, 259, 35)
        yield from row(5, 30, B(c.iron, 6, 14, 128, x / 313 * 352, 98, 182), "y")
    yield panel(_enamel, 721, 430, 149, 0, 15, 398.5, 45)
    yield panel(c.brass, 706, 417, 12, 0, 15, 466, 5)
    yield panel(c.steel, 648, 378, 14, 0, 15, 479, 6, "top")
    # Three-sided cup rail and two complete brew groups.
    for x in (-305, 305):
        for y in (-133, 180):
            yield rod(c.steel, "z", 54, 14, x, y, 486)
        yield rod(c.steel, "y", 331, 15, x, 23, 527)
    yield rod(c.steel, "x", 620, 15, 0, 179, 527)
    yield from _gauge(0, -206, 402)
    for x in (-135, 135):
        yield rod(c.iron, "z", 24, 121, x, -106, 300)
        yield rod(c.steel, "z", 39, 107, x, -106, 261)
        yield rod(c.brass, "z", 12, 114, x, -106, 254)
        yield cylinder("left_head" if x < 0 else "right_head", c.steel, "z", 26, 88, x, -106, 228)
        yield from row(2, 39, rod(c.steel, "z", 24, 16, x, -106, 204))
        yield rod(c.steel, "y", 93, 21, x, -190, 248)
        yield rod(_walnut, "y", 131, 34, x, -296, 241)
        yield rod(c.brass, "y", 10, 36, x, -359, 240)
        yield panel(visor, 151, 15, 52, x, -201, 403, 7)
        yield from row(4, 32, rod(c.steel, "y", 8, 22, x, -212, 392))
        yield from row(4, 32, rod(cyan, "y", 3, 10, x, -217, 398))
    for s in (-1, 1):
        x = 280 * s
        yield rod(c.brass, "y", 33, 63, x, -210, 367)
        yield rod(_walnut, "y", 51, 52, x, -244, 372)
        yield rod(c.steel, "z", 42, 24, x, -125, 282)
        yield panel(c.steel, 14, 14, hypot(118, 72), x, -161, 225, 6, roll=-31.4)
        yield rod(c.rubber, "z", 35, 22, x, -196, 144)
        yield rod(c.steel, "z", 14, 17, x, -196, 130)


def _grinder():
    yield panel(c.rubber, 219, 341, 22, 0, 0, 11, 10)
    yield panel(_russet, 226, 348, 41, 0, 0, 42.5, 19)
    yield rod(c.iron, "z", 9, 135, 0, -92, 63)
    yield panel(_russet, 191, 154, 317, 0, 81, 210, 51)
    yield rod(_russet, "z", 159, 227, 0, 6, 280)
    yield rod(visor, "z", 24, 222, 0, 6, 439)
    for i in range(24):
        a = pi * i / 12
        yield panel(c.steel, 4, 6, 17, 110 * sin(a), 6 - 110 * cos(a), 450, 1.8, yaw=degrees(a))
    yield rod(c.brass, "z", 11, 208, 0, 6, 463)
    yield rod(c.steel, "z", 27, 101, 0, 6, 474)
    yield rod(c.glass, "z", 32, 156, 0, 6, 501)
    yield rod(_coffee, "z", 116, 186, 0, 6, 533)
    # Show the fill line within the dark hopper.
    for i in range(24):
        a = 2 * pi * i / 24
        yield casing(
            _coffee if i % 3 else _walnut,
            "ellipsoid",
            (23, 14, 15),
            (88 * cos(a), 6 + 88 * sin(a), 648 + 2 * cos(5 * a)),
            (0.24 * i, 0, a + pi / 2),
            0,
            "",
        )
    yield rod(c.glass, "z", 38, 188, 0, 6, 649)
    for x in (-68, 68):
        yield rod(c.steel, "z", 154, 7, x, -60, 533)
    yield rod(visor, "z", 19, 209, 0, 6, 687)
    yield panel(visor, 112, 37, 85, 0, -107, 348, 15, roll=12)
    yield panel(cyan, 66, 4, 19, 0, -126, 364, 1, roll=12)
    yield from row(3, 24, rod(c.steel, "y", 11, 15, 0, -127, 316))
    yield rod(c.steel, "z", 61, 57, 0, -84, 222)
    yield cylinder("chute", visor, "z", 23, 44, 0, -84, 199)
    yield panel(c.steel, 109, 51, 10, 0, -14, 152, 4)
    yield from row(2, 96, panel(c.steel, 11, 85, 12, 0, -80, 152, 4), "x")


def _tamper():
    yield rod(c.steel, "z", 13, 58)
    yield rod(c.brass, "z", 6, 49, z=13)
    yield rod(c.iron, "z", 32, 18, z=19)
    yield rod(_walnut, "z", 37, 32, z=31)
    yield casing(_walnut, "ellipsoid", (54, 54, 45), (0, 0, 72), (0, 0, 0), 0, "palm")
    yield rod(c.brass, "z", 4, 18, z=92)


def _filter():
    yield rod(c.steel, "z", 8, 63)
    yield rod(c.steel, "z", 13, 72, z=8)
    yield rod(c.brass, "z", 4, 78, z=21)
    yield rod(c.iron, "z", 2, 60, z=25)
    for r, n in ((0, 1), (8, 6), (16, 12), (23, 18)):
        for i in range(n):
            a = 2 * pi * i / n
            yield rod(c.steel, "z", 1, 3, r * cos(a), r * sin(a), 27)
    yield rod(c.steel, "y", 47, 16, 0, -56, 6)
    yield rod(c.brass, "y", 8, 24, 0, -79, 2)
    yield cylinder("grip", _walnut, "y", 121, 28, 0, -143, 0)
    yield rod(c.brass, "y", 6, 28, 0, -206, 0)
    yield from row(2, 78, B(c.steel, 13, 18, 6, 0, 0, 16))


def _knock():
    yield panel(c.rubber, 194, 185, 15, 0, 0, 7.5, 7)
    yield panel(c.steel, 194, 185, 9, 0, 0, 19.5, 4)
    for s in (-1, 1):
        yield panel(_enamel, 12, 182, 127, s * 91, 0, 85, 5)
        yield panel(_enamel, 171, 12, 127, 0, s * 85, 85, 5)
        yield rod(c.brass, "x", 10, 28, s * 98, 0, 113)
    yield cylinder("bar", c.rubber, "x", 176, 31, 0, 0, 111.5)


def _scale():
    yield panel(c.rubber, 161, 207, 8, 0, 0, 4, 3)
    yield panel(c.iron, 166, 214, 20, 0, 0, 18, 9)
    yield panel(visor, 84, 31, 3, 0, -82, 29, 1)
    for x in (-22, -6, 17):
        for s in (-1, 1):
            yield B(cyan, 2, 17, 1, x + s * 5, -82, 30.5)
            yield B(cyan, 9, 2, 1, x, -82 + s * 8, 30.5)
    yield rod(cyan, "z", 1, 3, 5, -90, 30.5)
    yield from row(2, 121, rod(c.steel, "z", 5, 21, 0, -82, 28))
    yield panel(c.rubber, 160, 153, 9, 0, 19, 32.5, 4, "weighing_pad")
    yield from row(11, 13, B(c.iron, 8, 144, 3, 0, 19, 37))


def _stand():
    yield rod(_enamel, "z", 13, 222)
    yield rod(c.brass, "z", 79, 47, z=13)
    yield rod(c.brass, "z", 8, 451, z=92)
    yield cylinder("lower_plate", c.porcelain, "z", 14, 459, 0, 0, 100)
    yield rod(_walnut, "z", 228, 37, z=114)
    yield rod(c.brass, "z", 8, 337, z=342)
    yield cylinder("upper_plate", c.porcelain, "z", 14, 345, 0, 0, 350)
    yield rod(c.brass, "z", 104, 20, z=364)
    yield rod(_walnut, "y", 19, 54, 0, 0, 453)
    yield rod(c.brass, "y", 24, 31, 0, 0, 465)


def _board():
    # A-frame menu with a brass cup silhouette on a chalk panel.
    for s in (-1, 1):
        for x in (-302, 302):
            yield panel(_oak, 49, 42, 1078, x, s * 110, 535, 8, roll=s * 10)
            yield panel(c.rubber, 57, 58, 21, x, s * 203, 3, 6)
        yield panel(_walnut, 569, 50, 57, 0, s * 182, 144, 9, roll=s * 10)
    yield rod(c.brass, "x", 671, 42, 0, 0, 1038)
    for x in (-304, 304):
        yield B(c.brass, 13, 294, 27, x, 0, 322)

    def front(stock, w, h, x, z, raise_mm=0):
        return panel(
            stock,
            w,
            20 if not raise_mm else 5,
            h,
            x,
            -110 + (z - 535) * 0.176327 - raise_mm,
            z,
            1.5,
            roll=-10,
        )

    yield front(_chalk, 568, 799, 0, 584)
    yield front(_oak, 574, 39, 0, 985)
    yield front(_oak, 574, 47, 0, 180)
    yield front(c.brass, 162, 92, -6, 793, 12)
    yield front(c.brass, 232, 11, -6, 729, 12)
    for z in (775, 825):
        yield front(c.brass, 44, 9, 95, z, 12)
    yield front(c.brass, 10, 56, 117, 800, 12)
    for x in (-47, 0, 47):
        yield front(c.linen, 9, 48, x, 894, 12)
    for i, length in enumerate((234, 184, 267, 214, 122)):
        z = 622 - i * 74
        yield front(c.linen, length, 16, length / 2 - 224, z, 12)
        yield front(c.linen, length * 0.69, 6, length * 0.345 - 224, z - 20, 12)
        yield front(c.brass, 57, 15, 186, z, 12)


def _barista():
    index = {}
    add = c.register(index, "cafe", "coffee_equipment")
    add("espresso_island", 0, "mount serve", *_bar())
    add("backbar_dresser", 0, "store display", *_dresser())
    add("bistro_table", 0, "serve clear", *_table())
    add("twin_group_espresso_machine", 0, "brew steam", *_machine())
    add("burr_coffee_grinder", 0, "grind dispense", *_grinder())
    add("espresso_tamper", 426, "grasp press", *_tamper())
    add("bottomless_portafilter", 374, "grasp twist", *_filter())
    add("barista_knock_box", 777, "knock empty", *_knock())
    add("espresso_scale", 335, "weigh tare", *_scale())
    add("patisserie_stand", 1980, "arrange display", *_stand())
    add("pavement_menu", 6300, "move display", *_board())
    add(
        "cork_coaster",
        47,
        "place serve",
        rod(c.rubber, "z", 3, 123),
        rod(c.brass, "z", 6, 129, z=3),
        cylinder("cork", _cork, "z", 3, 125, 0, 0, 9),
    )
    for name, sites in {
        "twin_group_espresso_machine": tuple(
            pin(side + "_group", side + "_head", "brew", (0, 0, -1)) for side in ("left", "right")
        ),
        "burr_coffee_grinder": (pin("outlet", "chute", "dispense", (0, 0, -1)),),
        "barista_knock_box": (pin("strike", "bar", "knock"),),
        "espresso_tamper": (pin("palm", "palm", "press"),),
        "bottomless_portafilter": (pin("handle", "grip", "grasp twist", (0, 0, 0)),),
        "cork_coaster": (pin("seat", "cork", "place serve"),),
    }.items():
        index[name] = replace(index[name], sites=sites)
    return index


BARISTA = _barista()
