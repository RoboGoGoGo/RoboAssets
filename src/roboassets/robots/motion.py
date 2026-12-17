"""Planar, no-slip differential drive in the local robot frame.

Positive travel points out of the front (-Y). Looking forward, the left wheel
is at +X. Positive yaw is a left turn around +Z. Wheel angles are signed
forward rotations, independent of the direction a wheel mesh faces.
"""

from dataclasses import replace
from math import cos, isclose, isfinite, sin

import numpy as np


def _axle(asset):
    wheels = {p.name: p for p in asset.parts if p.name in ("left_tire", "right_tire")}
    if not asset.movable or len(wheels) != 2:
        raise ValueError("Expected a mobile robot with left and right drive tires")
    left, right = wheels["left_tire"], wheels["right_tire"]
    track = left.center[0] - right.center[0]
    radius = left.size[-1] / 2
    if (
        left.round_axis != "x"
        or right.round_axis != "x"
        or left.size != right.size
        or track <= left.size[0]
        or left.center[1:] != right.center[1:]
        or not isclose(left.center[2], radius, abs_tol=1e-9)
    ):
        raise ValueError("Expected coaxial, grounded tires of the same size")
    return radius, track, (np.array(left.center) + right.center)[:2] / 2


def wheel_angles(asset, distance, yaw=0.0):
    """Wheel radians for a signed axle-midpoint arc (metres) and yaw (radians).

    Pass zero distance to turn in place. Radius and track follow the geometry
    even when the asset is a scaled variant or loaded from an inline GGG file.
    """
    if not isfinite(distance) or not isfinite(yaw):
        raise ValueError("Expected finite distance and yaw")
    radius, track, _ = _axle(asset)
    delta = yaw * track / 2
    return (distance - delta) / radius, (distance + delta) / radius


def drive(place, left, right):
    """Return a new placement after one constant-curvature wheel increment.

    Both inputs are in radians. This is a kinematic pose calculation. It never
    mutates a running world, tests obstacles or carries independent payloads.
    """
    if not isfinite(left) or not isfinite(right):
        raise ValueError("Expected finite wheel angles")
    radius, track, offset = _axle(place.asset)
    distance = radius * (right + left) / 2
    change = radius * (right - left) / track
    half = change / 2
    chord = distance * sin(half) / half if half else distance
    mid = place.yaw + half
    # Rotate about the drive axle, even on asymmetric chassis with an overhang.
    c, s = cos(change), sin(change)
    local = offset - np.array([[c, -s], [s, c]]) @ offset
    delta = place.root[:2, :2] @ local + chord * np.array([sin(mid), -cos(mid)])
    center = (*np.add(place.center[:2], delta), place.center[2])
    return replace(place, center=center, yaw=place.yaw + change)
