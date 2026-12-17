"""Closed, filleted solids with smooth analytic edge normals for GLB export."""

from functools import lru_cache

import numpy as np


@lru_cache(maxsize=256)
def _box(size, edge, steps):
    # Six patches with planar centers. Weld boundaries before exporting normals.
    half = np.asarray(size) / 2
    core = half - edge
    sample = np.linspace(0, edge, steps + 1)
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
def _barrel(size, axis, edge, steps, n):
    radius, length = size
    angle = np.arange(n) * (2 * np.pi / n)
    radial = np.stack([np.cos(angle), np.sin(angle), np.zeros(n)], axis=1)
    k = np.array([0, 0, 1])
    points, normals, triangles = [], [], []
    ring = np.arange(n)
    for sign in (-1, 1):
        for t in (
            np.linspace(-np.pi / 2, 0, steps + 1)
            if sign < 0
            else np.linspace(0, np.pi / 2, steps + 1)
        ):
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


@lru_cache(maxsize=32)
def ellipsoid(size, sides=48, angles=()):
    """Latitude rings with shared poles and analytic surface normals."""
    angle = np.arange(sides) * (2 * np.pi / sides)
    lat = np.linspace(-np.pi / 2, np.pi / 2, sides // 2 + 1)[1:-1, None]
    if angles and any(angles):
        from .robots.bodywork import rotation

        # Include all support points on the three catalog axes. A regular
        # latitude grid otherwise shrinks the bounds of a tilted ellipsoid.
        u = rotation(angles) * size
        x, y, z = np.vstack([u, -u]).T
        a = np.arctan2(y, x) % (2 * np.pi)
        t = np.arctan2(z, np.hypot(x, y))
        angle = np.unique(np.round(np.r_[angle, a], 10))
        angle = angle[angle < 2 * np.pi - 1e-8]
        lat = np.unique(np.round(np.r_[lat[:, 0], t], 10))
        lat = lat[np.abs(lat) < np.pi / 2 - 1e-8, None]
        sides = len(angle)
    xyz = np.stack(
        [
            np.cos(lat) * np.cos(angle),
            np.cos(lat) * np.sin(angle),
            np.broadcast_to(np.sin(lat), (len(lat), sides)),
        ],
        axis=-1,
    ).reshape(-1, 3)
    poles = len(xyz)
    xyz = np.vstack([xyz, [0, 0, -1], [0, 0, 1]])
    normals = xyz / size
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    a = np.arange(poles - sides)
    b = a + 1 - ((a + 1) % sides == 0) * sides
    first = a[:sides]
    last = first + poles - sides
    faces = np.vstack(
        [
            np.column_stack([a, b, a + sides]),
            np.column_stack([a + sides, b, b + sides]),
            np.column_stack([first, np.full(sides, poles), np.roll(first, -1)]),
            np.column_stack([last, np.roll(last, -1), np.full(sides, poles + 1)]),
        ]
    )
    return xyz * size / 2, faces, normals


def housing(kind, size, axis, edge, *, compact=False, angles=()):
    import trimesh as tm

    if kind == "ellipsoid":
        points, triangles, normals = ellipsoid(size, angles=angles)
    elif kind == "box":
        points, triangles, normals = _box(size, edge, 2 if compact else 3)
    else:
        points, triangles, normals = _barrel(
            size, axis, edge, 2 if compact else 4, 32 if compact else 48
        )
    return tm.Trimesh(
        vertices=points.copy(), faces=triangles.copy(), vertex_normals=normals.copy(), process=False
    )
