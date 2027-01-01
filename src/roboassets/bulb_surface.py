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


def onion(points, spec, size, phase):
    """Unequal shoulders that gather into dry longitudinal folds near the neck."""
    radius, height = size
    x, y, z = points.T
    a = np.arctan2(y, x)
    r = np.hypot(x, y) / radius
    t = z / height + 0.5
    free = 1 - np.exp(-15 * (1 - r) - 0.85 * np.sin(2 * a) ** 2)
    flutes = 0.5 + 0.5 * np.cos(spec.ribs * a + phase + t + 0.53 * np.sin(3 * a + t))
    fine = np.cos(39 * a + 2 * t + 0.49 * np.cos(9 * a - t))
    folds = spec.depth * flutes**2 + 0.004 * (1 + fine)
    scale = 1 - free * (folds * (0.55 + t**4) + 0.017 * (1 + np.cos(a + phase + 3 * t)))
    z = z - height * t**6 * r * free * (0.026 * flutes + 0.036 * (1 + np.cos(a + phase)))
    return np.column_stack((x * scale, y * scale, z))


def onion_skin(spec, phase, coordinates, fields, maps):
    """Copper strokes in the dry outer tunic with fine veins and exposed magenta."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    wide = noise(46, 3)
    fiber = noise(168, 4)
    thread = np.cos(143 * a + 0.28 * np.sin(9 * a) + 0.66 * wide + z * 3.17)
    side = 0.5 + 0.5 * np.cos(a + phase - 0.63 * z)
    if spec.key == "red_globe":
        tint[:] = (109, 26, 46)
        mix(0.24 + 0.47 * side + 0.11 * cloud + 0.074 * wide, (155, 60, 63))
        mix(0.079 * wide + 0.07 * fiber + 0.068 * speck + 0.043, (205, 105, 55))
    else:
        tint[:] = (87, 13, 53)
        mix(0.37 + 0.31 * side + 0.11 * cloud + 0.099 * wide, (149, 26, 67))
        mix(0.074 * fiber + 0.087 * speck + 0.098 * wide, (188, 85, 50))
    # Short breaks in the dry wrapper reveal a cooler, glossier layer.
    rubbed = np.clip(0.54 * cloud + 0.51 * wide + 0.26 * speck + 0.08 * grain - 0.73, 0, 1)
    mix(0.92 * rubbed, (155, 41, 95))
    curl = np.cos(3 * a + phase + 0.44 * z + 0.06 * cloud)
    seam = np.exp(830 * (curl - 1)) * np.clip(0.35 + 0.3 * speck + 0.55 * z, 0, 1)
    shade += 0.029 * fiber + 0.026 * wide + 0.021 * thread - 0.21 * seam
    shade -= 0.16 * np.clip(0.56 * pore + speck - 1.72, 0, 1)
    relief += 0.087 * fiber + 0.078 * thread + 0.094 * wide + 0.31 * seam
    roughness += 0.064 * wide + 0.037 * fiber - 0.19 * rubbed
    shoulder = np.clip(0.63 * z**5 + 0.095 * fiber + 0.074 * wide, 0, 1)
    mix(shoulder, (164, 94, 64))
    mix((1 - z) ** 7 * (0.52 + 0.18 * cloud), (127, 48, 58))
    _plate(0.164, coordinates, fields, maps)


def papery_neck(spec, part, phase):
    """Folded, hollow collar. Keep the recessed inner wall inside the clipped rim."""
    radius, h = part.size
    tilt, angle, width = {
        "red_globe": (0.19, 2.52, 0.212),
        "red_flat": (0.37, 0.12, 0.19),
    }[spec.key]
    outline = (
        (0, 0),
        (1.56, 0),
        (1.51, 0.28),
        (1.03, 0.47),
        (0.74, 0.65),
        (0.68, 0.77),
        (0.73, 0.88),
        (0.902, 0.98),
        (0.908, 1),
        (0.724, 0.996),
        (0.57, 0.95),
        (0.38, 0.84),
        (0.32, 0.72),
        (0.27, 0.68),
        (0, 0.67),
    )
    shape = tuple((radius * width * x, h * (t - 0.5)) for x, t in outline)
    points, faces, normals, uv, distance, profile = unwrap(shape, 96)

    def bend(p):
        x, y, z = p.T
        a = np.arctan2(y, x)
        t = z / h + 0.5
        r = np.hypot(x, y) / (radius * width)
        twist = 5 * a + phase + 1.8 * t + 0.57 * np.sin(3 * a + t)
        crimps = 0.13 * np.cos(twist) + 0.081 * np.sin(11 * a + 3.3 * t)
        crimp = 1 + (0.31 + 0.69 * t) * (crimps - 0.25 * np.cos(2 * a + phase))
        fringe = 0.065 * np.sin(3 * a + phase) + 0.044 * np.cos(7 * a - phase)
        fringe += 0.021 * np.sin(17 * a - phase)
        cut = h * t**3 * (0.047 * np.cos(a - phase) + fringe) * np.minimum(r, 1)
        # Bend around the height of each clipped edge. Otherwise the inner
        # rim of a leaning sheath can fold back through its outside wall.
        along = np.clip((t + cut / h) / 1.07, 0, 1)
        lean = radius * tilt * along**2 * (3 - 2 * along)
        return np.column_stack(
            (x * crimp + lean * np.cos(angle), y * crimp + lean * np.sin(angle), z + cut)
        )

    deform(points, normals, bend, radius)
    _trim(points, normals, h)
    v, u = np.mgrid[0:144, 0:160]
    a = (u + 0.5) * tau / 160
    t = 1 - (v + 0.5) / 144
    rim = distance[np.argmax(profile[:, 1])]
    fibers = np.sin(29 * a + 2.8 * t) + np.cos(8 * a + phase) + 0.64 * np.sin(56 * a - t)
    rng = np.random.default_rng(29 * spec.mass_g)
    dust = rng.normal(size=u.shape)
    tint = np.broadcast_to(np.asarray(spec.rgb, float), (*u.shape, 3)).copy()
    mix = pigment(tint)
    mix(1.23 * t + 0.13 * fibers, (193, 112, 67))
    mix(0.18 * fibers + 0.05 * dust, (102, 51, 40))
    mix((t > rim - 0.021) & (t < rim + 0.05), (207, 159, 103))
    mix(np.clip(4 * (t - rim), 0, 1), (48, 22, 10))
    tint *= 1 + (0.089 * fibers + 0.074 * dust)[..., None]
    return points, faces, normals, uv, (np.uint8(np.clip(tint, 0, 255)), None, None)


def _trim(points, normals, h):
    """Fit a broken or slanted rim within the nominal height of the dry neck."""
    scale = h / (points[:, 2].max() + h / 2)
    points[:, 2] = (points[:, 2] + h / 2) * scale - h / 2
    normals[:, 2] /= scale
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)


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
    _trim(points, normals, h)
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
    count = 32 if spec.food == "garlic" else 20
    pieces = []
    rng = np.random.default_rng(spec.mass_g)
    # A circular section is perpendicular to the root tangent even at its
    # horizontal tip. Shearing a vertical tube flattens the tight bends.
    for i in range(count):
        angle = phase + i * 2.4
        reach = radius * rng.uniform(0.17, 0.48)
        if spec.food != "garlic":
            reach *= 0.71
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
