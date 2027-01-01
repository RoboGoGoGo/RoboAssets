"""Periodic, physical-size details for produce surface maps."""

from itertools import product
from math import tau

import numpy as np

from .surface_maps import deform, unwrap


def pigment(tint):
    """Blend a continuous field into the current base color in place."""

    def mix(weight, rgb):
        tint[:] += np.clip(weight, 0, 1)[..., None] * (np.asarray(rgb) - tint)

    return mix


def spots(spec, rho, count, radius, *, margin=5):
    """Scatter pores by surface area with sizes in mm. Wrap across the UV cut."""
    h, w = rho.shape
    rng = np.random.default_rng(131 * spec.mass_g + ord(spec.key[0]))
    x, y, size, tone, keep = rng.random((5, count))
    x, y = x * w, y * h
    r = rho[y.astype(int), 0]
    # Meridians converge at both ends. Reduce the number of spots there.
    use = keep < r
    x, y, r = x[use, None], y[use, None], np.maximum(r[use, None], 0.42)
    spread = radius * (0.62 + 0.72 * size[use, None])
    idx = slice(-margin, margin + 1)
    i, j = np.mgrid[idx, idx].reshape(2, -1)
    col, row = x.astype(int) + i, y.astype(int) + j
    dx = (col + 0.5 - x) * (np.pi * spec.diameter_mm / w) * r
    length = spec.loft.axes(spec)[0] if spec.loft else spec.body_mm
    dy = (row + 0.5 - y) * (np.pi * (spec.diameter_mm + length) / (4 * h))
    squared = (dx**2 + dy**2) / spread**2
    strength = 0.38 + 0.62 * tone[use, None]
    dot, halo = np.zeros_like(rho), np.zeros_like(rho)
    indices = np.clip(row, 0, h - 1), col % w
    np.maximum.at(dot, indices, np.exp(-squared) * strength)
    np.maximum.at(halo, indices, np.exp(-0.31 * squared) * strength)
    return dot, halo


def stalk(spec, part, phase):
    """Short woody stalk with an irregular cut tip and a slight bend."""
    radius, length = part.size
    r = min(radius * 0.265, 0.00163)
    if spec.food == "pear":
        r *= 1.11 if spec.key == "long_pear" else 1.34
    profile = (
        (0, 0),
        (1.15, 0),
        (1.32, 0.035),
        (1.11, 0.13),
        (0.90, 0.27),
        (0.79, 0.43),
        (0.76, 0.58),
        (0.79, 0.72),
        (0.87, 0.84),
        (1.10, 0.93),
        (1.03, 0.98),
        (0.88, 1),
        (0, 1),
    )
    path = tuple((x * r, (t - 0.5) * length) for x, t in profile)
    xyz, faces, normals, uv, *_ = unwrap(path, 24)

    def bend(p):
        x, y, z = p.T
        t = z / length + 0.5
        a = np.arctan2(y, x)
        amount = (0.55 + 0.10 * np.sin(phase)) * np.maximum(0, t) ** 1.4
        lean = radius * (amount + 0.23 * np.sin(1.7 * np.pi * t))
        angle = phase + 0.79 * t + 0.23 * np.sin(np.pi * t)
        if spec.food == "pear":
            # Root on the shifted socket. Continue the neck's return curve.
            angle = {"red_pear": 0.52, "bartlett": 3.5, "long_pear": 0.32}[spec.key] + 0.22 * t
            lean = radius * (0.21 - 0.80 * t - 0.087 * np.sin(t * tau))
        uneven = 1 + 0.092 * np.cos(3 * a + 3 * t) + 0.050 * np.sin(7 * a + 4 * t)
        z = z - length * t**11 * 0.026 * (1 + np.cos(a + phase)) * np.hypot(x, y) / r
        return np.column_stack(
            (x * uneven + lean * np.cos(angle), y * uneven + lean * np.sin(angle), z)
        )

    deform(xyz, normals, bend, radius)
    v, u = np.mgrid[0:96, 0:64]
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.normal(size=u.shape)
    ridge = 0.14 * np.sin(17 * u * tau / 64 + v * 0.022) + 0.07 * grain
    color = (143, 110, 33) if spec.key == "gala" else (98, 66, 33)
    if spec.food == "pear":
        color = (136, 86, 43)
    rgb = (1 + ridge - v * 0.002)[..., None] * color
    rgb[:6] = (0.94 + 0.14 * grain[:6])[..., None] * [154, 116, 72]
    return xyz, faces, normals, uv, (np.uint8(np.clip(rgb, 0, 255)), None, None)


def smooth(profile):
    """Shape-preserving cubic segments. Keep every extremum, including the grasp ring."""
    p = np.asarray(profile, dtype=float)
    d = np.diff(p, axis=0)
    a, b = d[:-1], d[1:]
    tangent = np.zeros_like(a)
    np.divide(2 * a * b, a + b, where=a * b > 0, out=tangent)
    slopes = np.vstack((d[0], tangent, d[-1]))
    t = np.arange(3)[None, :, None] / 3
    w = t**2 * (3 - 2 * t)
    q = (
        p[:-1, None]
        + w * d[:, None]
        + t * (1 - t) ** 2 * slopes[:-1, None]
        - (1 - t) * t**2 * slopes[1:, None]
    )
    return tuple(map(tuple, np.vstack((q.reshape(-1, p.shape[1]), p[-1]))))


def cell_gap(spec, x, y, height):
    """Difference between distances to the nearest two 3D cell centres."""
    rng = np.random.default_rng(spec.mass_g)
    space = rng.uniform(0.05, 0.95, size=(32, 32, 32, 3))
    i, j, k = (np.floor(v).astype(np.int32) for v in (x, y, height))
    fx, fy, fz = x - i, y - j, height - k
    first = second = np.full_like(x, np.inf)
    for u, v, w in product((-1, 0, 1), repeat=3):
        px, py, pz = np.moveaxis(space[(i + u) % 32, (j + v) % 32, (k + w) % 32], -1, 0)
        sq = (fx - u - px) ** 2 + (fy - v - py) ** 2 + (fz - w - pz) ** 2
        second = np.minimum(second, np.maximum(sq, first))
        first = np.minimum(first, sq)
    return np.sqrt(second) - np.sqrt(first)
