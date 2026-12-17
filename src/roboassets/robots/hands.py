"""Interchangeable end effectors with a shared faceplate and named contacts.

All hands extend along tool +Z. The anthropomorphic palms face -Y. Joint
values increase with flexion on both sides. No mechanical coupling or motor
controller is implied by the grasp configurations.
"""

from math import cos, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, visor
from .kinematics import robot

_ceramic = c.Stock("polymer", Finish((237, 231, 215), 0.31), 0.46)
_carbon = c.Stock("polymer", Finish((42, 48, 54), 0.58), 0.55)
_pad = c.Stock("rubber", Finish((74, 83, 87), 0.84), 0.96)
_copper = c.Stock("steel", Finish((211, 126, 65), 0.34, 0.62), 0.44)

# Digit, MCP coordinates in the right palm, proximal and middle lengths,
# distance from distal hinge to the center of the contact patch, width.
_DIGITS = (
    ("index", 34.5, -2, 148, 43, 28, 17, 18),
    ("middle", 11.5, 0, 152, 47, 31, 18, 19),
    ("ring", -11.5, 0, 147, 43, 28, 17, 18),
    ("little", -34.5, -2, 136, 34, 22, 14, 16),
)


def _flange():
    # 82 mm coupling, internal key and six captive heads on a 62 mm circle.
    yield cylinder("mount", _carbon, "z", 5, 82)
    yield rod(c.steel, "z", 8, 81, z=5)
    yield rod(_carbon, "z", 8, 55, z=13)
    yield rod(_copper, "z", 3, 58, z=19)
    for i in range(6):
        a = pi * i / 3
        x, y = 31 * cos(a), 31 * sin(a)
        yield rod(c.iron, "z", 3, 6, x, y, 13)
        yield rod(c.steel, "z", 1, 3, x, y, 16)
    yield panel(amber, 10, 5, 4, 0, -39, 8, 1.5, "key")


def _hand(mass, body, links, sites, poses):
    return robot(
        "robot_hands",
        "manipulation",
        mass,
        (*_flange(), *body),
        tuple(links),
        (pin("mount", "mount", "attach", (0, 0, -1)), *sites),
        poses,
        mobile=True,
    )


def _palm(s):
    yield rod(_carbon, "z", 19, 61, z=22)
    yield rod(cyan, "z", 2.5, 61.5, z=29)
    yield panel(_ceramic, 74, 51, 31, 0, 0, 50, 14)
    yield panel(_carbon, 72, 37, 73, 0, 2, 88, 17)
    yield panel(_ceramic, 87, 17, 65, 0, 14, 91, 8)
    yield panel(_carbon, 72, 4, 54, 0, -17, 91, 1.9)
    # Distinct heel, thenar, and metacarpal contact regions.
    yield panel(_pad, 52, 9, 19, 0, -18, 66, 4, "heel")
    yield panel(_pad, 27, 10, 37, 17 * s, -19, 91, 4, "thumb_rest", pitch=18 * s)
    yield panel(_pad, 30, 10, 38, -19 * s, -19, 91, 4, pitch=-17 * s)
    yield panel(_pad, 70, 9, 16, 0, -18, 116, 4, "palm")
    yield panel(visor, 32, 4, 31, 0, 23, 87, 1.9)
    yield from row(3, 7, B(cyan, 3, 2, 9, 0, 25, 86))
    for x in (-29, 29):
        yield from row(2, 36, rod(c.steel, "y", 4, 5, x, 22, 86), "z")
    for _, x, y, z, _, _, _, width in _DIGITS:
        yield panel(_ceramic, width + 1, 31, z - 120, s * x, y + 1, (z + 100) / 2, 7)
        yield panel(_carbon, 8, 5, 31, s * x, y + 16, z - 34, 2)
    yield panel(_carbon, 34, 25, 16, 39 * s, -9, 57, 7)
    yield rod(_carbon, "z", 11.5, 24, 51 * s, -11, 56)


def _bearing(x, y, z, width):
    yield rod(_carbon, "x", width + 1, 16, x, y, z - 8)
    for sign in (-1, 1):
        yield rod(c.steel, "x", 1.5, 11, x + sign * (width / 2 + 0.5), y, z - 5.5)
        yield rod(_copper, "x", 1, 6, x + sign * (width / 2 + 1.5), y, z - 3)


def _bone(x, y, z, length, width):
    yield panel(_ceramic, width, 17, length - 6, x, y, z + length / 2, 6)
    yield panel(_pad, width - 3, 6, length - 13, x, y - 8, z + length / 2, 2.6)
    yield panel(_carbon, width - 6, 3, length - 11, x, y + 8, z + length / 2, 1.3)
    yield from _bearing(x, y, z + length, width - 2)


def _digits(s):
    for key, x, y, z, a, b, d, w in _DIGITS:
        x *= s
        yield (
            key + "_spread",
            "base",
            "y" if s == 1 else "-y",
            (x, y, z),
            (-18, 18),
            0.012,
            0.65,
            3,
            (
                rod(_carbon, "y", 21, 20, x, y, z - 10),
                rod(_copper, "y", 2, 11, x, y - 11, z - 5.5),
                *_bearing(x, y, z, w - 3),
            ),
        )
        yield (
            key + "_mcp",
            key + "_spread",
            "x",
            (x, y, z),
            (-8, 98),
            0.032,
            1.7,
            3.7,
            tuple(_bone(x, y, z, a, w)),
        )
        yield (
            key + "_pip",
            key + "_mcp",
            "x",
            (x, y, z + a),
            (0, 108),
            0.019,
            1.04,
            4.2,
            tuple(_bone(x, y, z + a, b, w - 1)),
        )
        tip = z + a + b
        yield (
            key + "_dip",
            key + "_pip",
            "x",
            (x, y, tip),
            (0, 79),
            0.014,
            0.56,
            4.9,
            (
                panel(_ceramic, w - 1, 15, d + 6, x, y, tip + d / 2 + 5, 6),
                panel(_pad, w - 2, 7, 16, x, y - 7.5, tip + d, 3.4, key + "_pad"),
                panel(_carbon, w - 5, 3, d - 4, x, y + 7, tip + d, 1.4),
                *row(3, 3, B(c.steel, w - 9, 1, 1, x, y + 8.75, tip + d - 1), "z"),
            ),
        )


def _thumb(s):
    x, y, z = 51 * s, -11, 78
    axis = "-y" if s == 1 else "y"
    yield (
        "thumb_opposition",
        "base",
        "-z" if s == 1 else "z",
        (x, y, z),
        (-12, 132),
        0.027,
        2,
        3,
        (
            rod(_carbon, "z", 21, 26, x, y, z - 10.5),
            rod(_copper, "z", 4, 25, x, y, z + 10.5),
            rod(c.steel, "z", 4, 14, x, y, z + 14.5),
            rod(_carbon, "y", 17, 19, x, y, z - 9.5),
        ),
    )
    for key, parent, start, length, width, limit in (
        ("thumb_cmc", "thumb_opposition", 51, 43, 21, 57),
        ("thumb_mcp", "thumb_cmc", 94, 32, 19, 84),
    ):
        clearance = 7 if key == "thumb_cmc" else 0
        cx = s * (start + length / 2 + clearance / 2)
        ex = s * (start + length)
        yield (
            key,
            parent,
            axis,
            (s * start, y, z),
            (-10, limit),
            0.034,
            1.85,
            3.4,
            (
                panel(_ceramic, length - 5 - clearance, width, 20, cx, y, z, 8),
                panel(_pad, length - 15 - clearance, width - 4, 6, cx, y, z + 9, 2.9),
                rod(_carbon, "y", width + 1, 19, ex, y, z - 9.5),
                *row(2, width + 1, rod(c.steel, "y", 2, 12, ex, y, z - 6), "y"),
                *row(2, width + 3, rod(_copper, "y", 1, 6, ex, y, z - 3), "y"),
            ),
        )
    yield (
        "thumb_ip",
        "thumb_mcp",
        axis,
        (126 * s, y, z),
        (-10, 76),
        0.02,
        1.05,
        4.5,
        (
            panel(_ceramic, 21, 19, 19, 140 * s, y, z, 8),
            panel(_pad, 12, 17, 18, 148 * s, y, z, 5.5, "thumb_pad"),
            panel(_carbon, 13, 14, 4, 140 * s, y, z - 8, 1.9),
        ),
    )


def _posture(thumb, *digits):
    names = ("thumb_opposition", "thumb_cmc", "thumb_mcp", "thumb_ip")
    q = dict(zip(names, thumb, strict=True))
    for (name, *_), values in zip(_DIGITS, digits, strict=True):
        for axis, value in zip(("spread", "mcp", "pip", "dip"), values, strict=True):
            q[name + "_" + axis] = value
    return q


def dexterous_hand(side):
    s = {"left": -1, "right": 1}[side]
    pinch = _posture(
        (103.890195931, 10.851655682, 38.201530097, 32.609819446),
        (-2.014809765, 53.170724862, 34.306734922, 10.61408205),
        (0, 24, 33, 12),
        (-3, 32, 46, 25),
        (-6, 42, 56, 32),
    )
    poses = {
        "spread": _posture(
            (35, 19, 9, 6), (13, 3, 5, 3), (4, 1, 4, 2), (-5, 3, 5, 4), (-16, 7, 9, 5)
        ),
        "pinch": pinch,
        "point": _posture(
            (87, 6, 28, 28), (3, 0, 0, 0), (1, 73, 83, 56), (0, 73, 85, 55), (-3, 73, 79, 49)
        ),
        "wrap": _posture(
            (108, 7, 26, 30), (1, 50, 64, 41), (0, 55, 66, 43), (-1, 58, 69, 46), (-2, 56, 75, 48)
        ),
        "hook": _posture(
            (30, 23, 9, 19), (0, 9, 96, 59), (0, 10, 93, 67), (0, 14, 95, 66), (-2, 18, 94, 64)
        ),
    }
    return _hand(
        0.48,
        _palm(s),
        (*_digits(s), *_thumb(s)),
        (
            pin("palm", "palm", "press support", (0, -1, 0)),
            pin("thumb_contact", "thumb_pad", "pinch grasp", (s, 0, 0)),
            *(
                pin(key + "_contact", key + "_pad", "grasp touch", (0, -1, 0))
                for key, *_ in _DIGITS
            ),
        ),
        poses,
    )


HANDS = {
    "dexterous_right_hand": dexterous_hand("right"),
    "dexterous_left_hand": dexterous_hand("left"),
}
