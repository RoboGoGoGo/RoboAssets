"""An RPP positioning column with a rotary wrist and a catalog parallel hand.

The two fixtures are 520 and 600 mm from the column. The wrist counterturns
on the way to the second nest, keeping the workpiece square to the bench.
"""

from math import atan2, cos, degrees, pi, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish
from .bodywork import panel
from .coupling import carbon, ceramic
from .grippers import gripper_positions
from .hardware import amber, cyan, slate, visor
from .kinematics import robot
from .mounting import DOWN, attach

_deep = c.Stock("steel", Finish((24, 77, 93), 0.4, 0.34), 0.49)
_tangerine = c.Stock("polymer", Finish((238, 102, 56), 0.37), 0.52)
PICK = (0, -520)
DROP = (480, -360)
_WRIST = 430


def _foot():
    yield rod(slate, "z", 17, 307)
    yield rod(c.steel, "z", 10, 301, z=17)
    yield rod(_deep, "z", 51, 249, z=27)
    yield rod(cyan, "z", 4, 251, z=60)
    yield rod(c.iron, "z", 4, 232, z=78)
    for i in range(8):
        a = i * pi / 4
        x, y = 138 * cos(a), 138 * sin(a)
        yield rod(c.iron, "z", 9, 17, x, y, 27)
        yield rod(c.steel, "z", 3, 10, x, y, 36)


def _column():
    yield rod(c.steel, "z", 18, 230, z=82)
    yield panel(_deep, 193, 185, 72, 0, 0, 132, 27)
    yield panel(_deep, 148, 136, 705, 0, 4, 502, 20)
    yield panel(ceramic, 158, 78, 655, 0, 47, 506, 19)
    yield from row(2, 117, rod(c.iron, "z", 639, 30, 0, -62, 182))
    yield from row(2, 117, rod(c.steel, "z", 630, 25, 0, -72, 184))
    yield rod(carbon, "z", 640, 19, 0, -61, 180)
    for x in (-1, 1):
        yield panel(slate, 11, 60, 288, 76 * x, 47, 349, 5)
        yield from row(9, 15, B(visor, 4, 38, 5, 82 * x, 47, 336), "z")
        yield panel(_tangerine, 9, 44, 164, 78 * x, 45, 713, 4)
    yield panel(_deep, 194, 190, 68, 0, 0, 848, 22)
    yield panel(amber, 104, 9, 18, 0, -95, 847, 4)
    yield rod(slate, "z", 23, 63, z=882)
    yield rod(_tangerine, "z", 17, 53, z=905)
    yield rod(carbon, "z", 4, 53, z=922)
    yield rod(cyan, "z", 17, 53, z=926)
    yield B(carbon, 47, 47, 4, z=943, name="top")


def _lift():
    yield panel(slate, 174, 49, 156, 0, -107, 603, 13)
    yield from row(2, 119, panel(c.steel, 32, 42, 133, 0, -91, 600, 8))
    yield panel(_deep, 170, 320, 83, 0, -260, 618.5, 16)
    yield panel(ceramic, 176, 263, 71, 0, -266, 621, 23)
    yield panel(visor, 110, 11, 38, 0, -419, 615, 5)
    yield from row(5, 15, panel(cyan, 6, 5, 16, 0, -425, 617, 2))
    for s in (-1, 1):
        yield panel(_tangerine, 7, 118, 31, s * 87, -245, 619, 3)
        yield from row(3, 16, B(carbon, 4, 8, 18, s * 90, -273, 610), "y")
        yield B(c.iron, 27, 255, 12, s * 48, -281, 565)
        yield rod(c.steel, "y", 269, 13, s * 48, -281, 559)


def _boom():
    yield panel(c.iron, 130, 216, 18, 0, -282, 550, 7)
    yield panel(_deep, 104, 409, 55, 0, -375, 523.5, 14)
    yield panel(_tangerine, 113, 122, 60, 0, -522, 521, 12)
    yield from row(3, 18, rod(slate, "y", 4, 8, 0, -583, 531))
    yield from row(2, 111, B(carbon, 4, 84, 13, 0, -522, 512))
    yield rod(carbon, "z", 29, 95, 0, -520, 467)
    yield rod(c.steel, "z", 12, 96, 0, -520, 459)


def cylindrical(hand, *, standard):
    tool = attach(hand, "wrist", (*PICK, _WRIST), DOWN)
    wrist = (
        rod(c.iron, "z", 29, 83, 0, -520, _WRIST),
        rod(cyan, "z", 5, 85, 0, -520, 444),
        *tool.base,
    )
    opening = gripper_positions("servo_parallel_gripper", 0.032)
    grip = {k: value * 1000 for k, value in opening.items()}
    angle = degrees(atan2(DROP[0], -DROP[1]))
    across = {"turn": angle, "wrist": -angle, "extension": 80}
    lower = {"lift": -225}
    return robot(
        "robot_arms",
        "manipulation",
        8.1,
        tuple(_foot()),
        (
            ("turn", "base", "z", (0, 0, 82), (-168, 168), 14.8, 128, 1.7, tuple(_column())),
            (
                "lift",
                "turn",
                "slide_z",
                (0, -107, 603),
                (-252, 121),
                6.4,
                420,
                0.51,
                tuple(_lift()),
            ),
            (
                "extension",
                "lift",
                "slide_-y",
                (0, -282, 550),
                (-60, 135),
                3.3,
                160,
                0.38,
                tuple(_boom()),
            ),
            (
                "wrist",
                "extension",
                "z",
                (*PICK, _WRIST),
                (-180, 180),
                0.47 + tool.base_mass,
                14,
                3.7,
                wrist,
            ),
            *tool.links,
        ),
        tool.sites,
        {
            "approach": lower,
            "grasp": {**lower, **grip},
            "raise": {**grip, "lift": 35},
            "rotate": {**grip, "turn": angle / 2, "wrist": -angle / 2, "lift": 35, "extension": 40},
            "carry": {**across, **grip, "lift": 35},
            "seat": {**across, **lower, **grip},
            "release": {**across, **lower},
        }
        if standard
        else {
            "reach": {"extension": 102, "turn": 28, "wrist": -28, "lift": -100},
            "present": {"turn": -44, "lift": 92, "wrist": 122},
        },
    )
