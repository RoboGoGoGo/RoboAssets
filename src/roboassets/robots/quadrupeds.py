"""A twelve-axis inspection quadruped with a sprung-looking, fixed neutral stance."""

from math import atan2, degrees, hypot

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, slate, visor
from .kinematics import robot


def _leg(side, end, i, k):
    key = end + "_" + side
    x, y = i * 171, k * 226
    knee_y = k * 121
    hip_z, knee_z, ankle_z = 428, 238, 38
    # The front elbows and rear knees fold toward the middle of the chassis.
    upper = degrees(atan2(knee_y - y, hip_z - knee_z))
    lower = degrees(atan2(y - knee_y, knee_z - ankle_z))
    yield (
        key + "_roll",
        "base",
        "-y" if i == 1 else "y",
        (i * 127, y, hip_z),
        (-18, 36),
        0.84,
        52,
        7,
        (
            rod(slate, "y", 61, 44, i * 127, y + k * 0.5, 406),
            rod(visor, "y", 9, 37, i * 127, y + 35.5 * k, 409.5),
            rod(c.steel, "y", 4, 22, i * 127, y + 42 * k, 417),
            rod(c.iron, "x", 35, 58, i * 132.5, y, 399),
        ),
    )
    yield (
        key + "_hip",
        key + "_roll",
        "x",
        (i * 150, y, hip_z),
        (-55, 55),
        0.72,
        52,
        7,
        (
            rod(amber, "x", 42, 109, x, y, 373.5),
            rod(slate, "x", 13, 84, i * 198.5, y, 386),
            rod(c.iron, "x", 6, 63, i * 208, y, 396.5),
            rod(c.steel, "x", 3, 23, i * 212.5, y, 416.5),
            panel(amber, 42, 68, hypot(105, 190), x, 173.5 * k, 333, 19, roll=upper),
            panel(slate, 6, 34, 112, 195 * i, 173.5 * k, 333, 2.8, roll=upper),
            panel(c.iron, 4, 9, 77, 200 * i, 173.5 * k, 333, 1.8, roll=upper),
            rod(amber, "x", 42, 76, x, knee_y, 200),
            rod(c.steel, "x", 11, 56, 197.5 * i, knee_y, 210),
        ),
    )
    yield (
        key + "_knee",
        key + "_hip",
        "x",
        (203 * i, knee_y, knee_z),
        (-79, 43) if k == -1 else (-43, 79),
        0.37,
        44,
        8,
        (
            rod(slate, "x", 32, 69, 219 * i, knee_y, 203.5),
            rod(visor, "x", 6, 45, 238 * i, knee_y, 215.5),
            rod(c.steel, "x", 3, 22, 242.5 * i, knee_y, 227),
            panel(slate, 32, 42, hypot(105, 200), 219 * i, 173.5 * k, 138, 14, roll=lower),
            panel(amber, 5, 13, 112, 237.5 * i, 165 * k, 154, 2, roll=lower),
            rod(c.iron, "x", 39, 45, 219 * i, y, 15.5),
            panel(c.rubber, 53, 78, 38, 219 * i, y, 19, 17, key + "_foot"),
            panel(slate, 52, 53, 19, 219 * i, y, 37, 8),
        ),
    )


def _dog():
    hips = [
        (side, end, i, k)
        for k, end in ((-1, "front"), (1, "rear"))
        for i, side in ((-1, "left"), (1, "right"))
    ]
    links = [link for leg in hips for link in _leg(*leg)]
    crouch, wide, step, inspect = {}, {}, {}, {}
    for side, end, i, k in hips:
        name = end + "_" + side
        crouch[name + "_hip"] = -k * 20
        crouch[name + "_knee"] = k * 39
        wide[name + "_roll"] = 12
        if i * k > 0:
            step[name + "_hip"] = -k * 17 - 12
            step[name + "_knee"] = k * 32
        else:
            step[name + "_hip"] = 9
        if k < 0:
            inspect[name + "_hip"] = 21
            inspect[name + "_knee"] = -41
    return robot(
        "legged_robots",
        "inspection",
        10.2,
        (
            panel(visor, 195, 552, 102, 0, 0, 416, 44),
            panel(amber, 203, 516, 108, 0, 3, 456, 46),
            panel(slate, 168, 358, 44, 0, 0, 506, 21, "spine"),
            *row(2, 142, panel(c.iron, 16, 302, 12, 0, 0, 526, 5)),
            *row(2, 142, panel(c.steel, 6, 246, 4, 0, 0, 533, 1.7)),
            panel(visor, 93, 167, 18, 0, 48, 531, 8, "battery"),
            *row(5, 11, B(cyan, 7, 5, 2, y=86, z=540)),
            *row(2, 204, panel(slate, 12, 238, 58, 0, 7, 450, 5)),
            *(
                panel(visor, 5, 10, 36, i * 110, 14 * j, 450, 2, roll=-20)
                for i in (-1, 1)
                for j in range(-5, 6)
            ),
            panel(slate, 164, 98, 127, 0, -249, 446, 35),
            *(rod(slate, "y", 65, 76, i * 102, k * 163.5, 390) for i in (-1, 1) for k in (-1, 1)),
            panel(visor, 156, 41, 87, 0, -287, 450, 19, "optics"),
            *row(2, 93, rod(c.steel, "y", 10, 41, y=-307, z=433.5)),
            *row(2, 93, rod(c.iron, "y", 8, 33, y=-316, z=437.5)),
            *row(2, 93, rod(c.glass, "y", 4, 23, y=-322, z=442.5)),
            panel(cyan, 31, 4, 7, 0, -309, 447, 1.7),
            panel(visor, 136, 33, 58, 0, 264, 442, 15),
            *row(2, 86, B(c.red, 20, 5, 10, y=282, z=436)),
            rod(c.iron, "z", 22, 86, y=-112, z=527),
            cylinder("scanner", visor, "z", 31, 74, y=-112, z=549),
            rod(cyan, "z", 4, 74, y=-112, z=580),
            rod(slate, "z", 10, 78, y=-112, z=584),
        ),
        links,
        (
            pin("camera", "optics", "inspect", (0, -1, 0)),
            pin("range_scan", "scanner", "scan"),
            pin("backpack", "battery", "charge"),
            *(
                pin(end + "_" + side, end + "_" + side + "_foot", "step balance", (0, 0, -1))
                for side, end, _, _ in hips
            ),
        ),
        {"crouch": crouch, "wide": wide, "step": step, "inspect": inspect},
        mobile=True,
    )


LEGGED = {"robot_dog": _dog()}
