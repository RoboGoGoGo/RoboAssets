"""Skid-mounted machinery, valved pipework and electrical controls for service rooms."""

from math import cos, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import panel
from .robots.hardware import amber, cyan, shell, slate, visor

_paint = c.Stock("steel", Finish((41, 132, 154), 0.39, 0.24), 0.52)
_safety = c.Stock("steel", Finish((226, 67, 45), 0.43, 0.2), 0.48)
_enamel = c.Stock("steel", Finish((210, 220, 216), 0.42, 0.12), 0.51)


def _gauge(x, y, z):
    yield rod(c.brass, "z", 172, 38, x, y, z - 254)
    yield rod(slate, "y", 93, 246, x, y, z - 123)
    yield rod(c.steel, "y", 15, 235, x, y - 50, z - 117.5)
    yield rod(shell, "y", 11, 212, x, y - 62, z - 106)
    for angle in range(-135, 136, 15):
        a = radians(angle)
        yield panel(
            _safety if angle >= 105 else visor,
            6,
            4,
            19,
            x + 87 * sin(a),
            y - 69,
            z + 87 * cos(a),
            1,
            pitch=angle,
        )
    yield panel(_safety, 8, 7, 105, x - 19, y - 74, z + 31, 3, pitch=-31)
    yield B(visor, 21, 13, 21, x, y - 77, z - 10.5, "indicator", "y")


def _flange(x, y, z):
    yield rod(_paint, "x", 47, 251, x, y, z - 125.5)
    yield rod(c.iron, "x", 8, 254, x, y, z - 127)
    for i in range(8):
        a = i * pi / 4
        yield rod(c.steel, "x", 63, 21, x, y + 105 * sin(a), z + 105 * cos(a) - 10.5)


def _wheel():
    # The rim rotates clear of the valve bonnet and both pipe saddles.
    yield B(_safety, 31, 73, 31, -393, -272, 850, "crank", "y")
    for i in range(24):
        a = i * pi / 12
        yield panel(
            _safety, 45, 25, 26, -393 + 160 * sin(a), -225, 706 + 160 * cos(a), 10, pitch=15 * i
        )
    for i in range(3):
        yield panel(_safety, 27, 21, 318, -393, -225, 706, 9, pitch=60 * i)
    yield rod(_safety, "y", 44, 69, -393, -230, 671.5)
    yield rod(c.steel, "y", 52, 24, -393, -244, 694)


def _manifold():
    for x in (-725, 725):
        yield B(slate, 223, 561, 47, x, 0)
        yield B(slate, 97, 137, 577, x, 0, 47)
        yield rod(c.iron, "x", 111, 207, x, 0, 602.5)
        yield from row(2, 418, rod(c.steel, "z", 25, 33, x, 0, 47), "y")
    yield rod(_paint, "x", 1770, 159, 0, 0, 626.5)
    for x in (-863, -551, -231, 282, 863):
        yield from _flange(x, 0, 706)
    yield rod(_paint, "x", 215, 284, -393, 0, 564)
    yield rod(c.steel, "y", 103, 122, -393, -134, 645)
    yield rod(c.iron, "y", 51, 164, -393, -151, 624)
    yield rod(c.brass, "y", 40, 61, -393, -188, 675.5)
    yield rod(_paint, "z", 169, 134, 0, 0, 775)
    yield rod(c.steel, "z", 31, 165, 0, 0, 897)
    yield rod(c.brass, "y", 144, 49, 0, -43, 910)
    yield from _gauge(0, -98.5, 1180)
    yield rod(_paint, "z", 1000, 139, 519, 0, 706)
    for z in (951, 1659):
        yield rod(_paint, "z", 43, 228, 519, 0, z)
        yield rod(c.steel, "z", 9, 236, 519, 0, z + 17)
    yield Motion("handwheel", (0, 1, 0), pi * 1.5, 2240, tuple(_wheel()), 1.9, (-393, -225, 706))


def _pump():
    yield B(slate, 1510, 684, 65)
    for y in (-235, 235):
        yield B(c.steel, 1394, 93, 77, 0, y, 65)
        yield from row(3, 486, rod(c.iron, "z", 36, 39, 0, y, 142))
    for x in (-547, -119, 392):
        yield B(_paint, 156, 549, 139, x, 0, 142)
    yield rod(_paint, "x", 582, 414, -333, 0, 207)
    for i in range(20):
        a = i * pi / 10
        yield panel(_paint, 461, 20, 54, -335, 218 * sin(a), 414 + 218 * cos(a), 8, roll=-i * 18)
    yield rod(slate, "x", 102, 435, -662, 0, 196.5)
    yield rod(c.steel, "x", 24, 363, -712, 0, 232.5)
    yield rod(visor, "x", 96, 139, 0, 0, 344.5)
    yield panel(amber, 237, 293, 302, 96, 0, 412, 37)
    yield from row(5, 28, B(visor, 14, 26, 111, 96, -137, 354))
    yield panel(slate, 249, 212, 146, -330, 0, 678, 24)
    yield B(_paint, 269, 226, 30, -330, 0, 724)
    yield rod(_paint, "x", 391, 513, 390, 0, 157.5)
    yield rod(c.steel, "x", 41, 484, 571, 0, 172)
    yield rod(_paint, "x", 189, 191, 664, 0, 318.5)
    yield from _flange(740, 0, 414)
    yield rod(_paint, "z", 206, 186, 406, 0, 626)
    yield rod(_paint, "z", 42, 266, 406, 0, 807)
    yield rod(visor, "z", 12, 154, 406, 0, 847)
    for i in range(8):
        a = i * pi / 4
        yield rod(c.steel, "z", 61, 20, 406 + 114 * sin(a), 114 * cos(a), 799)


def _header():
    """Common discharge header on two 979 mm pitch pump outlets."""
    for y in (-489.5, 489.5):
        # The small raised face seats on the pump outlet. Leave radial space
        # for the eight bolt heads projecting above the lower flange.
        yield rod(_paint, "z", 14, 130, 0, y)
        yield rod(_paint, "z", 36, 241, 0, y, 14)
        yield rod(_paint, "z", 657, 161, 0, y, 50)
        yield rod(c.steel, "z", 22, 181, 0, y, 190)
        yield rod(amber, "z", 51, 172, 0, y, 422)
        yield rod(_paint, "z", 144, 198, 0, y, 645)
    yield rod(_paint, "y", 1399, 202, 0, 151, 617)
    yield rod(c.steel, "y", 46, 275, 0, 791, 580.5)
    yield rod(_paint, "y", 42, 278, 0, 835, 579)
    yield rod(visor, "y", 9, 194, 0, 856, 621)
    yield rod(slate, "y", 42, 228, 0, 125, 604)
    yield rod(c.steel, "x", 216, 124, -97, 125, 656)
    yield rod(_safety, "x", 67, 153, -205, 125, 641.5)
    yield rod(c.iron, "x", 21, 63, -247, 125, 686.5)


def _tank():
    for x in (-256, 256):
        for y in (-230, 230):
            yield B(_paint, 110, 87, 425, x, y)
            yield B(slate, 144, 132, 39, x, y)
    yield rod(_enamel, "z", 1771, 823, z=310)
    yield rod(_paint, "z", 131, 784, z=228)
    yield rod(_paint, "z", 126, 787, z=2038)
    yield rod(_paint, "z", 73, 608, z=2164)
    yield rod(c.steel, "z", 95, 115, z=2237)
    yield rod(amber, "z", 54, 211, z=2332)
    for z in (381, 1853):
        yield rod(c.iron, "z", 53, 835, z=z)
    yield B(_paint, 235, 113, 1207, 0, -382, 539)
    yield B(visor, 121, 28, 1101, 0, -439, 602)
    yield B(cyan, 35, 14, 771, 0, -455, 625)
    for i in range(11):
        yield B(shell, 23 if i % 5 else 43, 7, 9, -42, -455, 657 + i * 99)
    yield rod(_paint, "y", 217, 137, 0, -399, 332)
    yield rod(c.steel, "y", 21, 186, 0, -503, 307.5)


def _cabinet():
    yield B(slate, 903, 456, 139)
    yield panel(_enamel, 914, 473, 1742, 0, 0, 996, 21)
    yield B(slate, 869, 26, 1631, 0, -236, 181)
    yield B(_enamel, 855, 22, 1608, 0, -249, 191)
    yield panel(slate, 516, 66, 315, 0, -267, 1376, 21)
    yield B(visor, 385, 11, 231, -23, -302, 1258)
    for i, length in enumerate([126, 207, 166, 94]):
        yield B(amber if i == 1 else cyan, length, 5, 18, -167 + length / 2, -309, 1296 + i * 48)
        yield rod(shell, "y", 7, 15, 127, -309, 1297 + i * 48)
    yield from row(3, 52, rod(amber, "y", 24, 39, 208, -303, 1296), "z")
    yield B(visor, 62, 51, 217, 336, -269, 846)
    yield B(c.steel, 29, 39, 145, 336, -304, 884)
    yield rod(amber, "y", 34, 133, -123, -263, 920)
    yield rod(_safety, "y", 61, 78, -123, -303, 947.5)
    yield from row(7, 34, B(slate, 519, 21, 13, 0, -269, 437), "z")
    yield B(slate, 946, 505, 53, 0, 0, 1861)


def _models():
    index = {}
    add = c.register(index, "infrastructure", "plant_equipment")
    add("centrifugal_pump", 0, "inspect service", *_pump())
    add("discharge_header", 0, "connect inspect", *_header())
    add("valve_manifold", 0, "read turn", *_manifold())
    add("level_tank", 0, "read inspect", *_tank())
    add("pump_control_cabinet", 0, "read stop", *_cabinet())
    return index


PLANT = _models()
