"""Closed robot casings and motor housings with smooth analytic edge normals."""

from functools import lru_cache

import numpy as np


@lru_cache(maxsize=256)
def _box(size, edge):
    # Six patches of a cube, each with a planar center and three intervals
    # across each half-fillet. Weld the boundaries before exporting normals.
    half = np.asarray(size) / 2
    core = half - edge
    sample = np.linspace(0, edge, 4)
    n = 2 * len(sample)
    coords = [np.r_[-v - sample[::-1], v + sample] for v in core]
    points, triangles = [], []
    grid = np.arange(n * n).reshape(n, n)
    a, b, c, d = grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]
    quads = np.stack([a, b, c, a, c, d], axis=-1).reshape(-1, 3)
    for axis in range(3):
        v, w = (axis + 1) % 3, (axis + 2) % 3
        for sign in (-1, 1):
            xyz = np.empty((n, n, 3))
            xyz[:, :, axis] = half[axis] * sign
            xyz[:, :, v] = coords[v][:, None]
            xyz[:, :, w] = coords[w][None, :]
            triangles.append((quads if sign > 0 else quads[:, ::-1]) + len(points) * n * n)
            points.append(xyz.reshape(-1, 3))
    vertices, indices = np.unique(np.round(np.vstack(points), 12), axis=0, return_inverse=True)
    foot = np.clip(vertices, -core, core)
    normals = vertices - foot
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return foot + edge * normals, indices.reshape(-1)[np.vstack(triangles)], normals


@lru_cache(maxsize=256)
def _barrel(size, axis, edge):
    radius, length = size
    n = 48
    angle = np.arange(n) * (2 * np.pi / n)
    radial = np.stack([np.cos(angle), np.sin(angle), np.zeros(n)], axis=1)
    k = np.array([0, 0, 1])
    points, normals, triangles = [], [], []
    ring = np.arange(n)
    for sign in (-1, 1):
        for t in np.linspace(-np.pi / 2, 0, 5) if sign < 0 else np.linspace(0, np.pi / 2, 5):
            normal = radial * np.cos(t) + k * np.sin(t)
            points.append((radius - edge) * radial + (length / 2 - edge) * sign * k + edge * normal)
            normals.append(normal)
    for i in range(len(points) - 1):
        a = ring + n * i
        b = np.roll(a, -1)
        triangles.extend((np.stack([a, b, b + n], axis=1), np.stack([a, b + n, a + n], axis=1)))
    last = ring + (len(points) - 1) * n
    caps = len(points) * n
    triangles.extend(
        (
            np.stack([np.full(n, caps), np.roll(ring, -1), ring], axis=1),
            np.stack([np.full(n, caps + 1), last, np.roll(last, -1)], axis=1),
        )
    )
    points.append(np.array([-k, k]) * length / 2)
    normals.append(np.array([-k, k]))
    rotation = np.roll(np.eye(3), "xyz".index(axis) + 1, axis=0)
    return np.vstack(points) @ rotation.T, np.vstack(triangles), np.vstack(normals) @ rotation.T


def housing(kind, size, axis, edge):
    import trimesh as tm

    points, triangles, normals = _box(size, edge) if kind == "box" else _barrel(size, axis, edge)
    return tm.Trimesh(
        vertices=points.copy(), faces=triangles.copy(), vertex_normals=normals.copy(), process=False
    )
