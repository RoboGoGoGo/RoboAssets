"""Robot manipulators. The neutral geometry is shared by Studio, GLB and URDF."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rim, rod, row
from .hardware import amber, cyan, cylinder, pin, shell, slate, turquoise, visor
from .kinematics import robot


def _parallel_jaws(x, y, z, parent):
    # Origins at the guide under the hand. Two motors can move independently.
    for sign, side in ((-1, "left"), (1, "right")):
        yield (
            side + "_jaw",
            parent,
            "slide_x" if sign == -1 else "slide_-x",
            (x + sign * 52, y, z),
            (0, 33),
            0.075,
            28,
            0.16,
            (
                B(c.steel, 24, 34, 15, x + sign * 52, y, z - 15),
                B(slate, 14, 27, 65, x + sign * 52, y, z - 80),
                B(c.rubber, 6, 27, 32, x + sign * 42, y, z - 80, side + "_pad"),
                rod(amber, "y", 5, 10, x + sign * 52, y - 16, z - 31),
            ),
        )


def _jaw_sites():
    return (
        pin("left_contact", "left_pad", "grasp", (1, 0, 0)),
        pin("right_contact", "right_pad", "grasp", (-1, 0, 0)),
    )


def _scara():
    # 320 and 316 mm arms. The forearm wraps around a clear vertical guide.
    x, y = 110, -166
    return robot(
        "robot_arms",
        "assembly",
        9.5,
        (
            B(slate, 266, 317, 28, -210, 177.5),
            B(shell, 172, 66, 7, -210, 289, 28, "top"),
            *row(2, 209, rod(c.steel, "z", 14, 26, -210, 59, 28)),
            *row(2, 209, rod(c.steel, "z", 14, 26, -210, 290, 28)),
            rod(turquoise, "z", 60, 209, -210, 150, 28),
            rod(shell, "z", 198, 156, -210, 150, 88),
            rod(slate, "z", 32, 166, -210, 150, 286),
            rod(cyan, "z", 10, 142, -210, 150, 318),
        ),
        (
            (
                "shoulder",
                "base",
                "z",
                (-210, 150, 328),
                (-95, 105),
                2.8,
                48,
                3.1,
                (
                    rod(turquoise, "z", 84, 148, -210, 150, 328),
                    B(turquoise, 320, 126, 84, -50, 150, 328),
                    rod(turquoise, "z", 84, 126, x, 150, 328),
                    rod(shell, "z", 29, 109, -210, 150, 412),
                    rod(slate, "z", 7, 56, -210, 150, 441),
                    B(visor, 123, 6, 26, -45, 84, 358),
                    *row(4, 19, B(cyan, 8, 3, 10, -45, 79.5, 366)),
                    *row(4, 17, B(slate, 10, 74, 3, -74, 150, 412)),
                ),
            ),
            (
                "elbow",
                "shoulder",
                "z",
                (x, 150, 412),
                (-62, 125),
                1.75,
                26,
                3.7,
                (
                    rod(slate, "z", 20, 116, x, 150, 412),
                    rod(shell, "z", 91, 138, x, 150, 432),
                    B(shell, 120, 256, 91, x, 22, 432),
                    *rim(turquoise, 120, 120, 91, 32, x=x, y=y, z=432),
                    *rim(slate, 110, 110, 13, 27, x=x, y=y, z=523),
                    rod(slate, "z", 19, 124, x, 150, 523),
                    rod(turquoise, "z", 29, 109, x, 150, 542),
                    B(turquoise, 8, 167, 22, x + 64, 16, 466),
                ),
            ),
            (
                "quill",
                "elbow",
                "slide_-z",
                (x, y, 432),
                (0, 125),
                0.61,
                170,
                0.35,
                (
                    rod(c.steel, "z", 413, 50, x, y, 308),
                    rod(slate, "z", 18, 79, x, y, 290),
                    rod(amber, "z", 18, 72, x, y, 721),
                    rod(slate, "z", 9, 49, x, y, 739),
                ),
            ),
            (
                "wrist",
                "quill",
                "z",
                (x, y, 290),
                (-180, 180),
                0.36,
                7,
                4.8,
                (
                    rod(turquoise, "z", 16, 79, x, y, 274),
                    rod(slate, "z", 24, 62, x, y, 250),
                    B(shell, 141, 56, 32, x, y, 218, "hand"),
                    cylinder("indicator", cyan, "y", 4, 12, x, y - 30, 228),
                ),
            ),
            *_parallel_jaws(x, y, 218, "wrist"),
        ),
        (pin("flange", "hand", "position", (0, 0, -1)), *_jaw_sites()),
        {
            "pick": {"quill": 125, "left_jaw": 14, "right_jaw": 14},
            "lift": {"left_jaw": 14, "right_jaw": 14},
            "transfer": {
                "shoulder": 42,
                "elbow": -24,
                "wrist": 72,
                "left_jaw": 14,
                "right_jaw": 14,
            },
            "release": {"shoulder": 42, "elbow": -24, "wrist": 72, "quill": 112},
        },
    )


def _six_axis():
    # Shoulder and elbow motors sit on opposite faces of the upper link.
    a, b = -315, 175
    return robot(
        "robot_arms",
        "production",
        23.0,
        (
            B(slate, 390, 442, 31, a, 95),
            B(c.steel, 145, 76, 11, a, 267, 31, "top"),
            *row(2, 314, rod(c.steel, "z", 17, 38, a, -82, 31)),
            *row(2, 314, rod(c.steel, "z", 17, 38, a, 262, 31)),
            rod(c.orange, "z", 80, 273, a, 60, 31),
            rod(slate, "z", 20, 236, a, 60, 111),
        ),
        (
            (
                "waist",
                "base",
                "z",
                (a, 60, 131),
                (-165, 165),
                8.0,
                230,
                2.1,
                (
                    rod(c.orange, "z", 39, 256, a, 60, 131),
                    B(c.orange, 198, 154, 105, a, 79, 170),
                    rod(c.orange, "y", 154, 198, a, 79, 176),
                    rod(c.iron, "y", 28, 146, a, 170, 202),
                    rod(amber, "y", 8, 95, a, 188, 227.5),
                    *row(3, 54, rod(c.steel, "y", 9, 18, a, -1, 186)),
                ),
            ),
            (
                "shoulder",
                "waist",
                "y",
                (a, 2, 275),
                (-85, 90),
                6.9,
                185,
                2.3,
                (
                    rod(c.orange, "y", 96, 180, a, -46, 185),
                    B(c.orange, 138, 96, 375, a, -46, 275),
                    B(slate, 88, 9, 182, a, -98.5, 384),
                    *row(4, 30, B(c.steel, 42, 5, 8, a, -105.5, 474), "z"),
                    rod(c.orange, "y", 96, 157, a, -46, 571.5),
                    *row(2, 375, rod(slate, "y", 20, 125, a, -104, 400), "z"),
                    *row(2, 375, rod(c.steel, "y", 8, 79, a, -118, 423), "z"),
                    *row(2, 375, rod(c.iron, "y", 5, 37, a, -124.5, 444), "z"),
                ),
            ),
            (
                "elbow",
                "shoulder",
                "y",
                (a, 2, 650),
                (-120, 85),
                4.1,
                122,
                2.75,
                (
                    rod(c.orange, "y", 106, 150, a, 55, 575),
                    B(c.orange, 321, 106, 112, -154.5, 55, 594),
                    B(slate, 182, 6, 47, -142, -1, 626.5),
                    B(amber, 116, 3, 7, -142, -5.5, 646.5),
                    rod(slate, "y", 22, 118, a, 119, 591),
                    rod(c.steel, "y", 9, 76, a, 134.5, 612),
                    rod(slate, "x", 37, 127, 24.5, 55, 586.5),
                ),
            ),
            (
                "forearm",
                "elbow",
                "x",
                (43, 55, 650),
                (-180, 180),
                1.64,
                43,
                4.0,
                (
                    rod(c.steel, "x", 12, 119, 49, 55, 590.5),
                    rod(c.orange, "x", 57, 123, 83.5, 55, 588.5),
                    B(c.orange, 63, 60, 101, 143.5, 83, 599.5),
                    rod(c.orange, "y", 60, 101, b, 83, 599.5),
                ),
            ),
            (
                "pitch",
                "forearm",
                "y",
                (b, 53, 650),
                (-105, 105),
                0.98,
                27,
                3.9,
                (
                    rod(c.orange, "y", 79, 98, b, 13.5, 601),
                    rod(slate, "y", 12, 82, b, -32, 609),
                    rod(c.steel, "y", 5, 46, b, -40.5, 627),
                    B(c.orange, 88, 79, 76, b, 13.5, 574),
                    rod(c.iron, "z", 17, 97, b, 13.5, 557),
                ),
            ),
            (
                "wrist",
                "pitch",
                "z",
                (b, 13.5, 557),
                (-180, 180),
                0.57,
                16,
                5.2,
                (
                    rod(c.steel, "z", 16, 86, b, 13.5, 541),
                    B(slate, 152, 65, 36, b, 13.5, 505, "hand"),
                    B(cyan, 41, 4, 7, b, -21, 519),
                ),
            ),
            *_parallel_jaws(b, 13.5, 505, "wrist"),
        ),
        (pin("flange", "hand", "position", (0, 0, -1)), *_jaw_sites()),
        {
            "reach": {"waist": -18, "shoulder": 25, "elbow": 18, "pitch": -43},
            "grasp": {
                "waist": -18,
                "shoulder": 25,
                "elbow": 18,
                "pitch": -43,
                "left_jaw": 19,
                "right_jaw": 19,
            },
            "present": {
                "waist": 33,
                "shoulder": -12,
                "elbow": 12,
                "forearm": 40,
                "pitch": 7,
                "wrist": 52,
                "left_jaw": 19,
                "right_jaw": 19,
            },
            "park": {"waist": 12, "shoulder": -26, "elbow": 40, "pitch": -14, "wrist": 75},
        },
    )


ARMS = {"scara_pick_robot": _scara(), "six_axis_robot": _six_axis()}
