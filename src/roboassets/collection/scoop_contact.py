"""Scoop collision sections. Keep the mouth, wire loop and handle bores open."""

import numpy as np

from . import scoops


def _triangles(rings):
    """Start with a fan from the common pole, then split each quad."""
    for i, (a, b) in enumerate(zip(rings[:-1], rings[1:], strict=True)):
        for k in range(len(a)):
            yield np.array([a[k], b[k - 1], b[k]])
            if i:
                yield np.array([a[k], a[k - 1], b[k - 1]])


def _shell(rings, center, ratio):
    """Thin triangular frustums with a common pole, in millimetres."""
    scale = np.array([1.0, ratio])[:, None, None]
    for triangle in _triangles(rings):
        yield center + (triangle - center) * scale


def _cup():
    a = np.arange(20) * np.pi / 10
    # The first ring is the edge of the 4 mm flat on the cup. A single
    # bottom vertex lets the scoop roll sideways onto a triangular face.
    t = np.r_[0, scoops.FOOT_ANGLE, np.linspace(np.pi / 10, np.pi / 2, 5)][:, None]
    r = 24 * np.sin(t)
    z = 23.5 * (1 - np.cos(t))
    z[1] = 0
    z[-1] = 23.98
    rings = np.stack(
        (r * np.cos(a), 24 + r * np.sin(a), np.broadcast_to(z, (len(t), len(a)))), axis=-1
    )
    yield from _shell(rings, np.array([0, 24, 23.5]), 0.96)


def _plate():
    """Match the curved dish under a load in the movable scoop."""
    a = np.arange(16) * np.pi / 8
    r = np.linspace(0, 10.98, 4)[:, None]
    x, y = r * np.cos(a), 26.1 + r * np.sin(a)
    z = scoops._plate_height(x, y) + 0.52
    for triangle in _triangles(np.stack((x, y, z), axis=-1)):
        yield np.stack((triangle, triangle + [0, 0, 0.76]))


def _cylinder(start, end, radius, sides=16):
    v = np.asarray(end, float) - start
    v /= np.linalg.norm(v)
    first = np.eye(3)[np.argmin(np.abs(v))]
    second = np.cross(v, first)
    second /= np.linalg.norm(second)
    a = np.arange(sides) * 2 * np.pi / sides
    section = np.outer(np.cos(a), np.cross(second, v)) + np.outer(np.sin(a), second)
    return np.array([start, end])[:, None] + radius * section


def _handle(start, end, radius):
    """Use a drawn 0.65 mm tube so its mass stays near the cup and pivot."""
    direction = np.subtract(end, start)
    unit = direction / np.linalg.norm(direction)
    endcap = np.asarray(end) - unit * 0.6
    outer = _cylinder(start, endcap, radius)
    inner = _cylinder(start, endcap, radius - 0.65)
    for i in range(16):
        yield np.stack(
            [np.array([a[i - 1], a[i], b[i], b[i - 1]]) for a, b in zip(outer, inner, strict=True)]
        )
    yield _cylinder(endcap, end, radius)


def _idealisk():
    model = scoops.recipe(scoops.IDEALISK)
    for block in _cup():
        yield block, 0
    for i, s in enumerate(model.shapes):
        if s.kind != "sculpt":
            continue
        builder, args = s.data
        if builder is scoops._tube:
            if i == 5:
                for block in _handle(*args):
                    yield block, i
            else:
                yield _cylinder(*args), i
        elif builder is scoops._ring:
            tail, height, r = args
            wire = np.column_stack([tail, np.full(len(tail), height)])
            # Split each bend into three pieces.
            wire = wire[[0, 1, 5, 9, 13, 14, 18, 22, 26, 27]]
            for a, b in zip(wire[:-1], wire[1:], strict=True):
                yield _cylinder(a, b, r, 8), i
        elif builder is scoops._rail:
            path = np.array(args[0])
            offset = args[1] if len(args) > 1 else 0.0
            for a, b in zip(path[:-1], path[1:], strict=True):
                dy, dz = b[:2] - a[:2]
                normal = np.array([0.0, -dz, dy]) / np.hypot(dy, dz)
                u = np.array([[-1.0, 0, 0], [1.0, 0, 0], [1.0, 0, 0], [-1.0, 0, 0]])
                v = np.array([-1.0, -1.0, 1.0, 1.0])[:, None] * normal
                yield np.stack([[offset, y, z] + w * u + h * v for y, z, w, h in (a, b)]), i
        elif builder is scoops._plate:
            for block in _plate():
                yield block, i
    yield _cylinder((-8.295, 55.4, 19.4), (8.295, 55.4, 19.4), 1.64, 12), 7


def _uppfylld():
    from . import uppfylld as d

    t = np.linspace(0, np.pi / 2, 6)[:, None]
    x, y = d.outline(np.arange(24) * np.pi / 12)
    z = d.HEIGHT * (1 - np.cos(t))
    z[-1] = d.HEIGHT + 0.5
    rings = np.stack(
        (np.sin(t) * x, d.HEAD + np.sin(t) * y, np.broadcast_to(z, (len(t), len(x)))), axis=-1
    )
    for block in _shell(rings, np.array([0, d.HEAD, d.HEIGHT]), 0.913):
        yield block, 0

    # Match the radiused trapezoid of the grip. Section corners stay
    # parallel so each wall segment forms a closed convex prism.
    profile = np.array(
        [
            [-0.55, 1],
            [0.55, 1],
            [0.74, 0.9],
            [0.938, 0.47],
            [1, -0.038],
            [0.941, -0.44],
            [0.78, -0.77],
            [0.53, -1],
            [-0.53, -1],
            [-0.78, -0.77],
            [-0.941, -0.44],
            [-1, -0.038],
            [-0.938, 0.47],
            [-0.74, 0.9],
        ]
    )
    ys = [
        62.0,
        66.0,
        71.0,
        76.0,
        81.0,
        86.0,
        90.0,
        95.0,
        100.0,
        112.0,
        124.0,
        136.0,
        148.0,
        156.0,
        161.45,
        171.85,
        177.1,
        180.0,
    ]
    for y0, y1 in zip(ys[:-1], ys[1:], strict=True):
        mid = (y0 + y1) * 0.5
        w = d._width(mid)
        z, h = d._height(mid)
        for k in range(len(profile)):
            # The open end has a top overhang and a through hole in both faces.
            if (y0 >= 171.85 and k not in (0, 1, 2, 8)) or (y0 >= 177.1 and k != 1):
                continue
            points = profile[[k - 1, k]]
            if k in (1, 8) and y0 == 161.45:
                groups = [
                    np.array([[-0.55, points[0, 1]], [-d.BORE / w, points[1, 1]]]),
                    np.array([[d.BORE / w, points[0, 1]], [0.55, points[1, 1]]]),
                ]
            else:
                groups = [points]
            for group in groups:
                p = np.vstack((group * [w, h], group[::-1] * [w - 2.42, h - 2.42]))
                q = []
                for station in (y0, y1):
                    z1, _ = d._height(station)
                    shift = (d._width(station) - w) * np.sign(group[:, 0].sum())
                    q.append(
                        np.c_[p[:, 0] + shift, np.full(4, station), np.maximum(0, p[:, 1] + z1)]
                    )
                yield np.array(q), 1


def blocks(name):
    """Return local millimetre vertices and the corresponding visual part index."""
    if name == scoops.UPPFYLLD:
        for block, index in _uppfylld():
            yield block.reshape((-1, 3)) - [0, 90.0, 0], index
        return
    if name != scoops.IDEALISK:
        raise KeyError(name)
    for block, index in _idealisk():
        yield block.reshape((-1, 3)) - scoops.ROOT, index
