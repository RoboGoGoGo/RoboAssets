"""Ward furnishings. The bed rotates about the break between mattress sections."""

from math import cos, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel
from .robots.hardware import cyan, indigo, shell, slate, turquoise, visor

_sheet = c.Stock("textile", Finish((233, 239, 235), 0.87), 0.63)
_blanket = c.Stock("textile", Finish((81, 161, 165), 0.86), 0.63)
_curtain = c.Stock("textile", Finish((146, 199, 202), 0.87), 0.6)


def _caster(x, y, d):
    """Fork, stem and tire under a support at 1.5 times the wheel diameter."""
    yield rod(c.rubber, "x", d * 0.43, d, x, y)
    yield rod(c.steel, "x", d * 0.64, d * 0.6, x, y, d * 0.2)
    for sign in (-1, 1):
        yield B(slate, d * 0.12, d * 0.43, d * 0.72, x + sign * d * 0.285, y, d * 0.43)
    yield B(slate, d * 0.75, d * 0.7, d * 0.13, x, y, d * 1.1)
    yield rod(c.steel, "z", d * 0.31, d * 0.55, x, y, d * 1.19)


def _bed():
    for x in (-377, 377):
        for y in (-849, 849):
            yield from _caster(x, y, 124)
            yield B(turquoise, 74, 106, 24, x, y - 56, 153)
    yield panel(shell, 909, 1888, 125, 0, 0, 245, 47)
    yield B(slate, 562, 1221, 57, z=296)
    for y in (-501, 501):
        yield B(c.steel, 341, 265, 275, y=y, z=353)
        yield B(slate, 374, 299, 50, y=y, z=423)
    yield panel(slate, 1001, 2102, 92, 0, 0, 594, 23)
    yield B(c.steel, 934, 1070, 38, y=-481, z=640)
    yield B(_sheet, 936, 1070, 126, y=-481, z=678)
    yield B(_blanket, 949, 990, 51, y=-505, z=804)
    yield B(_sheet, 946, 126, 21, y=-81, z=854)
    for sign in (-1, 1):
        y = sign * 1093
        yield panel(shell, 1040, 88, 521, 0, y, 772, 41)
        yield panel(turquoise, 875, 17, 208, 0, y + sign * 43, 815, 8)
        yield panel(turquoise, 648, 22, 53, 0, y - sign * 43, 981, 9)
        for end in (-380, 380):
            yield rod(slate, "z", 370, 55, end, y, 507)
        x = sign * 503
        yield B(c.steel, 36, 1310, 61, x, 0, 607)
        for a in (-853, -102, 279, 920):
            yield B(shell, 46, 45, 323, x, a, 627)
        for a, length in ((-476, 842), (595, 733)):
            yield panel(shell, 58, length, 163, x, a, 910, 25)
            yield panel(turquoise, 14, length - 159, 77, x + sign * 26, a, 910, 6)
        yield B(shell, 30, 54, 161, x, 79, 659)
        yield rod(c.steel, "x", 52, 91, x, 79, 755)
    yield Motion(
        "backrest",
        (1, 0, 0),
        radians(64),
        14600,
        (
            B(turquoise, 325, 40, 29, 0, 1003, 646, "lift_bar"),
            B(c.steel, 927, 904, 38, 0, 537, 640, "head_deck"),
            B(_sheet, 933, 948, 126, 0, 559, 678, "head_cushion"),
            B(_sheet, 644, 336, 83, 0, 785, 804, "pillow"),
        ),
        4.5,
        (0, 79, 804),
    )


def _table():
    # C-shaped undercarriage clears the sleeping surface on the open side.
    for x in (-338, 338):
        for y in (-184, 184):
            yield from _caster(x, y, 61)
    yield from row(2, 368, B(slate, 759, 58, 51, z=91.5), "y")
    yield B(slate, 125, 383, 51, x=318, z=91.5)
    yield B(shell, 107, 169, 637, x=318, z=142.5)
    yield B(c.steel, 76, 147, 257, x=318, z=779.5)
    yield B(turquoise, 121, 186, 39, x=318, z=755)
    yield B(slate, 137, 283, 41, x=318, z=1011)
    yield panel(c.wood, 902, 535, 43, 0, 0, 1073.5, 18, "top")


def _screen():
    for x in (-755, 755):
        for y in (-217, 217):
            yield from _caster(x, y, 68)
        yield B(slate, 62, 516, 52, x, 0, 102)
        yield rod(c.steel, "z", 1691, 38, x, 0, 154)
        yield rod(turquoise, "z", 42, 45, x, 0, 1834)
    yield rod(c.steel, "x", 1527, 32, 0, 0, 1788)
    for n in range(18):
        x = (n - 8.5) * 80
        direction = 1 if n % 2 else -1
        yield rod(shell, "y", 64, 17, x, 0, 1797)
        yield B(shell, 13, 19, 77, x, -19, 1729)
        yield panel(_curtain, 101, 14, 1454, x, 0, 1012, 6, yaw=direction * 35)
        yield panel(_sheet, 101, 18, 94, x, 0, 1653, 7, yaw=direction * 35)
        yield panel(_blanket, 101, 18, 72, x, 0, 319, 7, yaw=direction * 35)


def _chair():
    # Spokes and segmented push rims leave the axle and footrests visible.
    for s in (-1, 1):
        x = 311 * s
        for i in range(24):
            a = radians(15 * i)
            for stock, r, t, h in (
                (c.rubber, 282.5, 38, 35),
                (c.steel, 258, 16, 19),
                (c.steel, 239, 12, 11),
            ):
                yield panel(
                    stock,
                    t,
                    0.273 * r,
                    h,
                    x + (42 * s if r == 239 else 0),
                    r * sin(a),
                    300 + r * cos(a),
                    min(t, h) * 0.41,
                    roll=-15 * i,
                )
            if i % 2 == 0:
                yield panel(
                    c.steel, 8, 7, 276, x, 131 * sin(a), 300 + 131 * cos(a), 3, roll=-15 * i
                )
            if i % 6 == 0:
                yield rod(c.steel, "x", 52, 16, x + 20 * s, 239 * sin(a), 292 + 239 * cos(a))
        yield rod(slate, "x", 102, 81, x - 26 * s, 0, 259.5)
        yield rod(c.steel, "x", 36, 49, x + 22 * s, 0, 275.5)
        yield from _caster(230 * s, -392, 118)
        yield B(c.steel, 34, 462, 43, 229 * s, -198, 188)
        yield B(c.steel, 31, 35, 617, 229 * s, 0, 224)
        yield B(c.steel, 31, 35, 295, 229 * s, -374, 177)
        yield rod(c.rubber, "y", 182, 39, 229 * s, 76, 818)
        yield rod(slate, "x", 47, 26, 252 * s, 0, 287)
        yield panel(c.steel, 31, 31, 310, 229 * s, -453, 284, 12, roll=-33)
        yield panel(slate, 187, 162, 23, 132 * s, -571, 138, 10)
        yield B(slate, 29, 347, 145, 240 * s, -196, 500)
        yield panel(indigo, 66, 437, 48, 240 * s, -181, 660, 21)
        yield B(c.steel, 34, 384, 47, 229 * s, -187, 437)
        yield panel(c.steel, 31, 31, 510, 0, -180, 321, 10, pitch=s * 62)
    yield panel(indigo, 456, 415, 73, 0, -189, 514, 29, "seat")
    yield panel(slate, 418, 58, 346, 0, -17, 668, 18)
    yield panel(indigo, 400, 39, 300, 0, -49, 687, 15)


def _monitor():
    for x in (-200, 200):
        for y in (-181, 181):
            yield from _caster(x, y, 70)
    yield from row(2, 400, B(slate, 77, 462, 59, z=105))
    yield B(slate, 439, 106, 57, z=110)
    yield rod(c.steel, "z", 1111, 75, z=167)
    yield B(shell, 211, 174, 293, y=8, z=754)
    yield from row(6, 22, B(slate, 121, 9, 5, y=-79, z=878), "z")
    yield panel(shell, 530, 135, 380, 0, 0, 1386, 36)
    yield B(visor, 461, 17, 292, -4, -69, 1235)
    for i, stock in enumerate((c.green, cyan, c.yellow)):
        z = 1470 - 91 * i
        for j in range(2):
            x = -171 + j * 128
            yield B(stock, 48, 4, 5, x - 7, -79, z)
            yield panel(stock, 5, 4, 35, x + 23, -79, z + 14, 1, pitch=22)
            yield panel(stock, 5, 4, 62, x + 39, -79, z + 2, 1, pitch=-18)
            yield panel(stock, 5, 4, 35, x + 57, -79, z - 14, 1, pitch=22)
            yield B(stock, 40, 4, 5, x + 83, -79, z)
        yield from row(3, 22, B(stock, 12, 5, 41, 149, -79, z - 19))
    yield from row(5, 41, rod(turquoise, "y", 14, 21, -48, -67, 1209))
    yield rod(slate, "y", 18, 36, 167, -68, 1203)


def _models():
    items = {}
    add = c.register(items, "clinic", "ward_equipment")
    add("adjustable_care_bed", 0, "raise lower position", *_bed())
    add("overbed_table", 9700, "move support", *_table())
    add("privacy_screen", 18600, "move partition", *_screen())
    add("manual_wheelchair", 18400, "transport park", *_chair())
    add("monitor_trolley", 19200, "move read", *_monitor())
    return items


WARD = _models()
