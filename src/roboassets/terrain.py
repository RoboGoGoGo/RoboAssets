"""Modular gait course, capture stand and scale references. All dimensions in mm."""

from math import atan2, cos, degrees, hypot, pi, radians, sin

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row
from .model import Finish
from .robots.bodywork import casing, panel
from .robots.hardware import amber, coral, cyan, shell, slate, visor

_frame = c.Stock("steel", Finish((22, 70, 83), 0.38, 0.21), 0.54)
_birch = c.Stock("wood", Finish((212, 170, 116), 0.62), 0.64)
_endgrain = c.Stock("wood", Finish((188, 131, 79), 0.74), 0.67)


def _step():
    # The rubber pad is 64 mm above the ground. Repeated instances can
    # form a narrow path for a single foot or be combined into a bank.
    yield panel(c.rubber, 142, 172, 9, 0, 0, 4.5, 3)
    yield panel(_frame, 138, 168, 40, 0, 0, 29, 9)
    yield panel(coral, 144, 174, 7, 0, 0, 52.5, 3)
    yield panel(slate, 132, 162, 8, 0, 0, 60, 3, "top")
    for i in (-1, 1):
        yield B(amber, 59, 3, 14, 0, i * 85.5, 23)
        yield from row(2, 110, rod(c.steel, "z", 4, 10, y=i * 70, z=60))


def _bridge():
    # Separate 84 mm slats have true 23 mm gaps all the way to the rails.
    for x in (-495, 495):
        yield B(_frame, 94, 600, 49, x, 0)
        for y in (-362, 362):
            yield B(amber, 156, 124, 49, x, y)
    for i in range(8):
        y = 107 * (i - 3.5)
        yield panel(_birch, 1080, 84, 28, 0, y, 63, 5)
        for sign in (-1, 1):
            yield B(_frame, 58, 84, 28, 569 * sign, y, 49)
            yield rod(c.steel, "z", 4, 17, 568 * sign, y, 74)


def _blocks():
    # Smooth approaches at each end and offset high spots across the lane.
    heights = (
        (29, 29, 29, 29, 29, 29),
        (52, 74, 43, 32, 55, 69),
        (73, 106, 73, 46, 94, 130),
        (105, 148, 112, 65, 42, 81),
        (67, 101, 55, 130, 78, 49),
        (32, 46, 97, 79, 113, 93),
        (28, 60, 43, 51, 66, 45),
        (29, 29, 29, 29, 29, 29),
    )
    yield panel(_frame, 1164, 1470, 20, 0, 0, 10, 8)
    for j, strip in enumerate(heights):
        for i, h in enumerate(strip):
            x, y = 180 * (i - 2.5), 180 * (j - 3.5)
            yield panel(_endgrain, 174, 174, h - 14, x, y, 13 + h / 2, 5)
            yield panel(_birch if h < 100 else amber, 176, 176, 14, x, y, 13 + h, 4)
    for x in (-557, 557):
        yield B(_frame, 34, 1440, 60, x, 0, 20)
        yield from row(4, 370, B(coral, 36, 158, 6, x, 0, 80), "y")


def _gate():
    for x in (-664, 664):
        yield panel(_frame, 127, 386, 42, x, 0, 21, 12)
        yield B(_frame, 86, 93, 1198, x, 0, 42)
        yield B(coral, 92, 95, 95, x, 0, 66)
        # Major ticks every 200 mm, minor ticks every 50 mm.
        for i in range(4, 23):
            width = 66 if i % 4 == 0 else 27
            yield B(shell, width, 6, 8, x - 33 + width / 2, -49.5, i * 50 - 4)
        yield B(visor, 94, 99, 57, x, 0, 593)
        yield rod(c.glass, "x", 16, 34, (609 if x > 0 else -609), 0, 604.5)
    yield panel(_frame, 1432, 103, 115, 0, 0, 1297.5, 18)
    for i in range(17):
        for j in range(2):
            yield B(shell if (i + j) % 2 else visor, 44, 8, 44, (i - 8) * 44, -55.5, 1253 + j * 44)
    yield from row(2, 1080, B(cyan, 148, 8, 22, y=-55.5, z=1286))


def _camera():
    # Fixed 36° downward pitch, with an optical axis 1515 mm above the mount origin.
    tilt = radians(36)

    def at(x, y, z):
        return x, y * cos(tilt) - z * sin(tilt), 1515 + y * sin(tilt) + z * cos(tilt)

    yield panel(_frame, 203, 165, 128, *at(0, 0, 0), 19, roll=36)
    yield rod(visor, "z", 22, 34, y=20, z=1596)
    yield rod(cyan, "z", 14, 28, y=20, z=1618)
    for stock, length, d, xyz in (
        (c.steel, 42, 102, (0, -99, 0)),
        (visor, 69, 113, (0, -154.5, 0)),
        (c.glass, 8, 79, (0, -193, 0)),
        (coral, 12, 25, (76, -87, 31)),
    ):
        yield casing(stock, "cylinder", (d, d, length), at(*xyz), (pi / 2 + tilt, 0, 0), 3, "")
    yield panel(visor, 135, 9, 74, *at(0, 87, 4), 4, roll=36)
    yield panel(cyan, 22, 6, 6, *at(34, 94.5, -17), 2, roll=36)


def _stand():
    # The center column and lateral legs sit behind the rotating camera.
    for sign in (-1, 1):
        x = 277 * sign
        yield rod(c.rubber, "z", 27, 84, x, -157)
        yield panel(
            _frame,
            35,
            35,
            hypot(277, 157, 626),
            x / 2,
            -78.5,
            340,
            14,
            pitch=-degrees(atan2(hypot(277, 157), 626)),
            yaw=degrees(atan2(-157, x)),
        )
    yield rod(c.rubber, "z", 27, 84, 0, 317)
    yield panel(_frame, 35, 35, hypot(317, 626), 0, 158.5, 340, 14, roll=degrees(atan2(317, 626)))
    yield rod(slate, "z", 121, 116, z=588)
    yield rod(coral, "z", 27, 119, z=674)
    yield rod(c.steel, "z", 592, 55, z=709)
    yield rod(slate, "z", 56, 125, z=1301)
    yield Motion(
        "pan",
        (0, 0, 1),
        radians(130),
        1680,
        (
            panel(visor, 25, 168, 27, 0, 117, 1398, 11, "pan_handle"),
            rod(slate, "z", 58, 106, z=1357),
            B(slate, 155, 104, 46, 0, 0, 1415),
            *_camera(),
        ),
        0.14,
        (0, 0, 1357),
    )


def _terrain():
    index = {}
    add = c.register(index, "inspection", "terrain_equipment")
    add("foothold_step", 0, "step balance", *_step())
    add("slatted_crossing", 0, "cross balance", *_bridge())
    add("uneven_block_course", 0, "climb traverse", *_blocks())
    add("gait_timing_gate", 0, "measure pass", *_gate())
    add("motion_capture_tripod", 0, "pan track", *_stand())
    return index


TERRAIN = _terrain()
