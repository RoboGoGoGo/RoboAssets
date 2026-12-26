"""Closed, filleted solids with smooth analytic edge normals for GLB export."""

from functools import lru_cache

import numpy as np


@lru_cache(maxsize=128)
def revolved(profile, sides=48):
    """Lathe a solid or a through bore with shared rings and analytic normals."""
    path = np.asarray(profile)
    step = np.diff(path, axis=0)
    length = np.linalg.norm(step, axis=1)
    tangent = step / length[:, None]
    slopes = tangent[:, ::-1] * (1, -1)
    bore = profile[0][0] > 0
    rings, normals = [], []
    for k in range(0 if bore else 1, len(path) - 1):
        before, after = slopes[k - 1], slopes[k]
        # A shared vertex has a single normal. Bracket sharp shoulders with
        # support rings on the existing faces to keep the highlight local
        # (at most 50 microns) without cutting into the wall or splitting it.
        sharp = before @ after <= np.cos(np.deg2rad(38))
        if sharp:
            rings.append(path[k] - tangent[k - 1] * min(length[k - 1] / 8, 5e-5))
            normals.append(before)
        rings.append(path[k])
        bisector = before + after
        scale = np.linalg.norm(bisector)
        if scale < 1e-12:
            raise ValueError("Revolved profile folds back on itself")
        normals.append(bisector / scale)
        if sharp:
            rings.append(path[k] + tangent[k] * min(length[k] / 8, 5e-5))
            normals.append(after)

    angle = np.arange(sides) * (2 * np.pi / sides)
    radial = np.column_stack((np.cos(angle), np.sin(angle), np.zeros(sides)))

    def spin(rows):
        r, z = np.asarray(rows).T
        xyz = r[:, None, None] * radial
        xyz[:, :, 2] = z[:, None]
        return xyz.reshape(-1, 3)

    points, directions = spin(rings), spin(normals)
    grid = np.arange(len(points)).reshape(-1, sides)
    nxt = np.roll(grid, -1, axis=1)
    a, b = (grid, nxt) if bore else (grid[:-1], nxt[:-1])
    c, d = (a + sides) % len(points), (b + sides) % len(points)
    faces = np.stack((a, b, c, c, b, d), axis=-1).reshape(-1, 3)
    if not bore:
        # One vertex per pole keeps even tapered tips watertight.
        low = np.full(sides, len(points))
        faces = np.vstack((faces, np.c_[grid[0], low, nxt[0]], np.c_[grid[-1], nxt[-1], low + 1]))
        points = np.vstack((points, (0, 0, path[0, 1]), (0, 0, path[-1, 1])))
        directions = np.vstack((directions, (0, 0, -1), (0, 0, 1)))
    return points, faces, directions


@lru_cache(maxsize=256)
def _box(size, edge, steps, *, subdivisions=1):
    # Six patches with planar centers. Weld boundaries before exporting normals.
    half = np.asarray(size) / 2
    core = half - edge
    sample = np.linspace(0, edge, steps + 1)
    n = 2 * len(sample) + subdivisions - 1
    coords = [
        np.r_[-v - sample[::-1], np.linspace(-v, v, subdivisions + 1)[1:-1], v + sample]
        for v in core
    ]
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


def has_dimples(name, part):
    return name == "golf_ball" and part.name == "ball" and len(part.size) == 1


@lru_cache(maxsize=8)
def golf_ball(radius):
    """Recess dimples into a single watertight shell. Keep the poles and equator full size."""
    unit, faces, _ = ellipsoid((2, 2, 2), sides=288)
    x, y, z = unit.T
    # Stagger successive parallels and reduce the count near the poles.
    # Each patch lies within its own band, so only the nearest meridian
    # of that band needs to be evaluated for each vertex.
    bands = 18
    pitch = np.pi / bands
    row = np.minimum(np.floor(np.arccos(z) / pitch), bands - 1)
    theta = (row + 0.5) * pitch
    count = np.rint(31 * np.sin(theta))
    step = 2 * np.pi / count
    phase = (row % 2) / 2
    phi = (np.rint(np.arctan2(y, x) / step - phase) + phase) * step
    center = np.column_stack(
        (np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta))
    )
    # Distance to the rim in angular coordinates. A quadratic in 1-cos(a)
    # gives a smooth transition with zero slope at the edge of each recess.
    half = np.minimum(pitch / 2, np.arcsin(np.sin(theta) * np.sin(step / 2)))
    width = 1 - np.cos(0.956 * half)
    dot = np.einsum("ij,ij->i", unit, center)
    q = np.maximum(0, 1 - (1 - dot) / width)
    depth = 0.011
    scale = 1 - depth * q**2
    points = unit * scale[:, None]
    tangent = center - dot[:, None] * unit
    normals = points + (2 * depth * q / width)[:, None] * tangent
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return points * radius, faces, normals


def housing(kind, size, axis, edge, *, compact=False, angles=(), sides=None):
    import trimesh as tm

    if kind == "ellipsoid":
        points, triangles, normals = ellipsoid(size, angles=angles)
    elif kind == "leaf":
        points, triangles, normals = leaf(size, angles)
    elif kind == "box":
        points, triangles, normals = _box(size, edge, 2 if compact else 3)
    else:
        points, triangles, normals = _barrel(
            size, axis, edge, 2 if compact else 4, sides or (32 if compact else 48)
        )
    return tm.Trimesh(
        vertices=points.copy(), faces=triangles.copy(), vertex_normals=normals.copy(), process=False
    )


@lru_cache(maxsize=32)
def loop_segment(size, segment, sides=32):
    """Sweep an oval handle along a straight grip or a quarter bend.

    Each section closes at the shared tangent plane. The inner end sinks
    slightly into the curved vessel wall, avoiding a seam at the join.
    """
    width, depth, height = size
    if segment == "handle":
        t = depth
        angle = np.full(2, np.pi / 2)
        y = np.zeros(2)
        z = np.array([-height / 2, height / 2])
    else:
        t = height / 1.5
        angle = np.r_[0, np.linspace(0, np.pi / 2, sides // 2 + 1)]
        y = -depth / 2 + t * (1.5 - np.sin(angle))
        z = height / 2 - t * np.cos(angle)
        y[0] = depth / 2 + 0.18 * t
    phi = np.arange(sides) * (2 * np.pi / sides)
    a, b = np.cos(phi)[None, :], np.sin(phi)[None, :]
    sy = np.sin(angle[:, None]) * b
    sz = np.cos(angle[:, None]) * b
    x = np.broadcast_to(a, sy.shape)
    points = np.stack((width * x / 2, y[:, None] + t * sy / 2, z[:, None] + t * sz / 2), axis=-1)
    normals = np.stack((x / width, sy / t, sz / t), axis=-1).reshape(-1, 3)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    # A closed volume on each member also keeps the geometry independently usable.
    start = np.arange(sides)
    i = np.arange(sides * (len(y) - 1))
    j = i + 1 - ((i + 1) % sides == 0) * sides
    last = start + len(i)
    count = len(y) * sides
    triangles = np.vstack(
        (
            np.column_stack([i, j, i + sides]),
            np.column_stack([j, j + sides, i + sides]),
            np.column_stack([start, np.full(sides, count), np.roll(start, -1)]),
            np.column_stack([last, np.roll(last, -1), np.full(sides, count + 1)]),
        )
    )
    points = np.vstack((points.reshape(-1, 3), [0, y[0], z[0]], [0, y[-1], z[-1]]))
    normals = np.vstack((normals, [0, np.cos(angle[0]), -np.sin(angle[0])], [0, 0, 1]))
    if segment == "upper_bridge":
        points[:, 2] *= -1
        normals[:, 2] *= -1
        triangles = triangles[:, ::-1].copy()
    return points, triangles, normals


@lru_cache(maxsize=32)
def _leaf_blank(size):
    """Closed blade running from -Y to +Y. Both tips sit on local Z = 0."""
    width, length, height = size
    count, sides = 14, 16
    t = np.arange(1, count)[:, None] / count
    angle = np.arange(sides) * (-2 * np.pi / sides)
    cross = np.cos(angle)
    arch = np.sin(t * np.pi)
    x = cross * arch**0.84 * (1.19 - 0.38 * t)
    x *= width / (2 * x.max())
    y = np.broadcast_to((t - 0.5) * length, x.shape)
    # Roll the margin down and curl the tip back. The top and underside
    # meet at a continuous edge, with a shallow fold along the midrib.
    z = arch * (1 - 0.41 * abs(cross) + 0.054 * np.sin(angle) + 0.1 * cross * np.sin(4 * np.pi * t))
    z *= height / z.max()
    points = np.column_stack([p.ravel() for p in (x, y, z)])
    num = len(points)
    points = np.vstack((points, [0, -length / 2, 0], [0, length / 2, 0]))
    i = np.arange(num - sides)
    j = i + 1 - ((i + 1) % sides == 0) * sides
    start = np.arange(sides)
    end = num - sides + start
    triangles = np.vstack(
        (
            np.column_stack([i, j, i + sides]),
            np.column_stack([j, j + sides, i + sides]),
            np.column_stack([start, np.full(sides, num), np.roll(start, -1)]),
            np.column_stack([end, np.roll(end, -1), np.full(sides, num + 1)]),
        )
    )
    a, b, c = points[triangles].transpose(1, 0, 2)
    face = np.cross(b - a, c - a)
    normals = np.zeros_like(points)
    for indices in triangles.T:
        np.add.at(normals, indices, face)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    return points, triangles, normals


def leaf_bounds(size, angles):
    from .robots.bodywork import rotation

    xyz = _leaf_blank(size)[0] @ rotation(angles).T
    return (xyz.max(0) + xyz.min(0)) / 2, np.ptp(xyz, axis=0)


def leaf(size, angles):
    from .robots.bodywork import rotation

    xyz, triangles, normals = _leaf_blank(size)
    center, _ = leaf_bounds(size, angles)
    return xyz - center @ rotation(angles), triangles, normals


@lru_cache(maxsize=256)
def loft(sections, steps=5):
    """Join rounded-rectangle cross sections, with smooth sides and flat end faces.

    Each section gives elevation, width, depth, corner radius and center X and Y.
    Matching the same angle at each corner keeps the side normals continuous
    across the transition from a straight wall into a fillet.
    """
    data = np.asarray(sections, dtype=float)
    if (
        data.ndim != 2
        or data.shape[1] != 6
        or not np.isfinite(data).all()
        or type(steps) is not int
        or steps < 1
    ):
        raise ValueError("Invalid loft sections or corner subdivision")
    z, w, d, radius, x, y = data.T
    if (
        len(z) < 2
        or np.any(np.diff(z) <= 0)
        or np.any(radius <= 0)
        or np.any(2 * radius >= np.minimum(w, d))
    ):
        raise ValueError("Invalid cross section or elevation")
    corners = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]])
    angles = np.arange(4)[:, None] * np.pi / 2 + np.linspace(0, np.pi / 2, steps + 1)
    radial = np.column_stack((np.cos(angles.ravel()), np.sin(angles.ravel())))
    signs = np.repeat(corners, steps + 1, axis=0)
    count = len(radial)
    middle = np.column_stack((x, y))
    core = np.column_stack((w, d)) / 2 - radius[:, None]
    xy = middle[:, None, :] + core[:, None, :] * signs + radius[:, None, None] * radial
    points = np.concatenate((xy, np.broadcast_to(z[:, None, None], (*xy.shape[:2], 1))), axis=-1)
    rise = np.diff(points, axis=0)
    slant = -np.sum(rise[:, :, :2] * radial, axis=-1) / rise[:, :, 2]
    normals = np.empty_like(rise)
    normals[:, :, :2] = radial
    normals[:, :, 2] = slant
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    side = np.vstack((normals[:1], normals[1:] + normals[:-1], normals[-1:]))
    side /= np.linalg.norm(side, axis=2, keepdims=True)
    vertices = [points.reshape(-1, 3)]
    shading = [side.reshape(-1, 3)]
    a = np.arange(count * (len(z) - 1))
    b = a + 1 - ((a + 1) % count == 0) * count
    faces = [np.column_stack((a, b, a + count)), np.column_stack((b, b + count, a + count))]
    # Duplicate the two rims to keep the cap normals independent of the walls.
    for index, sign in ((0, -1), (-1, 1)):
        first = sum(map(len, vertices))
        vertices.append(np.vstack((points[index], [x[index], y[index], z[index]])))
        shading.append(np.tile((0, 0, sign), (count + 1, 1)))
        ring = first + np.arange(count)
        faces.append(np.column_stack((ring, np.roll(ring, -sign), np.full(count, first + count))))
    return np.vstack(vertices), np.vstack(faces), np.vstack(shading)
