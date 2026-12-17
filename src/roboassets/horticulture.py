"""Glasshouse crops, cultivation fixtures and produce-handling supplies."""

from dataclasses import replace
from math import atan2, cos, hypot, pi, sin

from . import construction as c
from .construction import Block as B
from .construction import rim, rod, row
from .model import Finish
from .robots.bodywork import casing, panel, rotation
from .robots.hardware import cyan, cylinder, pin, shell, slate, visor

_dirt = c.Stock("soil", Finish((83, 59, 40), 0.96), 0.75)
_foliage = c.Stock("plant", Finish((50, 115, 60), 0.69), 0.67)
_sprout = c.Stock("plant", Finish((115, 167, 66), 0.58), 0.58)
_rib = c.Stock("plant", Finish((76, 137, 57), 0.74), 0.51)
_tomato = c.Stock("food", Finish((218, 54, 28), 0.31), 0.57)
_unripe = c.Stock("food", Finish((160, 184, 54), 0.37), 0.61)
_squash = c.Stock("food", Finish((234, 151, 39), 0.47), 0.6)
_forest = c.Stock("steel", Finish((37, 95, 78), 0.33, 0.29), 0.51)
_moss = c.Stock("polymer", Finish((104, 154, 94), 0.38), 0.56)
_terra = c.Stock("ceramic", Finish((186, 93, 54), 0.82), 0.66)
_crate = c.Stock("polymer", Finish((245, 166, 45), 0.53), 0.62)
_plexi = c.Stock("glass", Finish((168, 205, 205), 0.18, 0.16), 0.42)


def _leaf(stock, root, width, length, height, azimuth, rise=0, twist=0):
    angles = (rise, twist, azimuth)
    center = root + rotation(angles)[:, 1] * length / 2
    return casing(stock, "leaf", (width, length, height), tuple(center.tolist()), angles, 0, "")


def _stem(start, end, d, stock=_rib):
    dx, dy, dz = (b - a for a, b in zip(start, end, strict=True))
    angles = (-atan2(hypot(dx, dy), dz), 0, atan2(-dx, dy))
    center = tuple((a + b) / 2 for a, b in zip(start, end, strict=True))
    return casing(
        stock, "cylinder", (d, d, hypot(dx, dy, dz) + d * 0.5), center, angles, d * 0.17, ""
    )


def _fruit():
    # The flattened blossom end gives a stable seat on the picking sling.
    yield rod(_tomato, "z", 2, 19)
    yield casing(_tomato, "ellipsoid", (80, 78, 76), (0, 0, 38), (0, 0, 0), 0, "fruit")
    for i in range(5):
        a = 2 * pi * i / 5
        yield _leaf(_foliage, (0, 0, 76), 15, 29, 5, a, -0.29)
    yield rod(_rib, "z", 9, 16, 0, 0, 68)
    yield _stem((0, 0, 75), (6, 0, 90), 6)
    yield casing(_rib, "ellipsoid", (7, 7, 7), (6, 0, 90), (0, 0, 0), 0, "")


def _lug():
    # The gripper clears the two short sidewalls at its lowest placement.
    yield panel(_crate, 258, 302, 16, 0, 0, 8, 6, "floor")
    for s in (-1, 1):
        yield B(_crate, 11, 294, 73, s * 123, 0, 16)
        for y in range(-120, 139, 40):
            yield panel(_crate, 9, 11, 83, s * 128, y, 48, 4)
        yield panel(_crate, 224, 10, 35, 0, s * 144, 33.5, 4)
        for x in (-88, 88):
            yield B(_crate, 60, 10, 42, x, s * 144, 51)
    yield from rim(_crate, 266, 308, 15, 18, z=89)
    yield B(c.white, 71, 3, 24, 0, -150, 31)


def _vine(x, i):
    yield rod(_foliage, "z", 1267, 22, x, 68, 723)
    yield rod(_forest, "z", 1360, 14, x + 21, 91, 715)
    for z in (908, 1368, 1740):
        yield panel(_moss, 57, 46, 16, x + 10, 80, z, 7)
    for j in range(8):
        a = pi * 0.73 + j * 2.39996 + i * 0.43
        root = (x, 68, 829 + j * 151)
        end = (x - 84 * sin(a), 68 + 84 * cos(a), root[2] + 55)
        yield _stem(root, end, 9)
        yield _leaf(
            (_foliage, _rib, _sprout)[(j + i) % 3],
            end,
            142 - (j % 3) * 7,
            193 + 29 * (j % 3),
            39,
            a,
            0.04 * j - 0.2,
            0.28 * (j % 3 - 1),
        )
        if j != 3:
            yield _leaf(_foliage, end, 90, 161, 38, a + 0.96, 0.21, -0.43)
    for level, color, s in ((1236, _tomato, 1), (1594, _unripe, -1)):
        node = (x + 73 * s, -74, level)
        yield _stem((x, 68, level + 48), node, 10)
        for k in (-1, 1):
            cx, z = x + 73 * s + k * 39, level - 64 + 15 * k
            yield _stem(node, (cx, -91, z + 21), 7)
            yield casing(color, "ellipsoid", (73, 70, 63), (cx, -91, z), (0, 0, 0), 0, "")
            yield rod(_foliage, "z", 9, 24, cx, -91, z + 28)


def _row():
    for x in (-657, 657):
        for y in (-173, 173):
            yield B(_forest, 115, 109, 28, x, y)
            yield B(c.steel, 50, 49, 568, x, y, 28)
        yield B(_forest, 55, 484, 63, x, 0, 484)
        yield B(_forest, 56, 57, 1587, x, 214, 521)
    yield panel(_forest, 1465, 514, 125, 0, 0, 604, 23)
    yield panel(shell, 1456, 548, 59, 0, 0, 690, 18)
    yield B(_dirt, 1385, 406, 11, 0, 0, 719.5)
    yield panel(_forest, 1448, 81, 77, 0, 206, 2105, 14, "top")
    for z in (954, 1360, 1820):
        yield rod(c.steel, "x", 1330, 12, 0, 214, z)
    yield rod(c.iron, "x", 1412, 22, 0, -146, 725)
    for i, x in enumerate((-425, 0, 425)):
        yield rod(c.iron, "y", 169, 10, x, -64, 734)
        yield rod(c.brass, "z", 33, 26, x, -14, 725)
        yield from _vine(x, i)
    # The mature fruit sits on a flexible sling clipped to the trellis.
    yield _stem((0, 68, 1031), (0, -168, 977), 12)
    yield _stem((0, -168, 977), (0, -310, 1003), 11, _moss)
    yield cylinder("sling", _moss, "z", 9, 61, 0, -310, 1003)
    yield _leaf(_sprout, (0, -184, 983), 68, 103, 19, 1.8, -0.27, 0.26)
    yield _leaf(_foliage, (0, -184, 983), 71, 115, 21, -1.8, -0.38, -0.19)


def _seedlings():
    yield panel(c.iron, 488, 323, 21, 0, 0, 10.5, 9)
    yield from rim(_forest, 488, 323, 58, 9, z=21)
    for i in range(4):
        for j in range(3):
            x, y = (i - 1.5) * 113, (j - 1) * 102
            yield panel(_terra, 91, 89, 71, x, y, 56.5, 16)
            yield B(_dirt, 77, 75, 7, x, y, 92)
            yield rod(_rib, "z", 40, 5, x, y, 98)
            for n in range(3):
                yield _leaf(
                    (_foliage, _sprout, _rib)[n],
                    (x, y, 126),
                    31,
                    50 + 6 * n,
                    12,
                    i + j * 0.6 + n * 2.1,
                    n * 0.23 + 0.17,
                )


def _basil():
    yield rod(_terra, "z", 27, 119)
    yield rod(_terra, "z", 103, 146, z=27)
    yield rod(_terra, "z", 33, 164, z=113)
    yield rod(_dirt, "z", 9, 144, z=146)
    for i in range(5):
        a = 2 * pi * i / 5
        high = 328 + 16 * i
        end = (42 * cos(a), 42 * sin(a), high)
        yield _stem((12 * cos(a), 12 * sin(a), 148), end, 6)
        for j in range(4):
            yield _leaf(
                (_foliage, _rib, _sprout)[j % 3],
                (end[0], end[1], high - 98 + j * 31),
                63 - j * 5,
                102 - j * 9,
                18,
                a + (pi if j % 2 else 0),
                j * 0.22,
                0.29 * (j - 1),
            )


def _lettuce():
    yield rod(_sprout, "z", 28, 94)
    for tier, n in enumerate((10, 7, 5)):
        for i in range(n):
            a = i * 2 * pi / n + tier * 0.75
            yield _leaf(
                (_foliage, _rib, _sprout)[tier],
                (0, 0, 22),
                125 - 22 * tier,
                176 - 21 * tier,
                39,
                a,
                0.24 + tier * 0.51 + 0.11 * sin(i),
                0.26 * cos(i),
            )


def _bench():
    for x in (-751, 751):
        for y in (-312, 312):
            yield B(c.rubber, 95, 95, 36, x, y)
            yield B(_forest, 52, 52, 826, x, y, 36)
        yield B(c.steel, 46, 680, 56, x, 0, 150)
        yield B(_forest, 63, 63, 1134, x, 315, 842)
    yield B(c.steel, 1450, 576, 24, 0, 0, 182)
    yield panel(_moss, 1620, 739, 104, 0, 0, 827, 25)
    yield B(c.iron, 1596, 702, 21, 0, 0, 879, "top")
    yield B(_forest, 1575, 82, 80, 0, 314, 1882)
    for x in (-750, 750):
        yield B(c.steel, 57, 734, 66, x, 0, 1851)
    for y in (-223, 0, 223):
        yield panel(shell, 1526, 125, 75, 0, y, 1823, 24)
        yield from row(3, 35, B(c.porcelain, 1420, 24, 13, 0, y, 1773), "y")
    yield panel(_forest, 173, 77, 228, 749, 264, 1285, 21)
    yield B(visor, 133, 12, 128, 749, 221, 1301)
    yield from row(3, 33, rod(cyan, "y", 11, 18, 749, 221, 1227))


def _tank():
    yield rod(_forest, "z", 62, 695)
    yield rod(_moss, "z", 958, 738, z=62)
    for z in (164, 418, 712, 911):
        yield rod(_forest, "z", 33, 761, z=z)
    yield rod(shell, "z", 51, 714, z=1020)
    yield cylinder("lid", _forest, "z", 69, 421, 0, 0, 1071)
    yield from row(7, 44, panel(c.steel, 27, 158, 14, 0, 0, 1141, 6))
    yield cylinder("top", _forest, "z", 16, 117, 0, 0, 1148)
    yield rod(c.iron, "y", 190, 78, 0, -427, 201)
    yield rod(c.steel, "z", 105, 47, 0, -475, 200)
    yield rod(c.red, "z", 17, 137, 0, -475, 305)
    yield rod(c.steel, "z", 24, 25, 0, -475, 318)
    yield B(shell, 68, 35, 686, 0, -378, 333)
    yield B(c.glass, 41, 11, 459, 0, -400, 334)
    yield from row(12, 52, B(_forest, 29, 7, 5, 19, -399, 647), "z")


def _injection():
    yield panel(_forest, 1100, 462, 73, 0, 0, 36.5, 23)
    yield panel(slate, 1028, 111, 1316, 0, 158, 718, 23)
    yield panel(shell, 1044, 129, 74, 0, 158, 1358, 23, "top")
    yield panel(_forest, 389, 232, 298, 249, 21, 1115, 23)
    yield panel(visor, 303, 21, 139, 249, -99, 1155, 9)
    yield from row(3, 82, rod(c.steel, "y", 23, 43, 249, -103, 1008))
    yield from row(3, 82, rod(cyan, "y", 14, 18, 249, -121, 1020))
    yield rod(c.steel, "x", 952, 37, 0, 56, 735)
    for i, color in enumerate((c.orange, _moss, c.blue)):
        x = (i - 1) * 326
        yield panel(shell, 247, 248, 408, x, -55, 271, 44)
        yield B(color, 179, 12, 109, x, -180, 211)
        yield rod(color, "z", 47, 94, x, -64, 475)
        yield rod(c.iron, "z", 108, 21, x, -64, 522)
        yield rod(c.steel, "y", 133, 27, x, -9, 609)
        yield rod(c.steel, "z", 142, 28, x, 56, 617)
        yield panel(_forest, 161, 127, 154, x, 47, 769, 21)
        yield rod(c.porcelain, "y", 59, 119, x, -25, 709)
        yield rod(color, "y", 17, 64, x, -63, 737)
    for x in (-365, -137):
        yield rod(c.steel, "y", 132, 170, x, 72, 1008)
        yield rod(c.porcelain, "y", 17, 147, x, 0, 1019)
        yield panel(c.red, 9, 7, 79, x + 9, -11, 1111, 3, pitch=29)


def _pot():
    yield rod(_forest, "z", 16, 178)
    yield rod(_terra, "z", 155, 208, z=16)
    yield rod(_terra, "z", 29, 233, z=165)
    yield rod(_dirt, "z", 8, 207, z=194)
    for i in range(12):
        a = i * 2.4
        x, y = 61 * sin(a), 61 * cos(a)
        z = 260 + (i % 4) * 44
        yield _stem((0, 0, 192), (x, y, z), 7)
        for j in (-1, 1):
            yield _leaf(_foliage, (x, y, z - 30), 47, 70, 22, a + j * 0.83, 0.36)
        for j in range(6):
            yield _leaf(_squash if j % 2 else _crate, (x, y, z), 41, 48, 13, pi * j / 3, 0.34)
        yield rod(_dirt, "z", 23, 34, x, y, z - 3)


def _bay(fan):
    yield B(_forest, 1596, 139, 97)
    yield B(_plexi, 1530, 12, 2358, 0, 32, 96)
    for x in (-769, 769):
        yield B(c.steel, 58, 100, 2603, x, 0, 57)
        yield panel(_forest, 54, 526, 52, x, -207, 2749, 12, roll=-25)
    yield B(_forest, 1596, 119, 76, 0, 0, 2601)
    yield B(_forest, 1596, 111, 75, 0, -431, 2820, "top")
    yield panel(_plexi, 1497, 493, 17, 0, -211, 2746, 7, roll=-25)
    for z in (551, 1537, 2444):
        yield B(c.steel, 1536, 68, 38, 0, 5, z)
    for x in (-515, 515):
        yield B(c.steel, 31, 56, 2400, x, 12, 78)
    yield from row(10, 150, B(slate, 106, 49, 144, 0, 0, 2462))
    if fan:
        yield panel(_forest, 849, 116, 847, 0, -17, 1997, 46)
        yield rod(visor, "y", 84, 765, 0, -103, 1615)
        for i in range(7):
            a = 2 * pi * i / 7
            yield panel(
                c.steel,
                169,
                17,
                337,
                181 * sin(a),
                -152,
                1997 + 181 * cos(a),
                8,
                pitch=a * 180 / pi + 27,
            )
        yield rod(_forest, "y", 44, 179, 0, -165, 1907)
        yield from row(11, 69, B(slate, 8, 11, 756, 0, -196, 1619))
        yield from row(9, 80, B(slate, 766, 14, 9, 0, -196, 1993), "z")
        for s in (-1, 1):
            yield B(slate, 749, 61, 28, 0, -179, 1997 + s * 367)
    else:
        yield B(c.steel, 51, 77, 2400, 0, 0, 83)
        yield from row(7, 211, B(shell, 11, 22, 2330, 0, 17, 118))


def _models():
    index = {}
    add = c.register(index, "horticulture", "greenhouse_equipment")
    add("vine_tomato", 213, "pick grasp sort", *_fruit())
    add("vented_produce_lug", 732, "carry fill stack", *_lug())
    add("tomato_trellis", 0, "grow pick", *_row())
    add("propagation_tray", 3200, "carry water transplant", *_seedlings())
    add("potted_basil", 973, "grasp grow water", *_basil())
    add("butterhead_lettuce", 382, "pick grasp", *_lettuce())
    add("grow_light_bench", 0, "grow support", *_bench())
    add("irrigation_cistern", 0, "store water", *_tank())
    add("nutrient_injector", 0, "dose mix", *_injection())
    add("marigold_planter", 2650, "water move", *_pot())
    add("glasshouse_bay", 0, "shelter", *_bay(False))
    add("extractor_bay", 0, "ventilate", *_bay(True))
    for name, sites in {
        "tomato_trellis": (pin("pick_station", "sling", "pick"),),
        "vented_produce_lug": (pin("landing", "floor", "fill"),),
        "vine_tomato": (
            pin("left", "fruit", "grasp", (-1, 0, 0)),
            pin("right", "fruit", "grasp", (1, 0, 0)),
        ),
    }.items():
        index[name] = replace(index[name], sites=sites)
    return index


HORTICULTURE = _models()
