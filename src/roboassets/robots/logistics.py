"""Warehouse vehicles. Dimensions match the pallet openings and conveyor line."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Marking
from .hardware import (
    amber,
    chassis,
    coral,
    cyan,
    cylinder,
    lidar,
    pin,
    service,
    shell,
    slate,
    stereo,
    stop,
    visor,
)


def _beacon(x, y, z):
    return (
        rod(slate, "z", 19, 64, x, y, z),
        rod(c.steel, "z", 155, 20, x, y, z + 19),
        rod(slate, "z", 12, 57, x, y, z + 174),
        cylinder("lamp", amber, "z", 66, 54, x, y, z + 186),
        rod(slate, "z", 12, 57, x, y, z + 252),
    )


def _carrier():
    # Low-profile platform with three grip strips below the pallet's stringers.
    parts = [
        *chassis(coral, 1320, 1300, 190),
        B(slate, 1280, 1160, 45, z=262, name="lift_table"),
        *row(2, 1108, B(c.rubber, 122, 1030, 12, z=307)),
        B(c.rubber, 122, 1030, 12, z=307, name="mat"),
        *row(2, 1256, B(amber, 24, 1020, 42, z=307)),
        *row(2, 1090, B(amber, 1202, 23, 42, z=307), "y"),
        *row(2, 1160, rod(slate, "z", 42, 92, y=-616, z=262)),
        *row(2, 1160, rod(visor, "z", 18, 94, y=-616, z=304)),
        *row(2, 1160, rod(shell, "z", 10, 95, y=-616, z=322)),
        *stop(-479, 607, 262),
    ]
    for sign in (-1, 1):
        parts.extend(
            (
                *row(2, 902, rod(c.rubber, "x", 48, 94, x=sign * 438), "y"),
                B(c.iron, 7, 544, 37, x=sign * 653.5, z=218),
                *row(5, 86, B(amber, 4, 45, 28, x=sign * 659, z=222), "y"),
            )
        )
    return service(
        "warehouse",
        377,
        parts,
        pin("pallet", "mat", "load transport unload"),
        family="warehouse_robots",
    )


def _forklift():
    # Tines sit between the 22 mm lower deck and the 107 mm upper deck.
    # The carriage and forks are rigid in this transport pose.
    parts = (
        *chassis(amber, 878, 964, 198),
        B(slate, 786, 700, 100, y=74, z=270),
        B(amber, 742, 592, 396, y=117, z=370),
        B(slate, 768, 604, 38, y=117, z=766),
        *row(5, 31, B(visor, 364, 9, 14, y=-183.5, z=560), "z"),
        *row(2, 756, B(slate, 14, 285, 86, y=151, z=545)),
        *row(2, 772, B(amber, 4, 234, 14, y=151, z=581)),
        *stop(282, 214, 804),
        *_beacon(-284, 240, 804),
        *lidar(0, 46, 804, 124),
        *row(2, 624, B(slate, 72, 96, 1640, y=-378, z=270)),
        *row(2, 624, B(c.steel, 36, 25, 1530, y=-438.5, z=305)),
        B(slate, 696, 105, 86, y=-378, z=1910),
        *stereo("fork_camera", 0, -430.5, 1952, 218),
        *row(2, 241, rod(c.steel, "z", 1482, 38, y=-343, z=428)),
        B(c.iron, 668, 81, 72, y=-460, z=428),
        B(c.iron, 668, 81, 72, y=-460, z=658),
        *row(2, 560, B(slate, 50, 52, 416, y=-476, z=294)),
        *row(2, 468, B(slate, 105, 72, 681, y=-536.5, z=49)),
        B(c.steel, 104, 1090, 42, x=234, y=-1117.5, z=49, name="left_fork"),
        B(c.steel, 104, 1090, 42, x=-234, y=-1117.5, z=49, name="right_fork"),
        *row(2, 468, B(amber, 104, 38, 29, y=-1681.5, z=54)),
    )
    return service(
        "warehouse",
        733,
        parts,
        pin("left_tine", "left_fork", "insert support"),
        pin("right_tine", "right_fork", "insert support"),
        pin("forks", "fork_camera", "inspect", (0, -1, 0)),
        pin("range_scan", "scanner", "scan"),
        pin("beacon", "lamp", "signal"),
        family="warehouse_robots",
    )


def _roller_deck():
    # Rollers oriented along Y to transfer in X at the line's 800 mm datum.
    parts = (
        *chassis(c.teal, 810, 698, 172),
        *row(2, 576, B(slate, 80, 454, 396, z=244)),
        *row(2, 663, B(c.steel, 7, 58, 338, z=274)),
        B(shell, 496, 362, 284, z=300),
        B(visor, 233, 21, 86, y=-191.5, z=422, name="display"),
        B(slate, 802, 638, 110, z=640),
        *row(2, 602, B(c.teal, 802, 22, 83, z=750), "y"),
        *row(2, 602, B(amber, 802, 22, 20, z=833), "y"),
        *row(5, 74, rod(c.steel, "y", 580, 50, x=-222, z=750)),
        cylinder("center_roller", c.steel, "y", 580, 50, z=750),
        *row(5, 74, rod(c.steel, "y", 580, 50, x=222, z=750)),
        *stop(0, -269, 244),
        *row(2, 644, B(cyan, 119, 6, 14, z=692), "y"),
    )
    return service(
        "production",
        124,
        parts,
        pin("handoff", "center_roller", "load transfer unload"),
        pin("station", "display", "read", (0, -1, 0)),
        family="warehouse_robots",
        markings=(Marking("direction", "display", "TRANSFER  >", style="display"),),
    )


def _tug():
    return service(
        "warehouse",
        206,
        (
            *chassis(coral, 612, 781, 188),
            B(slate, 524, 668, 72, z=260),
            B(coral, 501, 452, 242, y=-83, z=332),
            *row(3, 22, B(slate, 224, 10, 8, y=-314, z=465), "z"),
            *row(2, 509, B(slate, 8, 245, 102, y=-50, z=403)),
            *row(2, 521, B(amber, 4, 208, 14, y=-50, z=447)),
            B(slate, 504, 458, 26, y=-83, z=574),
            B(shell, 340, 310, 106, y=-84, z=600),
            *stereo("camera", 0, -239, 650, 172),
            *lidar(0, -76, 706, 132),
            *stop(-190, 91, 600),
            *_beacon(190, 91, 600),
            B(c.iron, 196, 106, 222, y=252, z=332),
            *row(2, 143, B(slate, 178, 206, 30, y=408, z=371), "z"),
            cylinder("tow_pin", c.steel, "z", 213, 34, y=443, z=334),
            rod(amber, "z", 18, 60, y=443, z=547),
        ),
        pin("hitch", "tow_pin", "tow couple", (0, 1, 0)),
        pin("range_scan", "scanner", "scan"),
        pin("beacon", "lamp", "signal"),
        family="warehouse_robots",
    )


WAREHOUSE = {
    "pallet_carrier_robot": _carrier(),
    "robot_forklift": _forklift(),
    "roller_transfer_robot": _roller_deck(),
    "tow_robot": _tug(),
}
