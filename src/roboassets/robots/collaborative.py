"""Seven-axis collaborative concept with a three-slide centering hand."""

from math import cos, pi, radians, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import casing, panel
from .hardware import cyan, cylinder, indigo, pin, shell, slate, visor
from .kinematics import robot


def _fingers(x, y, z):
    for i in range(3):
        angle = (30 + 120 * i) % 360
        a, b = cos(radians(angle)), sin(radians(angle))
        u, v = x + 65 * a, y + 65 * b
        yield (
            f"finger_{i + 1}",
            "tool_spin",
            ("prismatic", (-a, -b, 0)),
            (u, v, z),
            (0, 38),
            0.083,
            41,
            0.09,
            (
                panel(c.steel, 37, 21, 18, u - 5 * a, v - 5 * b, z - 9, 4, yaw=angle),
                panel(slate, 19, 19, 74, u, v, z - 47, 7, yaw=angle),
                panel(indigo, 6, 15, 38, u + 10 * a, v + 10 * b, z - 41, 2, yaw=angle),
                cylinder(f"pad_{i + 1}", c.rubber, "z", 36, 14, u - 14 * a, v - 14 * b, z - 87),
            ),
        )


def _contacts():
    for i in range(3):
        angle = radians(30 + 120 * i)
        yield pin(
            f"contact_{i + 1}",
            f"pad_{i + 1}",
            "center grasp release",
            (-cos(angle), -sin(angle), 0),
        )


def collaborative():
    # The arm bends in XZ, with a concentric upper roll and an oblique forearm
    # roll. Motor stacks alternate between the sides of the load-bearing links.
    a, e = -195, 596
    angle = radians(28)
    dx, dz = cos(angle), -sin(angle)
    x, y, z = a + 366 * dx, -5, e + 366 * dz

    def sleeve(stock, start, end, diameter, radius):
        t = (start + end) / 2
        return casing(
            stock,
            "cylinder",
            (diameter, diameter, end - start),
            (a + t * dx, 60, e + t * dz),
            (0, pi / 2 + angle, 0),
            radius,
            "",
        )

    hand_z = z - 153
    closed = {f"finger_{i + 1}": 28 for i in range(3)}
    lower = {"shoulder": 26, "elbow": -1, "wrist": -25}
    return robot(
        "robot_arms",
        "assembly",
        4.2,
        (
            panel(slate, 282, 312, 18, a, 16, 9, 8),
            *row(2, 226, rod(c.steel, "z", 11, 23, a, 110, 18)),
            *row(2, 226, rod(c.steel, "z", 11, 23, a, -110, 18)),
            rod(shell, "z", 45, 222, a, 0, 18),
            rod(slate, "z", 18, 206, a, 0, 63),
            rod(cyan, "z", 6, 208, a, 0, 74),
            rod(c.steel, "z", 6, 195, a, 0, 81),
            panel(visor, 105, 39, 38, a, -97, 40, 12),
            *row(2, 58, rod(c.steel, "y", 8, 26, a, -119, 27)),
            *row(2, 58, rod(visor, "y", 6, 19, a, -126, 30.5)),
            B(shell, 112, 54, 6, a, 141, 18, "top"),
        ),
        (
            (
                "base_turn",
                "base",
                "z",
                (a, 0, 87),
                (-175, 175),
                3.1,
                96,
                2.3,
                (
                    rod(indigo, "z", 39, 192, a, 0, 87),
                    panel(shell, 158, 100, 160, a, 49, 167, 48),
                    rod(shell, "y", 99, 155, a, 50, 142.5),
                    rod(indigo, "y", 28, 141, a, 102, 149.5),
                    rod(slate, "y", 8, 96, a, 119, 172),
                    rod(c.steel, "y", 4, 73, a, 125, 183.5),
                    rod(slate, "y", 12, 139, a, -4, 150.5),
                ),
            ),
            (
                "shoulder",
                "base_turn",
                "y",
                (a, -10, 220),
                (-100, 114),
                2.34,
                114,
                2.05,
                (
                    rod(shell, "y", 84, 147, a, -52, 146.5),
                    rod(indigo, "y", 19, 130, a, -100, 155),
                    rod(slate, "y", 8, 100, a, -113, 170),
                    rod(c.steel, "y", 6, 70, a, -119, 185),
                    rod(shell, "y", 6, 47, a, -124, 196.5),
                    panel(shell, 124, 91, 199, a, -54, 300, 44),
                    rod(slate, "z", 17, 105, a, -54, 387),
                    rod(c.steel, "z", 9, 103, a, -54, 404),
                    panel(slate, 37, 5, 78, a, -100, 336, 2),
                    *row(4, 11, B(c.steel, 18, 3, 3, a, -103, 335), "z"),
                ),
            ),
            (
                "upper_roll",
                "shoulder",
                "z",
                (a, -54, 413),
                (-170, 170),
                1.9,
                57,
                2.45,
                (
                    rod(indigo, "z", 23, 109, a, -54, 413),
                    rod(cyan, "z", 6, 108, a, -54, 436),
                    panel(shell, 114, 99, 174, a, -54, 516, 48),
                    rod(shell, "y", 100, 131, a, -54, 530.5),
                    rod(indigo, "y", 17, 114, a, -107, 539),
                    rod(c.steel, "y", 6, 83, a, -118, 554.5),
                    rod(slate, "y", 6, 65, a, -124, 563.5),
                    rod(c.steel, "y", 16, 101, a, 4, 545.5),
                ),
            ),
            (
                "elbow",
                "upper_roll",
                "y",
                (a, 12, e),
                (-80, 125),
                1.72,
                51,
                2.55,
                (
                    rod(indigo, "y", 96, 131, a, 60, e - 65.5),
                    rod(slate, "y", 9, 97, a, 111, e - 48.5),
                    rod(shell, "y", 8, 70, a, 119, e - 35),
                    sleeve(indigo, 25, 86, 91, 13),
                    sleeve(shell, 62, 200, 92, 19),
                    sleeve(slate, 191, 204, 83, 4),
                    sleeve(c.steel, 204, 212, 81, 2),
                ),
            ),
            (
                "forearm_roll",
                "elbow",
                ("revolute", (dx, 0, dz)),
                (a + 212 * dx, 60, e + 212 * dz),
                (-175, 175),
                0.83,
                23,
                3.5,
                (
                    sleeve(indigo, 212, 239, 86, 7),
                    sleeve(shell, 231, 360, 82, 20),
                    rod(shell, "y", 68, 99, x, 60, z - 49.5),
                    rod(slate, "y", 9, 72, x, 96, z - 36),
                    rod(c.steel, "y", 9, 84, x, 22.5, z - 42),
                ),
            ),
            (
                "wrist",
                "forearm_roll",
                "y",
                (x, 18, z),
                (-110, 95),
                0.55,
                16,
                3.7,
                (
                    rod(indigo, "y", 62, 95, x, -13, z - 47.5),
                    rod(c.steel, "y", 8, 71, x, -47, z - 35.5),
                    rod(visor, "y", 8, 51, x, -54, z - 25.5),
                    panel(indigo, 79, 61, 84, x, -13, z - 38, 27),
                    rod(slate, "z", 22, 83, x, y, z - 95),
                ),
            ),
            (
                "tool_spin",
                "wrist",
                "z",
                (x, y, z - 95),
                (-180, 180),
                0.56,
                13,
                5,
                (
                    cylinder("tool_flange", c.steel, "z", 14, 76, x, y, z - 109),
                    rod(visor, "z", 19, 101, x, y, z - 128),
                    rod(shell, "z", 31, 167, x, y, z - 153),
                    rod(indigo, "z", 8, 168, x, y, z - 149),
                    cylinder("depth_sensor", visor, "z", 13, 33, x, y, hand_z - 13),
                    rod(c.glass, "z", 6, 20, x, y, hand_z - 19),
                    *(
                        panel(
                            slate,
                            57,
                            23,
                            9,
                            x + 48 * cos(radians(t)),
                            y + 48 * sin(radians(t)),
                            hand_z,
                            4,
                            yaw=t,
                        )
                        for t in (30, 150, 270)
                    ),
                ),
            ),
            *_fingers(x, y, hand_z),
        ),
        (
            pin("flange", "tool_flange", "position", (0, 0, -1)),
            pin("depth", "depth_sensor", "inspect", (0, 0, -1)),
            *_contacts(),
        ),
        {
            "lower": lower,
            "center": {**lower, **closed},
            "handoff": {"base_turn": -48, "shoulder": 15, "elbow": -45, "wrist": 30, **closed},
            "inspect": {
                "base_turn": 24,
                "upper_roll": -36,
                "elbow": -24,
                "forearm_roll": 43,
                "wrist": 14,
                "tool_spin": -35,
            },
        },
    )
