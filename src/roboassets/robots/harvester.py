"""Narrow greenhouse carrier with a vertically translating two-link picking arm."""

from math import acos, atan2, cos, degrees, hypot, pi, sin, sqrt

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .hardware import amber, cyan, cylinder, drive_wheel, pin, shell, slate, stereo, stop, visor
from .kinematics import robot

_lime = c.Stock("polymer", Finish((176, 200, 62), 0.33), 0.46)
_sage = c.Stock("steel", Finish((36, 99, 83), 0.39, 0.18), 0.48)
_grip = c.Stock("rubber", Finish((244, 177, 99), 0.87), 0.91)
_MAST = (-64, 116)
_LINK = 380
_TIP = 180
_FRUIT_Z = 1050
DECK_Z = 410
CRATE_XY = (131, -214)
PICK_XY = (-64, -760)


def _base():
    # Inboard front axle, high side skirts and two rear trailing casters.
    yield rod(c.steel, "x", 454, 70, 0, -180, 84)
    yield panel(c.iron, 438, 792, 143, 0, 0, 192, 46)
    yield panel(slate, 570, 831, 92, 0, 0, 287, 36)
    yield panel(_sage, 598, 845, 73, 0, 0, 348, 32)
    yield panel(_lime, 604, 838, 14, 0, 0, 356, 6)
    yield panel(c.steel, 580, 800, 26, 0, 0, 397, 11, "deck")
    yield panel(visor, 397, 51, 74, 0, -403, 267, 22)
    yield from stereo("low_camera", 0, -427, 264, 148)
    for s in (-1, 1):
        x = 195 * s
        yield rod(c.rubber, "x", 45, 139, x, 314)
        yield rod(c.steel, "x", 82, 64, x, 314, 37)
        yield from row(2, 63, panel(c.iron, 15, 111, 103, x, 298, 112, 7))
        yield rod(slate, "z", 51, 115, x, 273, 142)
        yield panel(_sage, 74, 241, 123, 253 * s, 153, 223, 35)
        yield panel(visor, 6, 183, 71, 290 * s, 153, 229, 2)
        yield from row(6, 25, B(c.steel, 5, 8, 51, 294 * s, 151, 204), "y")
        yield panel(cyan, 85, 14, 18, 202 * s, -417, 330, 6)
        yield panel(amber, 77, 12, 21, 208 * s, 420, 302, 5)
    # Guides locate a removable lug on the bed without welding it to the vehicle.
    for s in (-1, 1):
        yield panel(c.iron, 13, 290, 17, CRATE_XY[0] + s * 142, CRATE_XY[1], 418.5, 5)
        yield panel(c.iron, 231, 12, 17, CRATE_XY[0], CRATE_XY[1] + s * 164, 418.5, 5)
    yield panel(_sage, 169, 211, 117, 195, 227, 468.5, 30)
    yield panel(shell, 161, 198, 13, 195, 227, 533.5, 6)
    yield from stop(195, 259, 540)
    yield from row(4, 22, rod(cyan, "z", 9, 12, 195, 174, 540))


def _wheels():
    for side, sign in (("left", 1), ("right", -1)):
        x = sign * 263
        tread = []
        for i in range(18):
            a = i * pi / 9
            # Keep blocks inside the measured rolling diameter.
            tread.append(
                panel(
                    c.rubber,
                    81,
                    24,
                    12,
                    x,
                    -180 - 110 * sin(a),
                    119 + 110 * cos(a),
                    4,
                    roll=degrees(a),
                )
            )
        yield (
            side + "_wheel",
            "base",
            "x",
            (x, -180, 119),
            (-3600, 3600),
            3.2,
            50,
            8,
            (
                *drive_wheel(side, sign, 526, 238, 72, -180),
                cylinder(side + "_rim", _lime, "x", 5, 101, sign * 315, -180, 68.5),
                rod(slate, "x", 9, 44, sign * 321, -180, 97),
                *tread,
                *row(2, 72, rod(c.steel, "x", 7, 12, sign * 319, -180, 113), "z"),
            ),
        )


def _mast():
    x, _ = _MAST
    yield panel(_sage, 347, 232, 98, x, 272, 459, 22)
    yield panel(slate, 241, 99, 1128, x, 298, 1041, 17)
    for s in (-1, 1):
        yield panel(_lime, 58, 115, 1121, x + s * 108, 287, 1040, 18)
        yield rod(c.steel, "z", 1080, 28, x + s * 84, 224, 511)
        yield panel(slate, 38, 68, 75, x + s * 84, 240, 532, 12)
    yield B(visor, 90, 31, 991, x, 241, 535)
    yield rod(c.steel, "z", 1035, 24, x, 220, 549)
    yield panel(_sage, 314, 192, 86, x, 263, 1602, 28)
    yield panel(_lime, 264, 178, 32, x, 263, 1645, 14)
    yield rod(c.iron, "z", 48, 81, x, 263, 1650)
    yield rod(amber, "z", 32, 75, x, 263, 1698)
    yield rod(shell, "z", 9, 75, x, 263, 1730)
    yield panel(slate, 219, 92, 95, x, 147, 1600, 26)
    yield from stereo("canopy_camera", x, 105, 1600, 116)


def _lift():
    x, y = _MAST
    yield panel(_sage, 257, 40, 155, x, 185, 1186, 16)
    yield from row(2, 168, rod(c.steel, "y", 7, 30, x, 206.5, 1196))
    yield from row(2, 169, rod(c.steel, "y", 14, 71, x, 170, 1133))
    yield from row(2, 169, rod(c.iron, "y", 17, 47, x, 162, 1145))
    yield panel(_lime, 141, 142, 87, x, 113, 1196, 32)
    yield rod(visor, "z", 25, 125, x, y, 1236)
    yield rod(c.steel, "z", 10, 116, x, y, 1261)


def _arm():
    x, y = _MAST
    u, v = x - _LINK * sqrt(3) / 2, y - _LINK / 2
    w = y - _LINK
    yield ("lift", "base", "slide_z", (x, y, 1186), (-590, 144), 9.3, 314, 0.54, tuple(_lift()))
    yield (
        "shoulder",
        "lift",
        "z",
        (x, y, 1271),
        (-23, 142),
        4.6,
        53,
        1.9,
        (
            rod(_sage, "z", 81, 135, x, y, 1271),
            panel(_sage, 115, 395, 75, (x + u) / 2, (y + v) / 2, 1312, 32, yaw=-60),
            panel(_lime, 87, 291, 13, (x + u) / 2, (y + v) / 2, 1350, 6, yaw=-60),
            rod(_sage, "z", 85, 126, u, v, 1269),
            rod(c.iron, "z", 13, 102, u, v, 1354),
            rod(_lime, "z", 18, 75, u, v, 1367),
            rod(c.steel, "z", 15, 98, u, v, 1254),
        ),
    )
    yield (
        "elbow",
        "shoulder",
        "z",
        (u, v, 1254),
        (-112, 33),
        2.9,
        35,
        2.27,
        (
            rod(visor, "z", 12, 110, u, v, 1242),
            rod(shell, "z", 87, 117, u, v, 1155),
            panel(shell, 102, 391, 76, (u + x) / 2, (v + w) / 2, 1200, 32, yaw=60),
            panel(_sage, 66, 269, 13, (u + x) / 2, (v + w) / 2, 1239, 6, yaw=60),
            rod(shell, "z", 81, 108, x, w, 1158),
            rod(_sage, "z", 18, 81, x, w, 1239),
            rod(c.iron, "z", 15, 92, x, w, 1143),
        ),
    )
    yield (
        "wrist",
        "elbow",
        "z",
        (x, w, 1143),
        (-75, 61),
        1.41,
        14,
        2.63,
        (
            rod(c.steel, "z", 11, 86, x, w, 1132),
            panel(_sage, 92, 173, 30, x, w - 70, 1118, 14),
            panel(_lime, 79, 147, 12, x, w - 77, 1137, 5),
            panel(c.steel, 186, 61, 27, x, w - _TIP, 1146, 10),
            panel(visor, 171, 36, 19, x, w - _TIP, 1124, 9, "guide"),
            panel(slate, 76, 74, 39, x, w - 153, 1177, 15),
            cylinder("fruit_camera", visor, "z", 5, 23, x, w - _TIP, 1109.5),
        ),
    )
    for side, sign in (("left", -1), ("right", 1)):
        a = x + sign * 68
        b = w - _TIP
        yield (
            side + "_finger",
            "wrist",
            "slide_x" if sign < 0 else "slide_-x",
            (a, b, 1114),
            (0, 43),
            0.146,
            19,
            0.08,
            (
                panel(c.steel, 26, 41, 21, a, b, 1104, 7),
                panel(slate, 15, 35, 61, a + sign * 2, b, 1065, 6),
                panel(_grip, 13, 34, 38, a - sign * 10.5, b, _FRUIT_Z, 6, side + "_pad"),
                *row(3, 10, panel(c.iron, 4, 4, 28, a + sign * 10, b, 1050, 1.5), "y"),
            ),
        )


def _reach(x, y, height, close=True):
    # Keep the wrist orientation fixed. Both 380 mm links fold toward
    # the side of the chassis opposite the produce bin.
    dx, dy = x - _MAST[0], y + _TIP - _MAST[1]
    mid = degrees(atan2(dx, -dy))
    half = degrees(acos(hypot(dx, dy) / (2 * _LINK)))
    q = {
        "shoulder": mid - half + 60,
        "elbow": 2 * half - 120,
        "wrist": 60 - mid - half,
        "lift": height - _FRUIT_Z,
    }
    if close:
        q.update(left_finger=11, right_finger=11)
    return q


def tomato_harvester():
    return robot(
        "mobile_manipulators",
        "horticulture",
        74,
        (*_base(), *_mast()),
        (*_wheels(), *_arm()),
        (
            pin("camera", "canopy_camera", "look inspect", (0, -1, 0)),
            pin("navigation", "low_camera", "navigate", (0, -1, 0)),
            pin("stop", "mushroom", "stop press"),
            pin("target_camera", "fruit_camera", "inspect", (0, 0, -1)),
            pin("tool", "guide", "place", (0, 0, 0)),
            pin("left_contact", "left_pad", "grasp pick", (1, 0, 0)),
            pin("right_contact", "right_pad", "grasp pick", (-1, 0, 0)),
        ),
        {
            "reach": _reach(*PICK_XY, _FRUIT_Z, False),
            "pick": _reach(*PICK_XY, _FRUIT_Z),
            "lift": _reach(*PICK_XY, _FRUIT_Z + 135),
            "fold": _reach(*CRATE_XY, 949),
            "place": _reach(*CRATE_XY, DECK_Z + 16 + 38),
            "release": _reach(*CRATE_XY, DECK_Z + 16 + 38, False),
        },
        mobile=True,
    )
