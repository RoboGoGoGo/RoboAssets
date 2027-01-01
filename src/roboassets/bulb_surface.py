"""Cured whole bulbs, papery sheaths and the dry remnants of fine roots."""

from math import tau

import numpy as np

from .fruit_skin import pigment
from .surface_maps import deform, unwrap


def _cloves(spec, a, t, phase):
    seam = spec.ribs * a + phase + 0.8 * t
    seam += 0.67 * np.sin(3 * a + t) + 0.47 * np.sin(2 * a - 1.9 * t)
    return (0.5 + 0.5 * np.cos(seam)) ** 3


def garlic(points, spec, size, phase):
    """Clove grooves pull the wrapper inward from the shoulder and basal plate."""
    width, height = size
    x, y, z = points.T
    t = z / height + 0.5
    a = np.arctan2(y, x)
    r = np.hypot(x, y) / width
    free = 1 - np.exp(-17 * (1 - r) - 1.6 * np.sin(2 * a) ** 2)
    cleft = _cloves(spec, a, t, phase)
    fullness = 0.9 + 0.25 * np.cos(2 * a + phase) + 0.14 * np.cos(3 * a + 0.54)
    depth = spec.depth * (0.95 + 0.55 * (1 - t))
    grain = 0.006 * (1 + np.sin(39 * a + 3 * t + 0.52 * np.cos(9 * a)))
    shrink = cleft * depth * fullness + 0.018 * (1 + np.sin(a + 4 * t)) + grain
    scale = 1 - free * shrink
    z = z - height * 0.145 * r * t**3 * cleft * free
    return np.column_stack((x * scale, y * scale, z))


def garlic_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    cleft = _cloves(spec, a, z, phase)
    coarse, fine = noise(43, 3), noise(160, 6)
    streak = 0.34 * coarse + 0.16 * fine + 0.12 * cloud + 0.056 * speck
    if spec.key == "purple_stripe":
        tint[:] = (229, 217, 194)
        mix(0.36 + streak - 0.72 * z**3, (136, 45, 83))
        mix(cleft * 0.23, (143, 99, 141))
    else:
        tint[:] = (232, 222, 203)
        mix(0.18 + streak, (211, 188, 142))
        mix(0.24 * (1 - z) + 0.39 * cleft + 0.11 * speck, (197, 162, 134))
    fiber = np.sin(89 * a + phase + 4 * z + 1.46 * coarse + 0.36 * cloud)
    crease = np.exp(91 * (np.cos(3 * a + 2 * z + phase + 0.066 * cloud) - 1))
    strip = np.clip(0.18 + z + 0.12 * speck, 0, 1) * crease
    shade += 0.031 * fine + 0.035 * coarse - 0.14 * cleft - 0.13 * strip
    relief += 0.083 * fiber + 0.106 * fine + 0.11 * coarse + 0.23 * strip
    roughness += 0.043 * coarse + 0.044 * strip
    mix(0.52 * z**5 + 0.08 * fine, (205, 181, 146))
    _plate(0.276, coordinates, fields, maps)


def _plate(size, coordinates, fields, maps):
    """Dry root plate with a dark, irregular edge under the bulb."""
    _, r, a, v = coordinates
    _, speck, pore, grain, _ = fields
    tint, shade, roughness, relief = maps
    edge = size * (1 + 0.036 * speck + 0.023 * np.cos(13 * a))
    rim = (v < 0.5) & (r < edge)
    core = (v < 0.5) & (r < edge * 0.83)
    mix = pigment(tint)
    mix(rim, (129, 82, 39))
    mix(core, (191, 153, 100))
    shade += rim * (0.13 * pore + 0.16 * grain)
    relief += rim * (0.24 + 0.23 * grain)
    roughness += 0.15 * rim


def neck(spec, part, phase):
    """A slanted cut across a bundle of curved dry leaf sheaths."""
    radius, h = part.size
    meridian = (
        (0, 0),
        (0.34, 0),
        (0.325, 0.092),
        (0.284, 0.195),
        (0.25, 0.31),
        (0.241, 0.49),
        (0.25, 0.66),
        (0.24, 0.83),
        (0.256, 0.96),
        (0.26, 1),
        (0.214, 0.992),
        (0.185, 0.968),
        (0.15, 0.976),
        (0.08, 0.98),
        (0, 0.979),
    )
    points, faces, normals, uv, distance, path = unwrap(
        tuple((x * radius, (z - 0.5) * h) for x, z in meridian), 64
    )
    tilt, angle = (0.43, 2.67) if spec.key == "white_garlic" else (0.22, 0.07)

    def bend(p):
        x, y, z = p.T
        t = z / h + 0.5
        a = np.arctan2(y, x)
        flutes = np.sin(8 * a + 1.5 * t + phase) + 0.46 * np.sin(15 * a - 1.8 * t)
        scale = 1 + 0.059 * flutes + 0.023 * np.cos(2 * a + phase)
        lean = radius * (tilt * t**2 - 0.047 * np.sin(t * tau))
        cut = 0.245 * (x * np.cos(phase) + y * np.sin(phase))
        cut += np.hypot(x, y) * (0.069 * flutes + 0.036 * np.cos(4 * a - 0.8 * t))
        return np.column_stack(
            (x * scale + lean * np.cos(angle), y * scale + lean * np.sin(angle), z - t**5 * cut)
        )

    deform(points, normals, bend, radius)
    # Scale the actual rim to the height of the original hardneck.
    scale = h / (points[:, 2].max() + h / 2)
    points[:, 2] = (points[:, 2] + h / 2) * scale - h / 2
    normals[:, 2] /= scale
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    v, u = np.mgrid[0:144, 0:128]
    a = (u + 0.5) * tau / 128
    level = 1 - (v + 0.5) / 144
    grain = np.sin(19 * a + 2.2 * level) + np.sin(37 * a - 4 * level)
    grain += np.cos(9 * a + phase) + 0.8 * np.sin(5 * a + level * 3.07)
    rng = np.random.default_rng(spec.mass_g)
    dust = rng.normal(size=u.shape)
    tint = np.broadcast_to(np.array((222, 202, 164), dtype=float), (*u.shape, 3)).copy()
    mix = pigment(tint)
    mix(0.125 * grain + 0.11 * dust + 0.19, (253, 244, 219))
    rim = np.argmax(path[:, 1])
    core = np.argmin(path[rim:, 1]) + rim
    mix(level >= distance[rim], (172, 134, 79))
    mix(level >= distance[core], (226, 203, 147))
    tint *= 1 + (0.042 * grain + 0.05 * dust)[..., None]
    return points, faces, normals, uv, (np.uint8(np.clip(tint, 0, 255)), None, None)


def roots(spec, part, phase):
    """Sweep fine tapered stubs outwards under the plate, clear of the floor."""
    radius, h = part.size
    count = 32
    pieces = []
    rng = np.random.default_rng(spec.mass_g)
    # A circular section is perpendicular to the root tangent even at its
    # horizontal tip. Shearing a vertical tube flattens the tight bends.
    for i in range(count):
        angle = phase + i * 2.4
        reach = radius * rng.uniform(0.17, 0.48)
        origin = reach * rng.uniform(0.28, 0.53)
        width = min(0.055 * h, 0.017 * radius) * rng.uniform(0.68, 1.11)
        length = np.hypot(reach - origin, 0.75 * h)
        curve = rng.uniform(-1, 1) * min(0.20 * (reach - origin), 0.13 * h)
        direction = np.array([np.cos(angle), np.sin(angle)])
        side = np.array([-direction[1], direction[0]])
        pieces.append(_root(h, width, length, origin, reach, curve, direction, side))

    vertices, faces, ns, tex = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(v) for v in vertices[:-1]])
    v, u = np.mgrid[0:48, 0:32]
    fiber = 0.99 + 0.11 * np.cos(5 * u * tau / 32 + 0.21 * v) - 0.004 * v
    rgb = fiber[..., None] * np.array(part.finish.rgb)
    return (
        np.vstack(vertices),
        np.vstack([f + offset for f, offset in zip(faces, offsets, strict=True)]),
        np.vstack(ns),
        np.vstack(tex),
        (np.uint8(np.clip(rgb, 0, 255)), None, None),
    )


def _root(h, width, length, origin, reach, curve, direction, side):
    guide = (
        (0, 0),
        (1, 0),
        (1.05, 0.14),
        (1, 0.25),
        (0.91, 0.38),
        (0.82, 0.52),
        (0.75, 0.64),
        (0.7, 0.75),
        (0.53, 0.87),
        (0.43, 0.978),
        (0, 1),
    )
    path = tuple((w * width, t * length) for w, t in guide)
    p, f, n, uv, _, _ = unwrap(path, 8)

    def bend(points):
        x, y, z = points.T
        t = z / length
        radius = origin + t * (reach - origin)
        offset = curve * np.sin(3.9 * t)
        center = np.outer(radius, direction) + np.outer(offset, side)
        height = h * (0.79 * (1 - t) ** 2 - 0.405)
        velocity = (reach - origin) * direction + np.outer(3.9 * curve * np.cos(3.9 * t), side)
        tangent = np.column_stack((velocity, -1.58 * h * (1 - t)))
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        u = np.cross((0, 0, 1), tangent)
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        return (
            np.column_stack((center, height)) + u * x[:, None] + np.cross(tangent, u) * y[:, None]
        )

    deform(p, n, bend, width)
    return p, f, n, uv
