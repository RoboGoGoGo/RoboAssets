"""Common robot hardware. Dimensions and bottom elevations are in millimetres."""

from dataclasses import replace

from .. import construction as c
from ..construction import Block as B
from ..construction import rod, row
from ..model import Finish, Site

shell = c.Stock("polymer", Finish((230, 237, 237), 0.33), 0.48)
slate = c.Stock("polymer", Finish((53, 70, 85), 0.47), 0.5)
visor = c.Stock("glass", Finish((13, 29, 42), 0.14, 0.24), 0.32)
cyan = c.Stock("polymer", Finish((66, 229, 217), 0.21), 0.43)
indigo = c.Stock("polymer", Finish((45, 80, 176), 0.37), 0.5)
turquoise = c.Stock("polymer", Finish((17, 154, 158), 0.34), 0.5)
amber = c.Stock("polymer", Finish((255, 182, 40), 0.28), 0.4)
coral = c.Stock("polymer", Finish((238, 84, 54), 0.37), 0.49)


def pin(name, part, actions, face=(0, 0, 1)):
    return Site(name, part, tuple(actions.split()), face)


def cylinder(name, stock, axis, length, diameter, x=0, y=0, z=0):
    return replace(rod(stock, axis, length, diameter, x, y, z), name=name)


def stereo(name, x, y, z, pitch):
    """Two forward-facing apertures on a common dark optical bar."""
    return (
        B(visor, pitch + 58, 14, 44, x, y - 7, z - 22, name),
        *row(2, pitch, rod(c.steel, "y", 4, 26, x, y - 16, z - 13)),
        *row(2, pitch, rod(visor, "y", 3, 20, x, y - 19.5, z - 10)),
        *row(2, pitch, rod(c.glass, "y", 2, 11, x, y - 22, z - 5.5)),
        B(cyan, 20, 2, 5, x, y - 15, z - 2.5),
    )


def lidar(x, y, z, diameter=92):
    return (
        rod(slate, "z", 10, diameter + 10, x, y, z),
        cylinder("scanner", visor, "z", 24, diameter, x, y, z + 10),
        rod(cyan, "z", 4, diameter, x, y, z + 34),
        rod(shell, "z", 10, diameter + 2, x, y, z + 38),
    )


def stop(x, y, z):
    return (
        rod(amber, "z", 8, 49, x, y, z),
        rod(c.iron, "z", 11, 26, x, y, z + 8),
        cylinder("mushroom", c.red, "z", 15, 40, x, y, z + 19),
    )


def drive_wheel(hand, sign, track, diameter, tire, y=0):
    x = sign * track / 2
    side = x + sign * tire / 2
    return (
        cylinder(hand + "_tire", c.rubber, "x", tire, diameter, x, y),
        rod(slate, "x", 5, diameter * 0.74, side + sign * 2.5, y, diameter * 0.13),
        rod(c.steel, "x", 4, diameter * 0.55, side + sign * 7, y, diameter * 0.225),
        rod(c.iron, "x", 6, diameter * 0.27, side + sign * 12, y, diameter * 0.365),
    )


def drive_wheels(track, diameter, tire, y=0):
    return (
        *drive_wheel("left", 1, track, diameter, tire, y),
        *drive_wheel("right", -1, track, diameter, tire, y),
    )


def pads(y, height, w=32, h=22):
    return (
        B(c.brass, w, 2, h, sign * 50, y - 1, height - h / 2, name + "_pad")
        for sign, name in ((1, "positive"), (-1, "negative"))
    )


def chassis(stock, w, d, wheel=144, *, include_drive=True):
    """Twin drive wheels, front and rear idlers, recessed optics and charging pads.

    The deck ends at wheel + 72. The two power pads share one 100 mm pitch.
    """
    skirt = (d - wheel - 90) / 2
    return (
        B(stock, w - 20, d - 20, 50, z=wheel + 22, name="deck"),
        *(
            B(stock, 51, skirt, wheel - 61, i * (w - 93) / 2, j * (wheel + 20 + skirt) / 2, 61)
            for i in (-1, 1)
            for j in (-1, 1)
        ),
        B(slate, w - 144, d - 110, wheel - 56, z=56, name="battery"),
        *(drive_wheels(w - 104, wheel, 40) if include_drive else ()),
        *row(2, d - 156, rod(c.rubber, "x", 38, 56), "y"),
        B(c.rubber, w, d, 22, z=wheel, name="bumper"),
        B(visor, w - 58, 6, 36, y=-d / 2 + 7, z=wheel + 27, name="rangefinder"),
        *row(2, w - 132, B(cyan, 45, 4, 8, y=-d / 2 + 2, z=wheel + 41)),
        *row(2, 92, rod(c.glass, "y", 4, 20, y=-d / 2 + 2, z=wheel + 35)),
        B(c.iron, 180, 8, 32, y=d / 2 - 6, z=wheel + 30, name="socket"),
        *pads(d / 2, wheel + 46),
    )


def mobile(family, room, kg, parts, *sites, markings=()):
    """Retain authored pickup and sensor locations through the normal Design path."""
    points = (
        pin("left_axle", "left_tire", "drive", (0, 0, 0)),
        pin("right_axle", "right_tire", "drive", (0, 0, 0)),
        *sites,
    )
    actions = tuple(dict.fromkeys(a for site in points for a in site.actions))
    return c.Design(family, room, actions, kg * 1000, tuple(parts), (), None, points, markings)


def service(room, kg, parts, *sites, markings=(), family="service_robots"):
    return mobile(
        family,
        room,
        kg,
        parts,
        pin("charge", "socket", "dock charge", (0, 1, 0)),
        pin("obstacle_sensor", "rangefinder", "sense", (0, -1, 0)),
        pin("stop", "mushroom", "press stop"),
        *sites,
        markings=markings,
    )
