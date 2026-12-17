"""Panda simulation arm in the RoboPhysics home frame, facing catalog -Y.

The original shells approximate the envelope. The pivot, inertial and joint
data come from the reference in data/panda.NOTICE.txt. As in the reference
the second slider opens in the negative direction.
"""

import json
from dataclasses import replace
from importlib.resources import files
from math import atan2, cos, pi, sin, sqrt

from .. import construction as c
from ..construction import Design, rod, row
from .bodywork import casing, panel
from .hardware import cyan, cylinder, pin, shell, visor
from .kinematics import Axis, Blueprint, Inertial


def _pedestal():
    return (
        panel(c.iron, 227, 280, 12, 0, 26, 6, 5),
        panel(c.steel, 222, 275, 11, 0, 26, 17.5, 5),
        *(b for y in (-91, 135) for b in row(2, 178, rod(c.iron, "z", 6, 16, 0, y, 23))),
        panel(c.iron, 133, 78, 38, 0, 106, 42, 12),
        panel(shell, 104, 54, 6, 0, 111, 64, 2, "top"),
        *row(2, 58, rod(c.steel, "y", 13, 26, 0, 150, 29)),
        *row(2, 58, rod(visor, "y", 5, 21, 0, 159, 31.5)),
        rod(shell, "z", 54, 160, 0, 0, 23),
        rod(visor, "z", 18, 153, 0, 0, 77),
        rod(cyan, "z", 5, 154, 0, 0, 81),
        rod(c.steel, "z", 9, 136, 0, 0, 95),
    )


def _drum(stock, diameter, length, xyz, radius, roll=0, pitch=0):
    return casing(
        stock, "cylinder", (diameter, diameter, length), xyz, (roll, pitch, 0), radius, ""
    )


def _hub(side, y, z, diameter):
    # Both halves turn about the same shaft. Give the service side a
    # recessed, bolted inspection cap and the drive side a blank cover.
    s = diameter / 120
    yield _drum(shell, diameter, 61 * s, (side * 32 * s, y, z), 18 * s, pitch=pi / 2)
    if side > 0:
        yield _drum(visor, 72 * s, 7 * s, (64 * s, y, z), 3 * s, pitch=pi / 2)
        yield _drum(c.steel, 52 * s, 3 * s, (68 * s, y, z), s, pitch=pi / 2)
        yield _drum(shell, 40 * s, 3 * s, (70 * s, y, z), s, pitch=pi / 2)
        for i in range(6):
            angle = pi * i / 3
            yield rod(
                c.iron,
                "x",
                2 * s,
                5 * s,
                70 * s,
                y + 22 * s * cos(angle),
                z + (22 * sin(angle) - 2.5) * s,
            )
    else:
        yield _drum(c.iron, diameter - 3, 6 * s, (0, y, z), 2 * s, pitch=pi / 2)
        yield _drum(c.steel, 61 * s, 5 * s, (-63 * s, y, z), 2 * s, pitch=pi / 2)
        yield _drum(visor, 47 * s, 4 * s, (-66 * s, y, z), s, pitch=pi / 2)


def _boom(joints):
    _, y3, z3 = (1000 * x for x in joints["joint3"]["origin"])
    _, y4, z4 = (1000 * x for x in joints["joint4"]["origin"])
    _, y5, z5 = (1000 * x for x in joints["joint5"]["origin"])
    _, y7, z7 = (1000 * x for x in joints["joint7"]["origin"])

    def diagonal(stock, diameter, start, end, radius):
        d = (start + end) / (2 * sqrt(2))
        return _drum(stock, diameter, end - start, (0, d, 333 + d), radius, -pi / 4)

    def forearm(stock, diameter, start, end, radius):
        return _drum(stock, diameter, end - start, (0, (start + end) / 2, z5), radius, pi / 2)

    return (
        (
            _drum(shell, 139, 162, (0, 0, 185), 23),
            panel(shell, 76, 120, 168, -32, 0, 260, 35),
            *_hub(-1, 0, 333, 136),
            panel(visor, 30, 6, 74, 0, -67, 190, 2),
            *row(3, 7, panel(cyan, 3, 2, 24, 0, -70, 201, 0.9)),
            rod(c.steel, "y", 5, 15, 0, -72, 161),
        ),
        (
            *_hub(1, 0, 333, 136),
            panel(shell, 75, 115, 154, 32, 52, 385, 35, roll=-45),
            diagonal(shell, 118, 88, 209, 29),
            diagonal(c.iron, 113, 209, 222, 3),
            diagonal(c.steel, 110, 222, 230, 2),
        ),
        (
            diagonal(shell, 117, 230, 312, 27),
            casing(shell, "ellipsoid", (106, 122, 122), (-10, y3, z3), (0, 0, 0), 0, "elbow"),
            panel(shell, 65, 117, 127, -29, (y3 + y4) / 2, (z3 + z4) / 2, 30, roll=45),
            *_hub(-1, y4, z4, 121),
        ),
        (
            *_hub(1, y4, z4, 121),
            panel(shell, 66, 114, 119, 28, y4, z4 + 39, 30),
            forearm(shell, 115, 84, 218, 41),
            forearm(c.iron, 112, 68, 84, 4),
            forearm(c.steel, 108, 60, 68, 2),
        ),
        (
            forearm(shell, 111, -91, 60, 27),
            panel(shell, 65, 188, 101, -24, -137, z5, 30),
            panel(c.iron, 40, 126, 8, 0, -12, z5 + 54, 3),
            *row(4, 14, panel(c.steel, 22, 4, 2, 0, 12, z5 + 58, 0.8), "y"),
            *_hub(-1, y5, z5, 106),
        ),
        (
            *_hub(1, y5, z5, 106),
            panel(shell, 59, 123, 100, 26, (y5 + y7) / 2, z5, 28),
            _drum(shell, 96, 106, (0, y7, z7 - 8), 34),
            rod(visor, "z", 12, 91, 0, y7, z7 - 73),
            rod(cyan, "z", 5, 93, 0, y7, z7 - 71),
        ),
    )


def _gripper(joints):
    _, y, z = (1000 * x for x in joints["joint7"]["origin"])
    wrist = z - 106.5
    yield (
        rod(c.steel, "z", 18, 84, 0, y, z - 91),
        cylinder("flange", c.iron, "z", 15.5, 91, 0, y, wrist),
        panel(c.iron, 147, 58, 48, 0, y, wrist - 24, 19),
        panel(shell, 137, 61, 35, 0, y, wrist - 21, 14),
        panel(visor, 68, 6, 15, 0, y - 30, wrist - 21, 2),
        panel(cyan, 18, 2, 3, 0, y - 33, wrist - 21, 0.9),
        *row(2, 104, rod(c.iron, "y", 6, 8, 0, y - 30, wrist - 25)),
        panel(c.steel, 118, 34, 4.4, 0, y, wrist - 50.2, 2),
        panel(visor, 110, 16, 3, 0, y, wrist - 51, 1),
    )
    for index, side, sign in ((1, "left", -1), (2, "right", 1)):
        axis = joints[f"finger_joint{index}"]["axis"]
        angle = atan2(-axis[1], -axis[0])
        dx, dy = sign * cos(angle), sign * sin(angle)

        def jaw(stock, offset, depth, dimensions, edge, name="", dx=dx, dy=dy, angle=angle):
            return casing(
                stock,
                "box",
                dimensions,
                (dx * (38 + offset), y + dy * (38 + offset), wrist - 52.4 - depth),
                (0, 0, angle),
                edge,
                name,
            )

        pad = jaw(c.rubber, 2, 41, (4, 19, 28), 1.3, side + "_pad")
        yield (
            jaw(c.steel, 10, 5, (18, 29, 10), 2),
            jaw(c.iron, 10, 30, (12, 21, 52), 4),
            jaw(c.steel, 16, 17, (2, 10, 10), 0.9),
            jaw(visor, 17, 17, (1, 6, 6), 0.4),
            pad,
            *(jaw(c.rubber, 16, d, (1.5, 15, 2), 0.6) for d in (34, 41, 48)),
        )


def _poses():
    # Vertical pinch, 64 mm opening. Mirror the base and wrist to keep the
    # cup handle facing the customer at both stations. The small residual
    # yaw compensates for the simulator's rounded mounting quaternion.
    def station(side, height, tilt):
        turn = side * 0.334736837317
        return (turn, height, 0, tilt, 0, height - tilt, turn + 0.000492624376)

    lower = (1.174049169151, -0.065384491835)
    raised = (0.78456155438, -0.059509561999)
    configurations = {
        "grasp": station(-1, *lower),
        "lift": station(-1, *raised),
        "carry": (
            -0.358614121518,
            0.668510564314,
            0.36,
            -0.133726504587,
            0.059542693311,
            0.808782364677,
            -0.043473340477,
        ),
        "lower": station(1, *raised),
        "serve": station(1, *lower),
        "release": station(1, *lower),
    }
    for name, values in configurations.items():
        q = {f"joint{i}": v for i, v in enumerate(values, 1) if v}
        if name != "release":
            q.update(finger_joint1=-0.006, finger_joint2=0.006)
        yield name, tuple(q.items())


def panda():
    source = json.loads(files("roboassets").joinpath("data/panda.json").read_text())
    joints = source["joints"]
    members = [replace(b, name=b.name or f"base_{i}") for i, b in enumerate(_pedestal())]
    axes = []
    sites = [pin("wrist", "flange", "attach", (0, 0, -1))]
    parts = (*_boom(joints), *_gripper(joints))
    speeds = (2.17, 2.17, 2.17, 2.17, 2.61, 2.61, 2.61, 0.2, 0.2)
    for (name, j), blocks, speed in zip(joints.items(), parts, speeds, strict=True):
        group = [replace(b, name=b.name or f"{name}_{i}") for i, b in enumerate(blocks)]
        members.extend(group)
        ref = j["home"]
        lo, hi = j["limits"]
        axes.append(
            Axis(
                name,
                j["parent"],
                j["type"],
                tuple(j["axis"]),
                tuple(j["origin"]),
                lo - ref,
                hi - ref,
                j["mass"],
                j["effort"],
                speed,
                tuple(b.name for b in group),
                ref,
                Inertial(tuple(j["center"]), tuple(map(tuple, j["tensor"]))),
            )
        )
        if j["type"] == "prismatic":
            pad = next(b for b in group if b.name.endswith("_pad"))
            # Contact is 2 mm inward along the rotated pad normal. Sites
            # use fractions of the enclosing box in asset coordinates.
            sign = -1 if ref > 0 else 1
            offset = tuple(
                4 * axis * sign / extent
                for axis, extent in zip(j["axis"], (pad.width, pad.depth, pad.height), strict=True)
            )
            sites.append(pin(pad.name.replace("_pad", "_contact"), pad.name, "grasp", offset))
    design = Design(
        "robot_arms", "assembly", ("attach", "grasp"), 0, tuple(members), (), None, tuple(sites)
    )
    return Blueprint(design, source["base_mass"], tuple(axes), tuple(_poses()))
