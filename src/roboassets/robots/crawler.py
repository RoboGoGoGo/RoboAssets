"""Low inspection crawler with independently folding front flippers and a sensor mast.

The shoes and road wheels form a fixed rest envelope. Only the flippers,
lift and camera joints move in this inspection rig.
"""

from math import cos, radians, sin

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .bodywork import panel
from .hardware import amber, cyan, cylinder, pin, shell, slate, stereo, stop, visor
from .kinematics import robot


def _track(sign):
    x = 210 * sign
    # A continuous rubber carcass beneath the raised cross bars. Two semicircular
    # returns follow the drive and tension wheels at the ends of the belt.
    yield panel(slate, 82, 464, 76, x, 0, 99, 23)
    for y in (-210, 210):
        yield rod(c.iron, "x", 103, 157, x, y, 13.5)
        yield rod(amber, "x", 14, 127, sign * 267, y, 28.5)
        yield rod(slate, "x", 13, 91, sign * 276, y, 46.5)
        yield rod(c.steel, "x", 7, 38, sign * 284, y, 73)
        for i in range(8):
            a = radians(i * 45)
            yield rod(visor, "x", 6, 12, sign * 275, y + 54 * sin(a), 86 + 54 * cos(a))
        for i in range(1, 10):
            angle = i * 18 * (1 if y > 0 else -1)
            a = radians(angle)
            yield panel(c.rubber, 109, 29, 16, x, y + 83 * sin(a), 92 + 83 * cos(a), 5, roll=-angle)
    for z in (7, 177):
        yield panel(c.rubber, 99, 451, 12, x, 0, z, 5)
        yield from row(16, 28, panel(c.rubber, 110, 18, 14, x, 0, z, 5), "y")
    for y in (-102, 0, 102):
        yield rod(c.iron, "x", 96, 96, x, y, 14)
        yield rod(c.steel, "x", 12, 68, sign * 260, y, 28)
        yield rod(visor, "x", 8, 43, sign * 270, y, 40.5)
        yield rod(amber, "x", 5, 18, sign * 276, y, 53)
    yield panel(slate, 23, 276, 32, sign * 262, 0, 128, 11)
    yield from row(3, 111, rod(c.steel, "x", 12, 18, sign * 274, 0, 119), "y")


def _flipper(hand, sign):
    # The front pair rotate outboard of the return rollers. At zero the
    # rollers are 42 mm above the floor, useful for crossing a low threshold.
    x = sign * 321.5
    return (
        hand + "_flipper",
        "base",
        "-x",
        (x, -210, 92),
        (-8, 116),
        2.13,
        51,
        1.2,
        (
            rod(c.iron, "x", 55, 112, x, -210, 36),
            panel(amber, 43, 281, 64, x, -334, 92, 17),
            panel(slate, 11, 203, 33, sign * 336, -337, 92, 5),
            panel(c.rubber, 46, 261, 19, x, -333, 134, 8),
            panel(c.rubber, 46, 261, 19, x, -333, 50, 8),
            *row(7, 32, B(slate, 49, 14, 8, x, -340, 141), "y"),
            cylinder(hand + "_toe", c.rubber, "x", 49, 100, x, -457, 42),
            rod(amber, "x", 54, 68, x, -457, 58),
            rod(slate, "x", 58, 36, x, -457, 74),
            rod(c.steel, "x", 63, 46, x, -210, 69),
            rod(visor, "x", 68, 19, x, -210, 82.5),
        ),
    )


def _body():
    yield panel(slate, 332, 538, 117, 0, 0, 103, 34)
    yield panel(amber, 354, 516, 64, 0, 0, 178, 26)
    yield panel(slate, 324, 411, 33, 0, 20, 211, 14)
    yield panel(visor, 273, 33, 73, 0, -259, 145, 13)
    yield from stereo("forward_camera", 0, -271, 148, 95)
    for s in (-1, 1):
        yield from _track(s)
        yield rod(c.iron, "y", 43, 49, 112 * s, -269, 121)
        yield rod(shell, "y", 15, 36, 112 * s, -292, 128)
        yield panel(amber, 55, 318, 29, 132 * s, 16, 229, 13)
        yield from row(6, 37, B(visor, 29, 13, 5, 132 * s, 19, 241), "y")
        yield rod(c.red, "y", 12, 28, 110 * s, 269, 137)
    yield from stop(-111, 171, 229)
    yield panel(visor, 195, 85, 28, 0, -126, 238, 12)
    yield from row(5, 23, B(cyan, 12, 27, 5, 0, -126, 251))
    yield rod(slate, "z", 33, 167, 0, 4, 227)
    # Split the mast casing into four walls so the sliding column has a
    # continuous bore in both the room contacts and the exported URDF.
    for sign in (-1, 1):
        yield panel(amber, 23, 124, 164, sign * 53, 4, 342, 11)
        yield B(amber, 86, 20, 164, 0, 4 + sign * 51.5, 260)
        yield panel(slate, 29, 133, 26, sign * 55, 4, 417, 8)
        yield B(slate, 85, 25, 26, 0, 4 + sign * 53, 404)


def _sensors():
    yield (
        "mast",
        "base",
        "slide_z",
        (0, 4, 430),
        (0, 147),
        1.86,
        112,
        0.19,
        (
            rod(c.steel, "z", 187, 75, 0, 4, 260),
            rod(visor, "z", 12, 117, 0, 4, 447),
            rod(cyan, "z", 5, 119, 0, 4, 459),
        ),
    )
    yield (
        "pan",
        "mast",
        "z",
        (0, 4, 464),
        (-172, 172),
        1.1,
        6.2,
        1.9,
        (
            rod(slate, "z", 18, 148, 0, 4, 464),
            panel(slate, 251, 99, 28, 0, 4, 491, 13),
            *row(2, 238, panel(amber, 28, 82, 170, 0, 4, 566.5, 12)),
            *row(2, 245, rod(slate, "x", 35, 67, 0, 4, 597.5)),
            *row(2, 282, rod(c.steel, "x", 7, 36, 0, 4, 613)),
        ),
    )
    yield (
        "tilt",
        "pan",
        "x",
        (0, 4, 631),
        (-68, 86),
        1.42,
        4.9,
        1.5,
        (
            rod(c.steel, "x", 210, 29, 0, 4, 616.5),
            panel(amber, 207, 134, 123, 0, 4, 631, 36),
            panel(visor, 181, 21, 94, 0, -60, 631, 10),
            rod(slate, "y", 24, 81, -44, -75, 590.5),
            rod(c.steel, "y", 13, 67, -44, -87, 597.5),
            cylinder("zoom_lens", visor, "y", 12, 52, -44, -97, 605),
            rod(c.glass, "y", 4, 33, -44, -104, 614.5),
            rod(c.iron, "y", 17, 59, 45, -76, 601.5),
            cylinder("thermal_lens", visor, "y", 14, 42, 45, -87, 610),
            rod(c.brass, "y", 9, 26, 45, -98, 618),
            *row(4, 31, B(shell, 21, 48, 5, 0, 11, 690)),
        ),
    )


def tracked_crawler():
    return robot(
        "tracked_robots",
        "infrastructure",
        23.1,
        tuple(_body()),
        (_flipper("left", 1), _flipper("right", -1), *_sensors()),
        (
            pin("wide", "forward_camera", "navigate", (0, -1, 0)),
            pin("optical", "zoom_lens", "inspect", (0, -1, 0)),
            pin("thermal", "thermal_lens", "survey", (0, -1, 0)),
            pin("stop", "mushroom", "press stop"),
            *(pin(k + "_tip", k + "_toe", "climb", (0, -1, 0)) for k in ("left", "right")),
        ),
        {
            "threshold": {"left_flipper": 31, "right_flipper": 31, "tilt": 19},
            "pipe_scan": {"mast": 141, "pan": -65, "tilt": -24},
            "read_gauge": {"mast": 145, "pan": -90, "tilt": -12},
            "low_view": {"mast": 64, "pan": 40, "tilt": 55},
            "stow": {"left_flipper": 109, "right_flipper": 109, "pan": 162, "tilt": 45},
        },
        mobile=True,
    )
