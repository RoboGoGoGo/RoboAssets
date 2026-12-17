"""Floor charging fixtures and exact contact alignment. No electrical simulation."""

from dataclasses import replace
from math import isfinite

import numpy as np

from .. import construction as c
from ..construction import Block as B
from ..construction import row
from ..model import Marking
from .hardware import amber, cyan, pin, shell, slate, visor


def _contacts(y, z, w, h):
    return (
        B(c.brass, w, 10, h, sign * 50, y + 5, z - h / 2, name + "_contact")
        for sign, name in ((1, "positive"), (-1, "negative"))
    )


def _dock(environment, *parts, markings=()):
    sites = (
        pin("positive", "positive_contact", "dock charge", (0, -1, 0)),
        pin("negative", "negative_contact", "dock charge", (0, -1, 0)),
        pin("indicator", "status", "read", (0, -1, 0)),
    )
    return c.Design(
        "robot_docks", environment, ("dock", "charge", "read"), 0, parts, (), None, sites, markings
    )


DOCKS = {
    "vacuum_dock": _dock(
        "home",
        B(slate, 252, 123, 16, y=-12, z=0),
        B(shell, 217, 103, 112, z=16),
        B(visor, 204, 26, 49, y=-64.5, z=23),
        *_contacts(-87.5, 47.5, 26, 22),
        B(visor, 139, 9, 20, y=-56, z=88),
        B(cyan, 56, 2, 4, y=-61.5, z=96, name="status"),
        B(shell, 221, 109, 16, z=128, name="top"),
    ),
    "service_robot_dock": _dock(
        "workplace",
        B(slate, 480, 250, 38),
        B(shell, 368, 208, 539, z=38),
        B(slate, 304, 171, 124, y=-189.5, z=151),
        B(visor, 206, 19, 119, y=-284.5, z=153),
        *_contacts(-304, 209, 38, 112),
        *row(2, 258, B(c.rubber, 30, 29, 97, y=-289.5, z=164)),
        B(visor, 256, 12, 99, y=-110, z=418, name="status"),
        *row(4, 31, B(slate, 182, 8, 9, y=108, z=399), "z"),
        *row(2, 374, B(amber, 6, 165, 26, z=492)),
        B(slate, 386, 228, 36, z=577, name="top"),
        markings=(Marking("power", "status", "CHARGE", style="display"),),
    ),
}


def dock_robot(robot, station, *, gap=0.0):
    """Align a mobile robot with a fixed charger in the station's frame.

    Return a new Place, preserving the robot's name and model. Gap is the
    horizontal approach clearance in metres. Both electrodes must fit in X and
    Z. Test body clearances at contact, including any rear overhangs. This does
    not plan a path past other objects or constrain the body in a simulation.
    """
    if not isfinite(gap) or gap < 0:
        raise ValueError("Expected a finite non-negative docking gap")
    if not robot.asset.movable or station.asset.movable or station.asset.joints:
        raise ValueError("Expected a mobile robot and a fixed charging station")
    body = {p.name: p for p in robot.asset.parts if p.visible}
    base = {p.name: p for p in station.asset.parts if p.visible}
    offset = None
    for pole in ("positive", "negative"):
        pad = body.get(pole + "_pad")
        face = base.get(pole + "_contact")
        if pad is None or face is None:
            raise ValueError("Missing charging terminals")
        if offset is None:
            offset = np.subtract(face.center, pad.center)
            offset[1] -= face.half[1] + pad.half[1]
            offset[2] = 0
        delta = abs(pad.center + offset - face.center)
        if (
            delta[0] + pad.half[0] > face.half[0] + 1e-9
            or delta[2] + pad.half[2] > face.half[2] + 1e-9
            or abs(delta[1] - face.half[1] - pad.half[1]) > 1e-9
        ):
            raise ValueError("Incompatible charging contacts")
    for a in body.values():
        center = a.center + offset
        for b in base.values():
            if np.all(abs(center - b.center) < a.half + b.half - 1e-9):
                raise ValueError(f"Docking collision between {a.name} and {b.name}")
    offset[1] -= gap
    return replace(robot, center=(station.root @ np.r_[offset, 1])[:3], yaw=station.yaw)
