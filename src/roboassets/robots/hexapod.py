"""Radially splayed survey walker with two alternating support triangles."""

from math import asin, atan2, cos, degrees, hypot, pi, radians, sin

from .. import construction as c
from ..construction import rod, row
from ..model import Finish
from .bodywork import casing, panel
from .hardware import cyan, lidar, pin, shell, slate, stereo, stop, visor
from .kinematics import robot

_lime = c.Stock("polymer", Finish((173, 210, 48), 0.37), 0.48)
_LEGS = tuple(
    (end + "_" + side, sign, k)
    for k, end in ((-1, "front"), (0, "middle"), (1, "rear"))
    for sign, side in ((-1, "left"), (1, "right"))
)


def _mount(sign, end):
    """Two chassis outriggers capture each vertical yaw bearing."""
    x, y = 134 * sign, 166 * end
    return (
        *(panel(slate, 75, 56, 15, 111 * sign, y, z, 6) for z in (180.5, 257.5)),
        *(rod(slate, "z", 15, 57, x, y, z) for z in (173, 250)),
        *(rod(c.steel, "z", 2, 44, x, y, z) for z in (188, 248)),
        rod(_lime, "z", 5, 45, x, y, 265),
        rod(c.iron, "z", 3, 20, x, y, 270),
        rod(c.steel, "z", 2, 10, x, y, 273),
    )


def _leg(key, sign, end):
    # Coordinates along the leg's radial plane. All three revolute axes
    # intersect it, even on the four legs splayed at 36 degrees.
    angle = radians(36 * end)
    dx, dy = sign * cos(angle), sin(angle)
    yaw = atan2(dy, dx)
    hinge = ("revolute", (-dy, dx, 0))

    def at(r, z, lateral=0):
        return (134 * sign + dx * r - dy * lateral, 166 * end + dy * r + dx * lateral, z)

    def beam(stock, w, d, h, r, z, edge, pitch=0, lateral=0):
        return panel(stock, w, d, h, *at(r, z, lateral), edge, pitch=pitch, yaw=degrees(yaw))

    def hub(stock, r, z, offset, diameter, width):
        return casing(
            stock,
            "cylinder",
            (diameter, diameter, width),
            at(r, z, offset),
            (pi / 2, 0, yaw),
            min(2.5, width / 3),
            "",
        )

    # A pair of narrow cheeks at each joint straddles the motor drum.
    yield (
        key + "_yaw",
        "base",
        "z",
        at(0, 219),
        (-34, 34),
        0.33,
        22,
        5,
        (
            rod(visor, "z", 58, 54, *at(0, 190)),
            rod(_lime, "z", 10, 55, *at(0, 214)),
            beam(slate, 38, 43, 40, 27, 219, 10),
            *(beam(slate, 64, 12, 41, 52, 219, 5, lateral=i * 25) for i in (-1, 1)),
            *(hub(slate, 84, 219, i * 25, 49, 12) for i in (-1, 1)),
            *(hub(c.steel, 84, 219, i * 33, 30, 4) for i in (-1, 1)),
            *(hub(visor, 84, 219, i * 36, 18, 2) for i in (-1, 1)),
        ),
    )
    tilt = -degrees(atan2(65, 141))
    yield (
        key + "_hip",
        key + "_yaw",
        hinge,
        at(84, 219),
        (-52, 36),
        0.42,
        30,
        5,
        (
            hub(_lime, 84, 219, 0, 62, 38),
            beam(_lime, 73, 38, 36, 84 + 141 * 0.35, 219 + 65 * 0.35, 14, tilt),
            beam(slate, 57, 24, 6, 128, 259, 2, tilt),
            *(
                beam(visor, 79, 10, 35, 84 + 141 * 0.76, 219 + 65 * 0.76, 4, tilt, i * 19)
                for i in (-1, 1)
            ),
            *(hub(slate, 225, 284, i * 19, 51, 10) for i in (-1, 1)),
            *(hub(_lime, 225, 284, i * 26, 33, 4) for i in (-1, 1)),
            *(hub(c.steel, 225, 284, i * 30, 15, 4) for i in (-1, 1)),
        ),
    )
    lower = -degrees(atan2(67, 261))
    yield (
        key + "_knee",
        key + "_hip",
        hinge,
        at(225, 284),
        (-47, 49),
        0.23,
        19,
        7,
        (
            hub(visor, 225, 284, 0, 54, 27.6),
            hub(c.steel, 225, 284, 0, 16, 28),
            beam(slate, 34, 27.6, 154, 225 + 67 * 0.32, 284 - 261 * 0.32, 12, lower),
            beam(_lime, 6, 17, 100, 265, 206, 2.8, lower),
            beam(c.iron, 22, 22, 128, 225 + 67 * 0.74, 284 - 261 * 0.74, 10, lower),
            beam(c.steel, 29, 27, 14, 225 + 67 * 0.595, 284 - 261 * 0.595, 5, lower),
            beam(_lime, 32, 30, 26, 225 + 67 * 0.9, 284 - 261 * 0.9, 10, lower),
            panel(c.rubber, 48, 48, 46, *at(292, 23), 22, key + "_foot"),
        ),
    )


def _tripod(right):
    swing = {}
    for key, sign, end in _LEGS:
        if (sign == right) == (end == 0):
            swing[key + "_yaw"] = -sign * 10
            swing[key + "_hip"] = -27
            swing[key + "_knee"] = 20
    return swing


def _step(height):
    """Place the front right pad flat above a riser, keeping its neutral shank angle."""
    pitch = degrees(atan2(65, 141) - asin((65 + height) / hypot(141, 65)))
    return {"front_right_yaw": -30, "front_right_hip": pitch, "front_right_knee": -pitch}


def survey_hexapod():
    return robot(
        "legged_robots",
        "inspection",
        5.2,
        (
            panel(slate, 191, 439, 89, 0, 0, 214, 36),
            panel(visor, 163, 362, 57, 0, 0, 181, 25),
            panel(_lime, 193, 436, 53, 0, 0, 253, 24),
            *(part for _, sign, end in _LEGS for part in _mount(sign, end)),
            panel(slate, 153, 269, 24, 0, 18, 282, 10, "backpack"),
            *row(2, 124, panel(c.steel, 11, 237, 13, 0, 18, 297, 4)),
            panel(visor, 90, 103, 9, 0, 54, 297, 4, "battery"),
            *row(5, 12, panel(cyan, 7, 12, 2, 0, 80, 302, 0.8)),
            *row(6, 9, panel(slate, 63, 4, 4, 0, 37, 302, 1.8), "y"),
            *row(2, 147, rod(slate, "z", 15, 18, y=-150, z=273)),
            *row(2, 147, rod(shell, "z", 9, 16, y=-150, z=288)),
            rod(slate, "z", 48, 66, y=-53, z=294),
            *lidar(0, -53, 342, 86),
            *stop(0, 121, 294),
            panel(slate, 162, 54, 69, 0, -208, 223, 20),
            *stereo("optics", 0, -235, 223, 84),
            panel(visor, 130, 21, 43, 0, 216, 217, 8),
            *row(2, 90, panel(c.red, 24, 4, 10, 0, 228.5, 217, 1.8)),
        ),
        [link for leg in _LEGS for link in _leg(*leg)],
        (
            pin("depth_camera", "optics", "inspect", (0, -1, 0)),
            pin("range_scan", "scanner", "scan map"),
            pin("battery", "battery", "charge"),
            pin("stop", "mushroom", "press stop"),
            *(pin(key, key + "_foot", "step balance", (0, 0, -1)) for key, _, _ in _LEGS),
        ),
        {
            "tripod_a": _tripod(1),
            "tripod_b": _tripod(-1),
            "clear_step": _step(82),
            "step_up": _step(64),
        },
        mobile=True,
    )
