"""Profile and joinery tools for the Home 200 assemblies, in millimetres."""

from math import cos, pi, sin

import numpy as np

from .forms import _join, _strip
from .parts import orbit


def _shell(profile, position, flutes, relief, twist, aspect, power, axis, closed):
    # Each layer has the same vertex order, even when the flutes twist.
    n = max(72, flutes * 6)
    a = np.arange(n) * 2 * pi / n
    direction = np.asarray(axis, dtype=float)
    direction /= np.linalg.norm(direction)
    x = np.eye(3)[np.argmin(np.abs(direction))]
    x = x - direction * np.dot(direction, x)
    x /= np.linalg.norm(x)
    matrix = np.array([x, np.cross(direction, x), direction])
    rings = []
    for r, z in profile:
        radius = r * (1 + relief * np.cos(flutes * (a + twist * z)))

        def curved(t):
            return np.sign(t) * np.abs(t) ** power

        xy = np.c_[
            radius * curved(np.cos(a)), aspect * radius * curved(np.sin(a)), np.full_like(a, z)
        ]
        rings.append(xy @ matrix + position)
    if closed:
        return _join([_strip(rings + [rings[0]])])
    return _strip(rings, ends=True)


def shell(
    m,
    mat,
    profile,
    *,
    pos=(0, 0, 0),
    flutes=0,
    relief=0.0,
    twist=0,
    aspect=1,
    power=1,
    axis=(0, 0, 1),
    closed=False,
):
    """Sweep a radius/height profile about the local axis, optionally returning inside."""
    return m.sculpt(mat, _shell, profile, pos, flutes, relief, twist, aspect, power, axis, closed)


def vessel(m, mat, wall, *, gauge=3, base=6, **spec):
    """Trace the outer wall from the foot to the mouth and return inside the rim."""
    r, h = wall[-1]
    t = gauge
    inner = [(w - t, z) for w, z in reversed(wall[:-1]) if base + 1 < z < h - t]
    bottom = np.interp(base, [z for w, z in wall], [w for w, z in wall]) - t
    profile = [
        *wall[:-1],
        (r, h - 0.45 * t),
        (r - 0.22 * t, h - 0.08 * t),
        (r - 0.56 * t, h),
        (r - 0.93 * t, h - 0.16 * t),
        (r - t, h - 0.6 * t),
        *inner,
        (bottom, base + 0.7),
        (bottom - 1.2, base),
    ]
    return shell(m, mat, profile, **spec)


def rim(m, mat, z, r, t=2, x=0, y=0):
    m.loop(mat, x, y, z, 2 * r, 2 * r, t, n=72)


def rail(m, mat, r, *points):
    return m.hose(mat, r, *points, steps=0 if len(points) == 2 else 3, sides=16)


def board(m, mat, x, y, z, w, d, h, edge=2):
    return m.box(mat, x, y, z, w, d, h, edge)


def slab(m, mat, z, r, h, edge=2, x=0, y=0, aspect=1, power=1):
    b = min(edge, 0.45 * h, r * 0.25)
    return shell(
        m,
        mat,
        [
            (r - b, 0),
            (r - 0.25 * b, 0.25 * b),
            (r, b),
            (r, h - b),
            (r - 0.25 * b, h - 0.25 * b),
            (r - b, h),
        ],
        pos=(x, y, z - h / 2),
        aspect=aspect,
        power=power,
    )


def corners(w, d):
    for a in (-1, 1):
        for b in (-1, 1):
            yield a * w / 2, b * d / 2


def tub(m, mat, x, y, z, w, d, h, t, edge=4):
    """An open rectangular tray with full-depth side walls."""
    board(m, mat, x, y, z + t / 2, w, d, t, edge)
    for sign in (-1, 1):
        board(m, mat, x + sign * (w - t) / 2, y, z + (h + t) / 2, t, d, h - t, edge)
        board(m, mat, x, y + sign * (d - t) / 2, z + (h + t) / 2, w - 2 * t, t, h - t, edge)


def cane(m, mat, x, y, z, w, d, h, stride, rounded=False):
    # Weave the horizontal courses alternately inside and outside the stakes.
    r = stride * 0.22
    n = max(16, round(pi * (w + d) / 2 / stride / 2) * 2)

    def route(i, offset, height):
        a = 2 * pi * i / n if rounded else angles[i]

        def scale(v):
            return v if rounded else np.sign(v) * abs(v) ** 0.38

        return (
            x + (w / 2 + offset) * scale(cos(a)),
            y + (d / 2 + offset) * scale(sin(a)),
            z + height,
        )

    if not rounded:
        # Sample the outline by distance, so a straight side has no wide gaps.
        theta = np.linspace(0, 2 * pi, 1025)
        points = np.c_[np.cos(theta), np.sin(theta)]
        points = np.sign(points) * abs(points) ** 0.38 * [w / 2, d / 2]
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        samples = np.arange(n) * distance[-1] / n
        angles = np.interp(samples, distance, theta)
    for i in range(n):
        rail(m, mat, r, route(i, 0, 0), route(i, 0, h))
    for row in range(round(h / stride * 1.3) + 1):
        level = min(h, row * stride / 1.3)
        m.tube(
            mat,
            r * 1.6,
            *(route(i, r * 1.9 * (-1) ** (i + row), level) for i in range(n)),
            closed=True,
            sides=8,
        )
    slab(m, mat, z + 2, w / 2, 4, aspect=d / w, power=1 if rounded else 0.38)


def spokes(m, mat, num, r, z, z2, inner=0):
    for x, y in orbit(num, r):
        rail(m, mat, 2, (x * inner, y * inner, z), (x, y, z2))
