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


ARMS = {"scara_pick_robot": _scara()}
