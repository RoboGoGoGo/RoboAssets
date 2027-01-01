"""Periodic, physical-size details for produce surface maps."""

import numpy as np


def pigment(tint):
    """Blend a continuous field into the current base color in place."""

    def mix(weight, rgb):
        tint[:] += np.clip(weight, 0, 1)[..., None] * (np.asarray(rgb) - tint)

    return mix


def spots(spec, rho, count, radius):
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
    i, j = np.mgrid[-5:6, -5:6].reshape(2, -1)
    col, row = x.astype(int) + i, y.astype(int) + j
    dx = (col + 0.5 - x) * (np.pi * spec.diameter_mm / w) * r
    dy = (row + 0.5 - y) * (np.pi * (spec.diameter_mm + spec.body_mm) / (4 * h))
    squared = (dx**2 + dy**2) / spread**2
    strength = 0.38 + 0.62 * tone[use, None]
    dot, halo = np.zeros_like(rho), np.zeros_like(rho)
    indices = np.clip(row, 0, h - 1), col % w
    np.maximum.at(dot, indices, np.exp(-squared) * strength)
    np.maximum.at(halo, indices, np.exp(-0.31 * squared) * strength)
    return dot, halo
