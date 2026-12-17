"""Paired overhead arms sharing a metrology table.

Right, a camera and spring probe over a controller board. Left, four small
vacuum tips on the lands of an inspection coupon. Each column lifts separately.
"""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, shell, slate, stop, visor
from .kinematics import robot


def _bed():
    yield panel(slate, 1176, 788, 45, 0, 0, 22.5, 19)
    yield B(c.steel, 1138, 745, 19, 0, 0, 45, "top")
    yield panel(visor, 339, 9, 21, 0, -392, 22, 4)
    yield panel(cyan, 119, 4, 7, 0, -397, 22, 1.8)
    for i in (-1, 1):
        x = 440 * i
        yield panel(slate, 204, 169, 49, x, 281, 88, 12)
        yield panel(slate, 148, 128, 711, x, 302, 451, 23)
        yield panel(visor, 118, 23, 653, x, 240, 449, 10)
        yield from row(2, 94, rod(c.steel, "z", 666, 24, x, 215, 113))
        yield rod(c.iron, "z", 656, 29, x, 228, 122)
        yield panel(shell, 183, 178, 61, x, 276, 804, 18)
        yield rod(visor, "z", 16, 98, x, 271, 832)
        yield rod(amber, "z", 8, 88, x, 271, 848)
        yield rod(slate, "z", 34, 88, x, 271, 856)
        yield panel(shell, 71, 11, 523, x, 365, 447, 5)
        # Locating stops leave 2 mm clearance around the two removable pieces.
        w, d, px, py = (165, 110, 161, -154) if i > 0 else (117, 82, -139, -148)
        for side in (-1, 1):
            yield panel(slate, 12, 43, 15, px + side * (w / 2 + 8), py, 71.5, 5)
            yield panel(amber, 34, 9, 8, px, py + side * (d / 2 + 6.5), 68, 3)
        yield from row(5, 71, rod(visor, "z", 3, 11, i * 510, -119, 64), "y")
    yield panel(slate, 563, 140, 122, 0, 293, 125, 29)
    yield panel(visor, 355, 20, 75, 0, 219, 125, 9)
    yield panel(cyan, 208, 8, 17, 0, 207, 125, 3)
    yield from stop(201, 284, 186)
    for x in (-215, -183, -151):
        yield rod(visor, "z", 11, 22, x, 274, 186)
        yield rod(cyan, "z", 5, 12, x, 274, 197)
    yield panel(slate, 899, 77, 57, 0, 308, 740, 12)
    yield panel(shell, 153, 134, 79, 0, 265, 726, 21)
    yield rod(visor, "z", 38, 78, 0, 248, 658)
    yield cylinder("overview", c.glass, "z", 14, 51, 0, 248, 644)


def _tool(i, x, y):
    yield rod(c.steel, "z", 17, 79, x, y, 395)
    yield rod(slate, "z", 65, 85, x, y, 330)
    yield rod(amber, "z", 14, 85, x, y, 324)
    yield rod(c.iron, "z", 31, 58, x, y, 293)
    if i > 0:
        yield panel(slate, 149, 39, 36, x, y, 277, 8)
        for n in range(4):
            px = x - 54 + n * 36
            yield rod(c.brass, "z", 21, 16, px, y, 295)
            yield rod(c.steel, "z", 47, 12, px, y, 212)
            yield rod(visor, "z", 12, 21, px, y, 214)
            yield cylinder(f"vacuum_{n}", c.rubber, "z", 12, 17, px, y, 202)
    else:
        yield rod(shell, "z", 38, 49, x, y, 255)
        yield rod(c.brass, "z", 28, 18, x, y, 227)
        yield cylinder("probe_tip", c.steel, "z", 25, 5, x, y, 202)
        yield panel(slate, 79, 31, 28, x - 31, y, 298, 8)
        yield rod(visor, "z", 57, 45, x - 57, y, 239)
        yield rod(shell, "z", 7, 47, x - 57, y, 232)
        yield rod(cyan, "z", 5, 41, x - 57, y, 227)
        yield cylinder("macro", c.glass, "z", 9, 23, x - 57, y, 223)


def _arm(i, side):
    x, a, b = 440 * i, 161 * i, 145
    lift, shoulder, elbow, yaw = (side + "_" + s for s in ("lift", "shoulder", "elbow", "tool"))
    yield (
        lift,
        "base",
        "slide_z",
        (x, 215, 599),
        (-134, 58),
        5.93,
        515,
        0.42,
        (
            panel(slate, 153, 96, 194, x, 155, 596, 19),
            panel(shell, 160, 117, 119, x, 143, 648, 31),
            rod(visor, "z", 31, 132, x, b, 569),
            rod(amber, "z", 9, 122, x, b, 560),
            *row(2, 126, rod(c.steel, "y", 12, 27, x, 82, 639)),
            panel(cyan, 71, 9, 12, x, 82, 637, 4),
        ),
    )
    yield (
        shoulder,
        lift,
        "z",
        (x, b, 560),
        (-47, 86) if i == 1 else (-86, 47),
        2.18,
        63,
        2.9,
        (
            rod(slate, "z", 85, 128, x, b, 475),
            panel(shell, 311, 108, 77, (x + a) / 2, b, 519, 30),
            panel(slate, 169, 11, 24, (x + a) / 2, b - 54, 515, 5),
            panel(amber, 123, 5, 8, (x + a) / 2, b - 61, 515, 2),
            rod(shell, "z", 88, 129, a, b, 475),
            rod(visor, "z", 21, 108, a, b, 563),
            rod(amber, "z", 9, 109, a, b, 581),
            rod(slate, "z", 17, 90, a, b, 590),
            rod(c.steel, "z", 14, 87, a, b, 461),
        ),
    )
    yield (
        elbow,
        shoulder,
        "z",
        (a, b, 461),
        (-122, 122),
        1.8,
        44,
        3.25,
        (
            rod(slate, "z", 69, 118, a, b, 392),
            panel(slate, 95, 317, 67, a, -4.5, 427, 29),
            panel(shell, 86, 207, 21, a, -3, 457, 10),
            panel(amber, 9, 171, 13, a + 45 * i, -2, 421, 4),
            rod(shell, "z", 72, 111, a, -154, 400),
            rod(visor, "z", 33, 85, a, -154, 472),
            rod(c.steel, "z", 16, 87, a, -154, 505),
            rod(slate, "z", 46, 82, a, -154, 521),
            *row(3, 12, B(visor, 19, 4, 4, a, -209, 436), "z"),
        ),
    )
    yield (yaw, elbow, "z", (a, -154, 412), (-180, 180), 0.74, 11, 4.1, tuple(_tool(i, a, -154)))


def bimanual():
    return robot(
        "robot_arms",
        "assembly",
        33.6,
        tuple(_bed()),
        (*_arm(-1, "right"), *_arm(1, "left")),
        (
            pin("overview_camera", "overview", "inspect", (0, 0, -1)),
            pin("board_probe", "probe_tip", "test", (0, 0, -1)),
            pin("macro_camera", "macro", "inspect", (0, 0, -1)),
            *(pin(f"land_{j}", f"vacuum_{j}", "pick release", (0, 0, -1)) for j in range(4)),
        ),
        {
            "probe": {"right_lift": -129},
            "pick": {"left_lift": -100},
            "paired": {"right_lift": -129, "left_lift": -100},
            "separate": {
                "left_lift": 39,
                "left_shoulder": 25,
                "left_elbow": 18,
                "left_tool": -43,
                "right_lift": 54,
                "right_shoulder": -22,
                "right_elbow": -15,
                "right_tool": 37,
            },
        },
    )
