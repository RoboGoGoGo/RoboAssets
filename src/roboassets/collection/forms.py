"""Closed surfaces with explicit openings. Lengths here are millimetres."""

import numpy as np


def _strip(rings, *, ends=False):
    """Bridge corresponding points on a stack of counterclockwise contours."""
    rings = np.asarray(rings)
    pts = rings.reshape(-1, 3)
    grid = np.arange(len(pts)).reshape(rings.shape[:2])
    a, c = grid[:-1], grid[1:]
    b, d = np.roll(a, -1, 1), np.roll(c, -1, 1)
    faces = np.stack([a, b, c, b, d, c], axis=-1).reshape(-1, 3)
    if ends:
        for index in (0, -1):
            ids = grid[index]
            cap = np.column_stack((ids, np.roll(ids, -1), np.full(len(ids), len(pts))))
            faces = np.vstack((faces, cap if index else cap[:, ::-1]))
            pts = np.vstack((pts, rings[index].mean(axis=0)))
    return pts, faces


def _walls(outside, inside):
    for i in range(1, len(outside)):
        for j in range(outside.shape[1]):
            yield np.stack(
                [
                    np.stack((a[j - 1], a[j], b[j], b[j - 1]))
                    for a, b in zip(outside[i - 1 : i + 1], inside[i - 1 : i + 1], strict=True)
                ]
            )


def _join(strips):
    """Weld the shared boundaries of adjacent patches before computing normals."""
    xyz, indices = [], []
    offset = 0
    for pts, tri in strips:
        xyz.append(pts)
        indices.append(tri + offset)
        offset += len(pts)
    vertices, mapping = np.unique(np.vstack(xyz).round(7), axis=0, return_inverse=True)
    return vertices, mapping.ravel()[np.vstack(indices)]


def _turn(profile, sides):
    y, r = np.asarray(profile).T
    phase = np.arange(sides) * (2 * np.pi / sides)
    x = r[:, None] * np.cos(phase)
    return np.stack((x, np.broadcast_to(y[:, None], x.shape), -r[:, None] * np.sin(phase)), axis=-1)


def _wire(t, diameter, normal, coarse, *, closed=False):
    """Round sections perpendicular to a bent centerline."""
    direction = np.diff(t, axis=0)
    direction /= np.linalg.norm(direction, axis=1)[:, None]
    tangent = np.vstack((direction[0], direction[:-1] + direction[1:], direction[-1]))
    if closed:
        tangent[0] = tangent[-1] = direction[0] + direction[-1]
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    u = np.cross(tangent, normal)
    u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(tangent, u)
    angle = np.linspace(0, 2 * np.pi, 8 if coarse else 16, endpoint=False)
    if coarse and not closed:
        # Intersect successive cylinders at the plane bisecting each bend.
        # Passing the rim to the next segment keeps every side exactly planar.
        rim = (np.cos(angle)[:, None] * u[0] + np.sin(angle)[:, None] * v[0]) * diameter * 0.5
        rings = [t[0] + rim]
        for p, axis, mid in zip(t[1:], direction, tangent[1:], strict=True):
            rim -= np.outer(rim @ mid, axis) / (axis @ mid)
            rings.append(p + rim)
            j = len(rings) - 1
            if j < len(direction):
                out = direction[j]
                rim -= np.outer(rim @ out, out)
        return np.asarray(rings)
    return t[:, None, :] + diameter * 0.5 * (
        np.cos(angle)[None, :, None] * u[:, None, :] + np.sin(angle)[None, :, None] * v[:, None, :]
    )


def _rim(n):
    a = np.arange(4 * n) * np.pi / (2 * n) - 3 * np.pi / 4
    circle = np.column_stack([np.cos(a), np.sin(a)])
    # Matching samples on the four sides let neighboring tiles share all edges.
    t = np.arange(n) * 2 / n - 1
    side = np.ones_like(t)
    square = np.vstack([np.c_[t, -side], np.c_[side, t], np.c_[-t, side], np.c_[-side, -t]])
    return circle, square


def drilled(size, columns, rows, holes, bore, countersink=0):
    """A single plate, partitioned into one patch per mounting hole."""
    w, d, h = size
    circle, square = _rim(12)
    strips = []
    for j in range(rows):
        for i in range(columns):
            x, y = holes[j * columns + i]
            edge = (square / 2 + [i + 0.5, j + 0.5]) * [w / columns, d / rows] - [w / 2, d / 2]

            def level(xy, z):
                return np.column_stack((xy, np.full(len(xy), z)))

            hole = circle * bore + [x, y]
            flare = circle * (bore + countersink) + [x, y]
            rings = [
                level(edge, h / 2),
                level([x, y] + (flare - [x, y]) * 1.03, h / 2),
                level(flare, h / 2),
            ]
            if countersink:
                rings.append(level(hole, h / 2 - countersink))
            rings.extend(
                [
                    level(hole, -h / 2),
                    level([x, y] + (hole - [x, y]) * 1.04, -h / 2),
                    level(edge, -h / 2),
                ]
            )
            strips.append(_strip(rings))
            for side, outer in enumerate([j == 0, i == columns - 1, j == rows - 1, i == 0]):
                if outer:
                    ids = np.arange(side * 12, side * 12 + 13) % 48
                    wall = [
                        level(edge[ids], z) for z in (-h / 2, -h / 2 + 0.12, h / 2 - 0.12, h / 2)
                    ]
                    pts, faces = _strip(wall)
                    strips.append((pts, faces.reshape(3, 26, 3)[:, :-2].reshape(-1, 3)))
    return _join(strips)


def strainer():
    """Punch the floor and curved wall in the same continuous sheet."""
    n, sectors = 4, 36
    circle, square = _rim(n)
    strips = []

    # Arc length follows a flat base and then a circular shoulder.
    def sheet(u, v, t):
        angle = 2 * np.pi * u / sectors
        arc = np.clip(v - 2, 0, 8) * 0.19
        radius = 53 + np.minimum(v - 2, 0) * 11 + (63 + t) * np.sin(arc)
        z = 63 - (63 + t) * np.cos(arc) + np.maximum(0, v - 10) * 11
        return np.column_stack((radius * np.cos(angle), radius * np.sin(angle), z))

    for j in range(10):
        for i in range(sectors):
            u, v = (square / 2 + [i + 0.5, j + 0.5]).T
            r = sheet(np.array([0]), np.array([j + 0.5]), 0)[0, 0]
            du, dv = (circle / [2 * np.pi * r / sectors, 11.25]).T

            def port(radius, depth, i=i, j=j, du=du, dv=dv):
                return sheet(i + 0.5 + du * radius, j + 0.5 + dv * radius, depth)

            b = 1.85 if j < 2 else 2.65
            strips.append(
                _strip(
                    [
                        sheet(u, v, 0.7),
                        port(b + 0.32, 0.7),
                        port(b, 0.53),
                        port(b, -0.53),
                        port(b + 0.32, -0.7),
                        sheet(u, v, -0.7),
                    ]
                )
            )
    u = np.arange(n * sectors) / n
    # At the lower boundary, the outside faces point down.
    pts, tri = _strip([sheet(u, u * 0, 0.7), sheet(u, u * 0, -0.7)], ends=True)
    # Only the end caps of this temporary cylinder close the centre.
    strips.append((pts, tri[2 * len(u) :]))
    strips.append(
        _strip(
            [
                sheet(u, u * 0 + 10, 0.7),
                sheet(u, u * 0 + 12, 0.7),
                sheet(u, u * 0 + 12, -0.7),
                sheet(u, u * 0 + 10, -0.7),
            ]
        )
    )
    return _join(strips)


def box_end():
    a = np.arange(96) * 2 * np.pi / 96
    # The internal double hex consists of two 17 mm hexagons offset by 30 degrees.
    half = np.pi / 6
    bore = 8.57 / np.cos(half - abs((a + half / 2) % half - half / 2))

    def ring(radius, z):
        return np.column_stack([radius * np.cos(a), radius * np.sin(a), np.full(len(a), z)])

    return _join(
        [
            _strip(
                [
                    ring(13, -5),
                    ring(13.8, -4.7),
                    ring(14, -4.1),
                    ring(14, 4.1),
                    ring(13.8, 4.7),
                    ring(13, 5),
                    ring(10.5, 5),
                    ring(10.2, 4.95),
                    ring(bore, 4.1),
                    ring(bore, -4.1),
                    ring(10.2, -4.95),
                    ring(10.5, -5),
                    ring(13, -5),
                ]
            )
        ]
    )


def wrench_head():
    # Trace the two halves from the heel to the tips of the jaws. Both flats
    # remain parallel and the central cutout opens to the outside.
    sections = [
        (-16, 0, 8.1),
        (-13, 0, 10),
        (-10, 0, 13.7),
        (-7, 0, 16),
        (-4, 0, 17.4),
        (-3.2, 0, 17.7),
        (-3, 1.7, 17.8),
        (-2.3, 4, 18),
        (-1, 6.2, 18.3),
        (1, 7.9, 18.4),
        (3, 8.55, 18.5),
        (8, 8.55, 18),
        (13, 8.55, 16.4),
        (17, 8.55, 14.1),
        (20, 8.55, 11.6),
        (20.6, 8.85, 10.8),
    ]
    # Bridge across the shank below the cutout, then up each jaw separately.
    outer = [(b, y) for y, _, b in sections]
    inner = [(a, y) for y, a, _ in sections[5:]][::-1]
    outline = (
        outer + inner + [(-x, y) for x, y in inner[-2::-1]] + [(-x, y) for x, y in outer[::-1]]
    )
    return _forging(outline, 7.5, 0.48)


def _forging(outline, thickness, edge):
    """Chamfer an extruded simple polygon. Clip ears for the two concave faces."""
    xy = np.array(outline, dtype=float)
    tangent = np.roll(xy, -1, 0) - xy
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    inward = tangent[:, ::-1] * (-1, 1)
    normal = inward + np.roll(inward, 1, 0)
    inset = xy + edge * normal / np.sum(inward * normal, axis=1, keepdims=True)
    h = thickness / 2
    n = len(xy)
    pts, faces = _strip(
        [
            np.c_[ring, np.full(n, z)]
            for ring, z in [(inset, -h), (xy, -h + edge), (xy, h - edge), (inset, h)]
        ]
    )
    cap = []
    ids = list(range(n))
    while len(ids) > 2:
        for j, mid in enumerate(ids):
            tri = [ids[j - 1], mid, ids[(j + 1) % len(ids)]]
            p = inset[tri]
            sides = np.roll(p, -1, 0) - p
            normals = sides[:, ::-1] * (-1, 1)
            if (p[2] - p[0]) @ normals[0] <= 1e-8:
                continue
            others = inset[[i for i in ids if i not in tri]]
            if np.any(np.all(((others[:, None] - p) * normals).sum(axis=2) >= -1e-8, axis=1)):
                continue
            cap.append(tri)
            ids.pop(j)
            break
        else:
            raise ValueError("Self-intersecting or degenerate outline")
    cap = np.array(cap)
    return pts, np.vstack([faces, cap[:, ::-1], cap + 3 * n])


def elbow():
    a = np.arange(48) * np.pi / 24

    def section(theta, r, offset=0):
        x = 26 + r * np.cos(a)
        return np.column_stack(
            (
                x * np.cos(theta) - offset * np.sin(theta),
                r * np.sin(a),
                x * np.sin(theta) + offset * np.cos(theta),
            )
        )

    angles = np.linspace(0, np.pi / 2, 41)
    rings = []
    for r, sign in [(8, 1), (6.95, -1)]:
        for t in angles[::sign]:
            rings.append(section(t, r))
        theta = angles[::sign][-1]
        rings.extend([section(theta, r, sign * 7), section(theta, 14.95 - r, sign * 7)])
    return _join([_strip(rings + [rings[0]])])


def washer():
    rings = []
    for a in np.linspace(0.125, 2 * np.pi - 0.125, 96):
        z = 0.59 * a
        rings.append(
            [
                (r * np.cos(a), r * np.sin(a), z + dz)
                for r, dz in [
                    (6.47, -1.21),
                    (6.7, -1.43),
                    (11.1, -1.43),
                    (11.35, -1.2),
                    (11.35, 1.2),
                    (11.1, 1.43),
                    (6.7, 1.43),
                    (6.47, 1.21),
                ]
            ]
        )
    return _strip(np.asarray(rings)[:, ::-1], ends=True)


def plate(points, thickness, edge, side):
    x, y = points.T
    if x @ np.roll(y, -1) < y @ np.roll(x, -1):
        points = points[::-1]
    vertices, triangles = _forging(points, thickness, edge)
    if side:
        vertices = vertices[:, [0, 2, 1]] * [1, -1, 1]
    return vertices, triangles


def _sculpt(builder, args):
    return builder(*args)


def geometry(shape):
    builders = {
        "strainer": strainer,
        "drilled": drilled,
        "box_end": box_end,
        "wrench_head": wrench_head,
        "elbow": elbow,
        "washer": washer,
        "cushion": cushion,
        "towel": towel,
        "blade": blade,
        "plate": plate,
        "sculpt": _sculpt,
        "eyewear": eyewear,
    }
    vertices, faces = builders[shape.kind](*shape.data)
    return vertices, faces, None


def cushion(axis, phase):
    """Loft a slightly gathered cover around a raised welt on each face."""
    t = np.arange(64) * np.pi / 32

    def softened(v):
        return np.sign(v) * np.abs(v) ** 0.42

    x, y = softened(np.cos(t)), softened(np.sin(t))
    crease = 0.011 * np.sin(13 * t + phase) + 0.009 * np.sin(21 * t - 2 * phase)
    profiles = [
        (1, 0),
        (0.994, 0.43),
        (0.971, 0.68),
        (0.964, 0.72),
        (0.966, 0.78),
        (0.956, 0.82),
        (0.945, 0.81),
        (0.928, 0.83),
        (0.84, 0.898),
        (0.6, 0.964),
        (0.34, 0.995),
        (0.12, 1),
    ]
    rings = []
    for r, z in [(r, -z) for r, z in profiles[:0:-1]] + profiles:
        fold = np.exp(-(((abs(z) - 0.8) / 0.17) ** 2))
        height = z + 0.005 * r**2 * np.cos(3 * t + phase) + crease * fold * 0.57
        radius = r * (1 + crease * (0.07 + 0.64 * fold))
        ring = np.column_stack([x * radius, y * radius, height])
        if axis == 1:
            ring = ring[:, [0, 2, 1]] * [1, 1, -1]
        elif axis == 0:
            ring = ring[:, [2, 0, 1]]
        rings.append(ring)
    return _strip(rings, ends=True)


def towel():
    """One folded terry strip. Each cross section has a rounded, closed hem."""
    path = []
    for j in range(4):
        sign = (-1) ** j
        start = -157 if j else -145
        end = 157 if j < 3 else 136
        for x in np.linspace(start, end, 27):
            path.append((sign * x, 20 * j, 0, sign))
        if j < 3:
            for a in np.linspace(0, np.pi, 19)[1:-1]:
                path.append(
                    (
                        sign * (157 + 10 * np.sin(a)),
                        20 * j + 10 - 10 * np.cos(a),
                        -np.sin(a),
                        sign * np.cos(a),
                    )
                )
    t = np.arange(76) * np.pi / 38
    y = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.32
    d = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.32
    rings = []
    for x, z, nx, nz in path:
        relief = 1.7 * np.sin(6 * y + 0.015 * x) + 1.1 * np.cos(13 * y - 0.025 * x) + 0.003 * x * y
        depth = 8.87 * d * (1 + 0.035 * np.cos(x * 0.072 + 8 * y))
        rings.append(
            np.column_stack(
                (
                    x + nx * depth + 1.8 * np.cos(5 * y),
                    y * (136 + 1.6 * np.sin(x * 0.054 + z * 0.11)),
                    z + nz * depth + relief,
                )
            )
        )
    return _strip(rings, ends=True)


def eyewear(side, lens):
    a = np.arange(96) * np.pi / 48

    def contour(scale, depth):
        x = np.cos(a) / (0.48 + 0.52 * np.abs(np.cos(a)))
        z = np.sin(a) / (0.6 + 0.4 * np.abs(np.sin(a)))
        u = scale * (x * (1 + 0.09 * z) + side * 0.045 * z)
        v = scale * (z + side * 0.07 * x)
        return np.c_[u, v, depth - 0.42 * u**2 - 0.23 * v**2]

    if lens:
        ring = [
            contour(r, z)
            for r, z in [(0.2, -0.4), (0.75, -0.4), (1, -0.4), (1, 0.4), (0.75, 0.4), (0.2, 0.4)]
        ]
        pts, tri = _strip(ring, ends=True)
    else:
        ring = [
            contour(r, z)
            for r, z in [
                (1, -0.5),
                (1, 0.5),
                (0.975, 0.76),
                (0.89, 0.76),
                (0.862, 0.52),
                (0.862, -0.5),
                (0.89, -0.67),
                (0.975, -0.67),
                (1, -0.5),
            ]
        ]
        pts, tri = _join([_strip(ring)])
    return pts[:, [0, 2, 1]] * [1, -1, 1], tri


def blade(x, y, width, length):
    """Curved leaf with a central rib, concave edges and a tapered tip."""
    rings = []
    tangent = np.array([-y, x]) / np.hypot(x, y)
    for t in np.linspace(0, 1, 13):
        w = width * (1 - 0.998 * t**1.75)
        axis = np.array([x, y]) / np.hypot(x, y)
        base = np.array([x, y]) * (0.21 + 0.79 * t**1.65)
        rings.append(
            [
                (*(base + w * q * tangent + axis * (r - 0.22 * w * abs(q))), t * length)
                for q, r in [
                    (0, 0.9),
                    (0.5, 0.5),
                    (1, 0.18),
                    (1, -0.18),
                    (0.5, -0.5),
                    (0, -0.9),
                    (-0.5, -0.5),
                    (-1, -0.18),
                    (-1, 0.18),
                    (-0.5, 0.5),
                ]
            ]
        )
    return _strip(rings, ends=True)


def saw(length, teeth, height, end_height, depth, gauge):
    """One continuous blade with alternating ground bevels along the toothed edge."""
    rings = []
    for i in range(teeth * 2 + 1):
        t = i / (teeth * 2)
        top = height * (1 - t) + end_height * t
        tip = -depth * (i % 2)
        half = gauge / 2
        set_angle = (0.48 if i % 4 == 1 else -0.48) if i % 2 else 0
        rings.append(
            [
                (t * length, level, z * half)
                for level, z in [
                    (tip, -0.22 + set_angle),
                    (tip + depth * 0.66, -1),
                    (top, -1),
                    (top, 1),
                    (tip + depth * 0.66, 1),
                    (tip, 0.22 + set_angle),
                ]
            ]
        )
    return _strip(rings, ends=True)


def _through_eye(points, i, cy, bore, bevel, surface, *, blends=0):
    """Bridge the 16 axial sections at an eye in a 48-sided grip with a chamfered bore."""
    v, f = _strip(points, ends=True)
    j = i + 16
    cells = np.arange(len(points) * 48).reshape(len(points), 48)
    keep = np.ones((len(points) - 1, 48), dtype=bool)
    trim = 8
    for mid in (0, 24):
        keep[i:j, (mid + np.arange(-trim, trim)) % 48] = False
    shell = (v, f[np.r_[np.repeat(keep.ravel(), 2), np.ones(96, bool)]])
    # Both rectangles run counterclockwise as viewed from above.
    sections = []
    for side, mid in ((1, 0), (-1, 24)):
        index = (mid + side * np.arange(-trim, trim + 1)) % 48
        edge = v[
            np.r_[
                cells[i, index[:-1]],
                cells[i:j, index[-1]],
                cells[j, index[:0:-1]],
                cells[j:i:-1, index[0]],
            ]
        ]
        angles = np.arctan2(edge[:, 1] - cy, edge[:, 0])
        rings = [edge]
        for expansion, inset in bevel:
            xx = (bore + expansion) * np.cos(angles)
            yy = cy + (bore + expansion) * np.sin(angles)
            if blends and len(rings) == 1:
                # Follow the rounded grip up to the edge of a wide countersink.
                for t in np.linspace(0, 1, blends + 2)[1:-1]:
                    x = (1 - t) * edge[:, 0] + t * xx
                    y = (1 - t) * edge[:, 1] + t * yy
                    rings.append(np.column_stack((x, y, surface(x, y, side))))
            zz = surface(xx, yy, side) - side * inset
            rings.append(np.column_stack((xx, yy, zz)))
        sections.append(rings)
    v, f = _join((shell, _strip(sections[0] + sections[1][::-1])))
    used, faces = np.unique(f, return_inverse=True)
    return v[used], faces.reshape(-1, 3)
