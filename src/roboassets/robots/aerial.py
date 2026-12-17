"""A compact inspection quadrotor, landed, with a two-axis camera yoke."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, shell, slate, visor
from .kinematics import robot


def _inspection():
    airframe = [
        panel(slate, 153, 241, 39, 0, 0, 135, 18),
        panel(shell, 149, 233, 58, 0, 0, 167, 28),
        panel(visor, 105, 146, 18, 0, 19, 191, 8),
        panel(slate, 91, 126, 19, 0, 19, 198, 8, "battery"),
        *row(4, 13, B(cyan, 9, 5, 1, y=60, z=207.5)),
        rod(visor, "z", 2, 18, y=27, z=207.5),
        rod(cyan, "z", 1, 8, y=27, z=209.5),
        panel(visor, 111, 23, 26, 0, -111, 158, 10),
        *row(2, 76, rod(c.steel, "y", 6, 20, y=-123, z=148)),
        *row(2, 76, rod(c.glass, "y", 4, 15, y=-128, z=150.5)),
        *row(2, 172, rod(c.rubber, "y", 229, 17, z=0)),
        *row(2, 172, rod(slate, "y", 176, 22, z=10)),
        *row(2, 172, rod(amber, "y", 22, 20, y=-91, z=11)),
        rod(c.iron, "z", 25, 69, y=-70, z=94),
    ]
    rotors = []
    for i, side in ((-1, "left"), (1, "right")):
        for k, end in ((-1, "front"), (1, "rear")):
            x, y = i * 161, k * 161
            name = end + "_" + side
            direction = 1 if i == k else -1
            light = c.red if k == 1 else cyan
            airframe.extend(
                (
                    panel(slate, 166, 31, 21, i * 106, k * 106, 138, 8, yaw=direction * 45),
                    panel(shell, 139, 26, 14, i * 106, k * 106, 152, 6, yaw=direction * 45),
                    panel(slate, 18, 22, 116, i * 75, k * 65, 76, 7, pitch=-i * 12),
                    rod(slate, "z", 32, 56, x, y, 119),
                    rod(light, "z", 7, 47, x, y, 112),
                    rod(visor, "z", 19, 41, x, y, 151),
                    rod(c.steel, "z", 33, 38, x, y, 170),
                    rod(slate, "z", 8, 26, x, y, 203),
                    *row(4, 10, B(visor, 3, 4, 19, i * 74, k * 60, 151), "y"),
                )
            )
            prop = [
                cylinder(name + "_hub", visor, "z", 15, 28, x, y, 211),
                rod(c.steel, "z", 6, 14, x, y, 226),
            ]
            for sign in (-1, 1):
                dx, dy = (sign, 0) if direction > 0 else (0, sign)
                yaw = 0 if dx else 90
                prop.extend(
                    (
                        panel(
                            c.iron,
                            92,
                            22,
                            5,
                            x + dx * 52,
                            y + dy * 52,
                            218,
                            2,
                            roll=sign * 10,
                            yaw=yaw,
                        ),
                        panel(
                            c.iron,
                            33,
                            17,
                            4,
                            x + dx * 112,
                            y + dy * 112,
                            218,
                            1.8,
                            roll=sign * 7,
                            yaw=yaw,
                        ),
                        panel(
                            amber,
                            11,
                            15,
                            4,
                            x + dx * 133,
                            y + dy * 133,
                            218,
                            1.7,
                            roll=sign * 7,
                            yaw=yaw,
                        ),
                    )
                )
            rotors.append(
                (
                    name + "_rotor",
                    "base",
                    "z" if direction > 0 else "-z",
                    (x, y, 211),
                    (0, 360),
                    0.034,
                    0.18,
                    800,
                    tuple(prop),
                )
            )
    return robot(
        "aerial_robots",
        "inspection",
        2.18,
        airframe,
        (
            *rotors,
            (
                "gimbal_pan",
                "base",
                "z",
                (0, -70, 94),
                (-95, 95),
                0.082,
                0.36,
                3.3,
                (
                    rod(c.steel, "z", 10, 56, y=-70, z=84),
                    panel(slate, 94, 29, 11, 0, -70, 82, 5),
                    *row(2, 84, B(slate, 10, 27, 41, y=-70, z=41)),
                    *row(2, 94, rod(c.iron, "x", 15, 34, y=-70, z=24)),
                ),
            ),
            (
                "gimbal_tilt",
                "gimbal_pan",
                "x",
                (0, -70, 41),
                (-30, 89),
                0.134,
                0.42,
                3.3,
                (
                    panel(slate, 72, 52, 54, 0, -70, 41, 13),
                    rod(visor, "y", 18, 44, y=-102, z=19),
                    rod(c.steel, "y", 5, 40, y=-113.5, z=21),
                    rod(visor, "y", 8, 33, y=-120, z=24.5),
                    cylinder("lens", c.glass, "y", 3, 25, y=-125.5, z=28.5),
                    *row(2, 74, rod(c.steel, "x", 3, 20, y=-70, z=31)),
                ),
            ),
        ),
        (
            pin("optical_center", "lens", "observe inspect", (0, -1, 0)),
            pin("power_pack", "battery", "charge"),
            *(pin(j[0], j[-1][0].name, "rotate") for j in rotors),
        ),
        {
            "survey": {"gimbal_pan": -24, "gimbal_tilt": 28, **{j[0]: 35 for j in rotors}},
            "inspect": {"gimbal_pan": 29, "gimbal_tilt": 14, **{j[0]: 64 for j in rotors}},
            "look_up": {"gimbal_tilt": -19},
        },
        mobile=True,
    )


AERIAL = {"inspection_drone": _inspection()}
