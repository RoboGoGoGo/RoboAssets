"""Optional material-point regularization for small, long-lived liquid scenes."""

import numpy as np


def separate(x, extent, d, amount):
    """Visit close pairs in adjacent cells and apply equal and opposite shifts.

    Work in the local water grid and leave the velocities and material
    volumes alone. Newly visited points always build the linked lists from
    their original positions. The one-cell halo includes the upper boundary.
    """
    nx, ny, nz = np.ceil(extent / d).astype(np.int64) + 3
    cells = np.full(nx * ny * nz, -1, dtype=np.int32)
    link = np.empty(len(x), dtype=np.int32)
    for i in range(len(x)):
        px, py, pz = x[i]
        index = int(px / d) + 1 + (int(py / d) + 1) * nx + (int(pz / d) + 1) * nx * ny
        for z in range(-1, 2):
            for y in range(-1, 2):
                start = index + nx * (y + ny * z)
                for h in range(start - 1, start + 2):
                    j = cells[h]
                    while j >= 0:
                        u = px - x[j, 0]
                        v = py - x[j, 1]
                        w = pz - x[j, 2]
                        r2 = u * u + v * v + w * w
                        if r2 < 1e-25:
                            # Exact coincidences have no normal. Split them on
                            # a deterministic axis before processing other pairs.
                            px += amount * 0.5 * d
                            x[j, 0] -= amount * 0.5 * d
                        elif r2 < d * d:
                            a = amount * 0.5 * (d / np.sqrt(r2) - 1)
                            px += u * a
                            py += v * a
                            pz += w * a
                            x[j, 0] -= u * a
                            x[j, 1] -= v * a
                            x[j, 2] -= w * a
                        j = link[j]
        x[i, 0] = px
        x[i, 1] = py
        x[i, 2] = pz
        link[i] = cells[index]
        cells[index] = i
    for i in range(len(x)):
        for k in range(3):
            x[i, k] = max(0.0, min(extent[k], x[i, k]))


try:
    from numba import njit
except ImportError:
    pass
else:
    separate = njit(cache=True)(separate)
