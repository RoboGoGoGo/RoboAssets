"""Interchangeable stock for the picking and gauging workstations, in mm."""

from . import construction as c
from .construction import Block as B
from .construction import rod, row
from .robots.hardware import amber, cyan, slate, turquoise, visor


def _stock():
    parts = {}
    add = c.register(parts, "assembly", "automation_parts")

    # Parallel jaws close on the straight flanks. The terminals, rocker and
    # clamping screws are inside the silhouette in the direction of travel.
    add(
        "limit_switch_module",
        158,
        "grasp wire inspect",
        B(c.iron, 50, 62, 50, name="grip"),
        B(turquoise, 48, 59, 6, z=50),
        B(slate, 22, 37, 3, y=6, z=56),
        B(amber, 14, 23, 5, y=9, z=59),
        *row(2, 34, rod(c.steel, "z", 3, 7, y=19, z=56)),
        *row(3, 15, rod(c.brass, "z", 4, 9, y=-21, z=56)),
        B(c.white, 29, 2, 22, y=-31, z=17),
        *row(4, 5, B(visor, 3, 1, 14, y=-32.5, z=21)),
        B(cyan, 19, 2, 4, y=-31, z=10),
    )

    # Ground OD above the thrust flange. Neither relief groove crosses the
    # contact band at z=71.69, even with the wrist yawed during pickup.
    add(
        "flanged_drive_spindle",
        644,
        "grasp turn gauge",
        rod(c.iron, "z", 7, 56),
        rod(c.steel, "z", 12, 69, z=7),
        *(rod(c.brass, "z", 3, 6, x, y, 19) for x in (-20, 20) for y in (-20, 20)),
        rod(c.steel, "z", 17, 48, z=19),
        rod(c.iron, "z", 4, 36, z=36),
        B(c.steel, 40, 40, 54, z=40, name="grip", round_axis="z"),
        rod(c.iron, "z", 3, 34, z=94),
        rod(c.steel, "z", 7, 32, z=97),
        rod(c.iron, "z", 1, 12, z=104),
    )

    add(
        "brass_valve_insert",
        274,
        "grasp seat inspect",
        rod(c.steel, "z", 5, 35),
        rod(c.brass, "z", 10, 42, z=5),
        rod(c.rubber, "z", 4, 36, z=15),
        B(c.brass, 32, 32, 50, z=19, name="grip", round_axis="z"),
        rod(c.rubber, "z", 3, 30, z=69),
        rod(c.brass, "z", 6, 32, z=72),
        rod(c.iron, "z", 2, 21, z=78),
        rod(c.steel, "z", 5, 11, z=80),
        B(c.brass, 8, 3, 1, z=85),
    )

    # A flat, uninterrupted 125 mm lid leaves room for the 79 mm vacuum cup.
    add(
        "sealed_drive_case",
        862,
        "lift transfer inspect",
        B(slate, 180, 128, 10),
        B(turquoise, 186, 133, 34, z=10),
        B(c.iron, 191, 139, 4, z=44),
        B(c.steel, 191, 139, 6, z=48),
        B(c.white, 144, 125, 4, z=54, name="grip"),
        *(rod(c.iron, "z", 3, 10, x, y, 54) for x in (-84, 84) for y in (-55, 55)),
        *row(2, 58, rod(slate, "y", 11, 24, y=-70, z=15)),
        *row(2, 58, rod(c.brass, "y", 5, 17, y=-78, z=18.5)),
        *row(2, 58, rod(visor, "y", 2, 12, y=-81, z=21)),
        *row(7, 15, B(c.steel, 7, 6, 24, y=67, z=14)),
    )
    return parts


AUTOMATION_PARTS = _stock()
