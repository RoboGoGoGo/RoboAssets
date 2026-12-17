"""Inspection ROV. Shrouded propellers, tilting camera and a short sampling claw."""

from math import cos, pi, radians, sin

import numpy as np

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import casing, panel
from .hardware import amber, coral, cyan, cylinder, pin, shell, slate, visor
from .kinematics import robot


def _duct(label, center, heading, hand):
    """Build an open annular duct and a separate coaxial rotor."""
    vertical = heading is None
    yaw = radians(heading or 0)
    center = np.array(center)
    axis = np.array((0, 0, 1) if vertical else (sin(yaw), -cos(yaw), 0))
    angles = (0, 0, 0) if vertical else (pi / 2, 0, yaw)

    def disk(stock, d, h, z, name=""):
        return casing(
            stock, "cylinder", (d, d, h), center + axis * z, angles, min(3, h * 0.3), name
        )

    def strip(stock, angle, r, width, depth, length, z=0, twist=0):
        a = radians(angle)
        if vertical:
            radial = np.array((cos(a), sin(a), 0))
            dims = (width, depth, length)
            rotation = (radians(twist), 0, a)
        else:
            radial = np.array((cos(a) * cos(yaw), cos(a) * sin(yaw), -sin(a)))
            dims = (width, length, depth)
            rotation = (radians(twist), a, yaw)
        return casing(
            stock,
            "box",
            dims,
            center + radial * r + axis * z,
            rotation,
            min(4, min(dims) * 0.39),
            "",
        )

    guard = [
        *(strip(slate, i * 22.5, 77, 14, 33, 103) for i in range(16)),
        *(strip(coral, i * 45, 76, 15, 34, 11, 53) for i in range(8)),
        disk(visor, 47, 29, -34),
        *(strip(c.iron, angle, 46, 57, 11, 11, -31) for angle in (0, 120, 240)),
    ]
    rotor = (
        disk(c.steel, 24, 31, -4, label + "_shaft"),
        disk(amber, 40, 28, 12),
        disk(c.iron, 25, 13, 31),
        *(strip(shell, angle, 38, 46, 22, 6, 10, hand * 27) for angle in (0, 120, 240)),
    )
    return guard, (
        label,
        "base",
        ("revolute", tuple((hand * axis).tolist())),
        tuple(center),
        (0, 360),
        0.164,
        1.37,
        286,
        rotor,
    )


def _frame():
    # Two skids, a sealed pressure tube, long side tanks and a high foam pack.
    for s in (-1, 1):
        x = s * 174
        yield panel(slate, 76, 742, 32, x, 0, 16, 14)
        yield panel(c.steel, 49, 652, 29, x, 0, 39, 13)
        yield panel(coral, 58, 167, 24, x, -246, 55, 10)
        for y in (-282, 282):
            yield panel(_rail, 39, 62, 333, x, y, 213, 15)
            yield rod(c.steel, "x", 65, 29, x, y, 306)
            yield panel(slate, 115, 42, 31, s * 222, y * 0.76, 320, 11)
        yield rod(slate, "y", 515, 97, x, 0, 93)
        for y in (-208, 208):
            yield rod(amber, "y", 31, 108, x, y, 87.5)
        yield panel(_rail, 37, 580, 43, x, 0, 353, 11)
        yield panel(slate, 45, 91, 71, s * 202, 0, 236, 15)
        yield rod(_rail, "y", 626, 32, s * 391, 0, 219)
        yield from row(2, 579, rod(coral, "y", 56, 37, s * 391, 0, 216.5), "y")
        yield rod(slate, "y", 110, 73, x, -318, 199.5)
        yield rod(c.steel, "y", 15, 74, x, -370, 199)
        yield cylinder(("left" if s > 0 else "right") + "_light", shell, "y", 11, 60, x, -383, 206)
        yield panel(slate, 61, 28, 89, x, 315, 236, 10)
        yield rod(c.red, "y", 15, 40, x, 335, 216)
        yield rod(c.steel, "z", 124, 17, x, 284, 404)
        yield rod(amber, "z", 53, 22, x, 284, 512)
    for y in (-283, 283):
        yield from row(2, 208, panel(_rail, 163, 48, 38, 0, y, 67, 11))
        yield panel(_rail, 401, 37, 45, 0, y, 347, 13)
        yield rod(slate, "y", 54, 227, 0, y, 102.5)
    yield rod(c.steel, "y", 573, 217, 0, 0, 108)
    yield rod(visor, "y", 56, 199, 0, 304, 117)
    yield rod(c.iron, "y", 31, 167, 0, -306, 133)
    yield panel(coral, 451, 659, 105, 0, 18, 407, 46)
    yield panel(amber, 403, 576, 39, 0, 18, 444, 19)
    for y in (-148, 191):
        yield panel(slate, 441, 39, 121, 0, y, 408, 17)
    yield panel(visor, 189, 96, 21, 0, 20, 461, 9)
    yield rod(c.steel, "z", 38, 88, 0, 20, 471)
    yield cylinder("umbilical", visor, "z", 33, 55, 0, 20, 509)
    yield from row(3, 9, rod(amber, "z", 5, 66, 0, 20, 518), "z")
    yield panel(slate, 155, 21, 47, 0, -307, 409, 10)
    yield from row(4, 28, B(cyan, 17, 8, 15, 0, -319, 403))
    yield from row(2, 167, panel(slate, 24, 144, 71, 0, -365, 237, 11))
    yield from row(2, 169, rod(c.steel, "x", 26, 37, 0, -395, 216.5))
    yield from row(2, 60, panel(_rail, 22, 337, 61, 0, -167, 81, 8))
    yield B(slate, 68, 332, 13, 0, -167, 94)
    yield B(slate, 68, 332, 12, 0, -167, 40)
    yield B(slate, 51, 22, 51, 0, -171, 47.5)
    yield from row(2, 71, B(amber, 12, 275, 34, 0, -157, 55))


_rail = c.Stock("steel", slate.finish, 0.46)


def _camera():
    return (
        "tilt",
        "base",
        "x",
        (0, -395, 235),
        (-58, 74),
        0.72,
        4.3,
        1.3,
        (
            panel(coral, 143, 81, 111, 0, -398, 235, 29),
            rod(slate, "y", 44, 99, 0, -438, 185.5),
            rod(c.steel, "y", 13, 86, 0, -459, 192),
            cylinder("lens", visor, "y", 14, 74, 0, -471, 198),
            rod(c.glass, "y", 8, 52, 0, -478, 209),
        ),
    )


def _claw(hand, s):
    return (
        hand + "_jaw",
        "sampler",
        "slide_-x" if s > 0 else "slide_x",
        (60 * s, -420, 73),
        (0, 37),
        0.127,
        39,
        0.075,
        (
            B(c.steel, 30, 23, 35, s * 60, -433, 55.5),
            panel(amber, 19, 81, 32, s * 60, -480, 73, 8),
            panel(slate, 27, 58, 41, s * 58, -538, 73, 10),
            B(c.rubber, 7, 47, 32, s * 42.5, -539, 57, hand + "_pad"),
        ),
    )


def submersible():
    frame = list(_frame())
    drives = []
    for hand, s in (("left", 1), ("right", -1)):
        for name, y, sign in (("fore", -218, 1), ("aft", 218, -1), ("heave", 0, 0)):
            guard, joint = _duct(
                name + "_" + hand,
                (s * 292, y, 235),
                s * sign * 28 if sign else None,
                s * (sign or 1),
            )
            frame.extend(guard)
            drives.append(joint)
    slider = (
        "sampler",
        "base",
        "slide_-y",
        (0, -337, 73),
        (0, 112),
        0.76,
        57,
        0.19,
        (
            rod(c.steel, "y", 226, 33, 0, -295, 56.5),
            panel(slate, 173, 41, 55, 0, -401, 73, 12),
            B(coral, 116, 22, 9, 0, -398, 98),
        ),
    )
    return robot(
        "marine_robots",
        "marine",
        21.7,
        frame,
        (*drives, _camera(), slider, _claw("left", 1), _claw("right", -1)),
        (
            pin("optical", "lens", "inspect observe", (0, -1, 0)),
            pin("tether", "umbilical", "connect"),
            pin("left_contact", "left_pad", "grasp", (-1, 0, 0)),
            pin("right_contact", "right_pad", "grasp", (1, 0, 0)),
            *(pin(j[0] + "_axis", j[0] + "_shaft", "thrust", (0, 0, 0)) for j in drives),
        ),
        {
            "survey": {"tilt": 34, **{j[0]: 48 for j in drives}},
            "look_up": {"tilt": -40},
            "extend": {"tilt": 43, "sampler": 110},
            "sample": {"tilt": 43, "sampler": 110, "left_jaw": 23, "right_jaw": 23},
        },
        mobile=True,
    )
