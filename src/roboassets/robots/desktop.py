"""Open-frame five-axis teaching arm with offset servo plates and two pivoting fingers."""

from math import asin, cos, degrees, radians, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, slate, turquoise, visor
from .kinematics import robot


def _bearings(x, y, z):
    for s in (-1, 1):
        yield rod(c.brass, "y", 6, 22, x, s * y, z - 11)
        yield rod(visor, "y", 4, 15, x, s * (y + 4), z - 7.5)
        yield rod(c.steel, "y", 2, 6, x, s * (y + 6), z - 3)


def _jaw(sign, name, x, z):
    y = sign * 31
    return (
        name + "_claw",
        "roll",
        "-z" if sign > 0 else "z",
        (x, y, z),
        (-5, 16),
        0.025,
        1.3,
        1.4,
        (
            rod(c.brass, "z", 20, 25, x, y, z - 10),
            rod(slate, "z", 6, 17, x, y, z + 10),
            rod(c.steel, "z", 4, 9, x, y, z + 16),
            panel(turquoise, 72, 10, 18, x + 34, y + sign * 6, z, 4),
            panel(turquoise, 14, 16, 31, x + 67, y + sign * 7, z, 4),
            cylinder(name + "_pad", c.rubber, "z", 32, 10, x + 67, y, z - 16),
        ),
    )


def desktop():
    # Twin shoulder plates rise backward. The shorter fork passes inside them.
    a, base = -90, 90
    dx, dz = sin(radians(25)), cos(radians(25))
    b, h = a - 160 * dx, base + 160 * dz
    x, z = b + 176 * dz, h - 176 * dx
    grip = x + 104
    close = degrees(asin(14 / 67))
    pinch = {"left_claw": close, "right_claw": close}
    bend = {"shoulder": 42, "elbow": 9, "pitch": -51}
    return robot(
        "robot_arms",
        "education",
        0.92,
        (
            panel(slate, 167, 206, 12, a, 21, 6, 5),
            *row(2, 133, rod(c.steel, "z", 6, 13, a, -66, 12)),
            *row(2, 133, rod(c.steel, "z", 6, 13, a, 109, 12)),
            B(c.iron, 98, 54, 9, a, 92, 12, "top"),
            rod(turquoise, "z", 28, 113, a, 0, 12),
            rod(visor, "z", 7, 100, a, 0, 40),
            rod(c.brass, "z", 5, 93, a, 0, 47),
            panel(visor, 52, 32, 18, a, -49, 24, 7),
            rod(c.steel, "y", 7, 14, a - 12, -67, 17),
            rod(visor, "y", 6, 8, a - 12, -71, 20),
            B(cyan, 14, 3, 4, a + 9, -66, 22),
        ),
        (
            (
                "turn",
                "base",
                "z",
                (a, 0, 52),
                (-155, 155),
                0.23,
                4.1,
                2.5,
                (
                    rod(slate, "z", 12, 101, a, 0, 52),
                    panel(turquoise, 72, 51, 31, a, 0, 72, 7),
                    panel(visor, 48, 42, 33, a + 8, 0, 89, 5),
                    rod(c.steel, "y", 53, 34, a, 0, base - 17),
                    *row(2, 51, B(slate, 14, 32, 10, a, 0, 61)),
                    *row(3, 8, B(amber, 4, 20, 4, a + 30, 0, 79)),
                ),
            ),
            (
                "shoulder",
                "turn",
                "y",
                (a, 0, base),
                (-40, 110),
                0.18,
                5.3,
                2.4,
                (
                    *row(
                        2,
                        56,
                        panel(
                            turquoise, 38, 6, 161, (a + b) / 2, 0, (base + h) / 2, 2.5, pitch=-25
                        ),
                        "y",
                    ),
                    *row(2, 56, rod(turquoise, "y", 6, 49, a, 0, base - 24.5), "y"),
                    *row(2, 56, rod(turquoise, "y", 6, 49, b, 0, h - 24.5), "y"),
                    *_bearings(a, 33, base),
                    *_bearings(b, 33, h),
                    *(
                        rod(c.brass, "y", 64, 9, a - dx * t, 0, base + dz * t - 4.5)
                        for t in (37, 69, 115)
                    ),
                    panel(visor, 31, 44, 56, a - dx * 123, 0, base + dz * 123, 6, pitch=-25),
                    rod(c.steel, "y", 57, 29, b, 0, h - 14.5),
                ),
            ),
            (
                "elbow",
                "shoulder",
                "y",
                (b, 0, h),
                (-115, 68),
                0.145,
                3.8,
                2.65,
                (
                    *row(
                        2,
                        41,
                        panel(turquoise, 179, 6, 31, (b + x) / 2, 0, (h + z) / 2, 2.5, pitch=25),
                        "y",
                    ),
                    *row(2, 41, rod(turquoise, "y", 6, 44, b, 0, h - 22), "y"),
                    *row(2, 41, rod(turquoise, "y", 6, 42, x, 0, z - 21), "y"),
                    *(
                        rod(c.brass, "y", 52, 8, b + dz * t, 0, h - dx * t - 4)
                        for t in (33, 78, 114)
                    ),
                    panel(slate, 96, 21, 22, b + dz * 89, 0, h - dx * 89, 6, pitch=25),
                    panel(visor, 48, 34, 28, x - 27 * dz, 0, z + 27 * dx, 5, pitch=25),
                    rod(c.steel, "y", 49, 27, x, 0, z - 13.5),
                    *_bearings(x, 26, z),
                    *row(4, 9, B(c.steel, 4, 7, 4, b + 80, -22, h - 39)),
                ),
            ),
            (
                "pitch",
                "elbow",
                "y",
                (x, 0, z),
                (-98, 80),
                0.103,
                1.8,
                3.1,
                (
                    panel(slate, 58, 31, 30, x + 20, 0, z, 9),
                    rod(slate, "y", 31, 33, x, 0, z - 16.5),
                    rod(turquoise, "x", 38, 42, x + 46, 0, z - 21),
                    rod(c.brass, "x", 6, 34, x + 67, 0, z - 17),
                ),
            ),
            (
                "roll",
                "pitch",
                "x",
                (x + 70, 0, z),
                (-160, 160),
                0.091,
                1.3,
                3.2,
                (
                    rod(visor, "x", 14, 42, x + 77, 0, z - 21),
                    panel(slate, 24, 76, 28, x + 92, 0, z, 7),
                    panel(slate, 32, 87, 6, x + 100, 0, z - 14, 2),
                    panel(visor, 39, 34, 23, x + 92, 0, z + 20, 7),
                    cylinder("camera", c.glass, "x", 9, 13, x + 114, 0, z + 13.5),
                    rod(cyan, "x", 4, 5, x + 113, -11, z + 17.5),
                ),
            ),
            _jaw(1, "left", grip, z),
            _jaw(-1, "right", grip, z),
        ),
        (
            pin("left_pad_center", "left_pad", "grasp", (0, 0, 0)),
            pin("right_pad_center", "right_pad", "grasp", (0, 0, 0)),
            pin("optical_axis", "camera", "inspect", (1, 0, 0)),
        ),
        {
            "approach": bend,
            "pinch": {**bend, **pinch},
            "show": {"turn": -27, "shoulder": 16, "elbow": -47, "pitch": 31, "roll": 75, **pinch},
            "fold": {"turn": 33, "shoulder": -25, "elbow": -26, "pitch": 72},
        },
    )
