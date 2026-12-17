"""Floor robots with accessible dust, pad and squeegee interfaces."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from .hardware import (
    amber,
    chassis,
    coral,
    cyan,
    cylinder,
    drive_wheels,
    indigo,
    lidar,
    mobile,
    pin,
    service,
    shell,
    slate,
    stereo,
    stop,
    visor,
)


def _vacuum():
    parts = (
        cylinder("lid", shell, "z", 17, 338, z=84),
        rod(c.rubber, "z", 19, 346, z=44),
        cylinder("ring", visor, "z", 21, 346, z=63),
        rod(slate, "z", 16, 324, z=28),
        *drive_wheels(217, 66, 32),
        *row(2, 264, rod(c.rubber, "x", 25, 28), "y"),
        B(slate, 174, 57, 19, y=-65, z=9),
        cylinder("roller", coral, "x", 156, 20, y=-65, z=3),
        cylinder("brush", c.rubber, "z", 8, 78, x=105, y=-119, z=4),
        rod(coral, "z", 16, 34, 105, -119, 12),
        *row(3, 18, rod(slate, "y", 7, 10, y=-172.5, z=68)),
        B(visor, 126, 18, 23, y=167, z=36, name="socket"),
        *row(2, 100, B(c.brass, 20, 2, 14, y=175, z=40.5)),
        rod(slate, "z", 6, 89, y=63, z=101),
        cylinder("scanner", visor, "z", 16, 86, y=63, z=107),
        rod(coral, "z", 4, 88, y=63, z=123),
        rod(shell, "z", 8, 90, y=63, z=127),
        cylinder("button", slate, "z", 3, 28, y=-84, z=101),
        rod(cyan, "z", 1, 15, y=-84, z=104),
        *row(5, 9, B(slate, 4, 27, 1, x=-94, y=-18, z=101)),
        B(c.steel, 58, 6, 2, y=132, z=101),
    )
    return mobile(
        "cleaning_robots",
        "home",
        4.3,
        parts,
        pin("charge", "socket", "dock charge", (0, 1, 0)),
        pin("range_scan", "scanner", "scan"),
        pin("start", "button", "press"),
        pin("inlet", "roller", "vacuum", (0, 0, -1)),
        pin("edge", "brush", "sweep", (0, 0, -1)),
        pin("bin", "lid", "empty", (0, 0.72, 1)),
    )


def _scrubber():
    # Opposed scrub pads at the leading edge, trailing rubber recovery blade.
    parts = [
        *chassis(indigo, 550, 660, 170),
        B(shell, 470, 568, 208, z=242, name="clean_tank"),
        B(slate, 476, 574, 24, z=450),
        B(indigo, 452, 528, 240, y=13, z=474, name="recovery"),
        B(slate, 456, 532, 42, y=13, z=714),
        B(shell, 274, 242, 104, y=-44, z=756),
        *stereo("camera", 0, -165, 807, 148),
        *lidar(0, -44, 860, 128),
        *stop(139, 193, 756),
        cylinder("cap", cyan, "z", 27, 98, x=-122, y=184, z=756),
        *row(4, 26, B(slate, 214, 8, 11, y=-255, z=571), "z"),
        *row(2, 456, B(visor, 4, 107, 44, y=130, z=600)),
        *row(2, 464, B(cyan, 4, 81, 7, y=130, z=618)),
        B(slate, 277, 148, 60, y=-350, z=110),
        B(slate, 278, 122, 60, y=336, z=90),
        B(c.steel, 566, 46, 31, y=412, z=57),
        B(c.rubber, 550, 24, 53, y=412, z=4, name="blade"),
        *row(2, 236, B(slate, 25, 77, 53, y=380, z=73)),
    ]
    for sign, side in ((1, "left"), (-1, "right")):
        x = sign * 134
        parts.extend(
            (
                rod(indigo, "z", 38, 264, x, -390, 29),
                rod(slate, "z", 44, 113, x, -390, 67),
                cylinder(side + "_pad", c.rubber, "z", 26, 251, x, -390, 3),
            )
        )
    return service(
        "cleaning",
        172,
        parts,
        pin("range_scan", "scanner", "scan"),
        pin("refill", "cap", "fill"),
        pin("squeegee", "blade", "wipe", (0, 0, -1)),
        pin("left_disc", "left_pad", "scrub", (0, 0, -1)),
        pin("right_disc", "right_pad", "scrub", (0, 0, -1)),
        family="cleaning_robots",
    )


def _sweeper():
    parts = [
        *chassis(amber, 690, 840, 204),
        B(slate, 602, 755, 55, z=276),
        B(amber, 566, 490, 334, y=116, z=331, name="hopper"),
        B(slate, 588, 502, 45, y=116, z=665),
        B(shell, 331, 215, 85, y=22, z=710),
        *lidar(0, 22, 795, 132),
        *stop(197, 268, 710),
        B(slate, 526, 199, 184, y=-255, z=331),
        *stereo("camera", 0, -354.5, 459, 256),
        *row(5, 26, B(visor, 311, 6, 10, y=-132, z=581), "z"),
        *row(2, 571, B(slate, 5, 245, 13, y=112, z=456)),
        *row(2, 571, B(slate, 5, 245, 13, y=112, z=492)),
        *row(2, 341, B(c.steel, 32, 34, 88, y=227, z=710)),
        B(c.rubber, 373, 34, 27, y=227, z=798, name="grip"),
        B(slate, 522, 153, 89, y=-403, z=115),
        cylinder("pickup", c.rubber, "x", 477, 112, y=-435, z=3),
    ]
    for sign, side in ((1, "left"), (-1, "right")):
        x = sign * 341
        parts.extend(
            (
                B(slate, 195, 116, 28, sign * 295, -421, 167),
                rod(c.iron, "z", 96, 54, x, -448, 71),
                rod(amber, "z", 22, 177, x, -448, 49),
                cylinder(side + "_bristles", c.rubber, "z", 46, 211, x, -448, 3),
            )
        )
    return service(
        "grounds",
        239,
        parts,
        pin("range_scan", "scanner", "scan"),
        pin("collection", "pickup", "collect", (0, 0, -1)),
        pin("release", "grip", "grasp empty"),
        pin("left_brush", "left_bristles", "sweep", (0, 0, -1)),
        pin("right_brush", "right_bristles", "sweep", (0, 0, -1)),
        family="cleaning_robots",
    )


CLEANING = {
    "vacuum_robot": _vacuum(),
    "floor_scrubber_robot": _scrubber(),
    "street_sweeper_robot": _sweeper(),
}
