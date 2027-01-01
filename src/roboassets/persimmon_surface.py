"""Squat persimmons with a four-lobed calyx and short dry peduncle."""

from math import tau

import numpy as np

from .fruit_shape import profile
from .fruit_skin import pigment, smooth, spots
from .surface_maps import deform, unwrap


def _seams(a, t, phase):
    return (0.5 + 0.5 * np.cos(4 * a + 0.28 * np.sin(3 * a + phase) + 0.65 * t + phase)) ** 4


def bend(points, spec, size, phase):
    width, h = size
    x, y, z = points.T
    a, r, t = np.arctan2(y, x), np.hypot(x, y) / width, z / h + 0.5
    free = 1 - np.exp(-11 * (1 - r) - 1.41 * np.sin(2 * a) ** 2)
    seam = _seams(a, t, phase)
    cheek = 0.015 * (1 + np.cos(3 * a - 1.4 * t + phase)) + 0.011 * (1 + np.sin(2 * a + t))
    scale = 1 - free * (cheek + spec.depth * seam * (0.5 + 0.84 * t**5 + 0.77 * (1 - t) ** 6))
    dip = 0.048 * seam + 0.023 * (1 + np.sin(3 * a + phase))
    z = z - h * r * t**5 * free * dip * (1 - np.maximum(0, np.cos(a)) ** 2)
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    ripe = spec.key == "fuyu"
    tint[:] = (218, 64, 13) if ripe else (231, 108, 9)
    light = 0.44 + 0.22 * np.sin(a + phase + 1.4 * z) + 0.11 * cloud + 0.046 * speck
    mix(light, (246, 116, 22) if ripe else (253, 163, 24))
    mix(
        z**5 * (0.68 + 0.14 * cloud + 0.19 * _seams(a, z, phase)),
        (250, 166, 43) if ripe else (236, 188, 51),
    )
    # A narrow yellow-green ring protected by the sepals.
    mix(z**11 * (0.47 + 0.21 * cloud + 0.08 * speck), (202, 160, 50) if ripe else (152, 156, 37))
    dot, ring = spots(spec, r, 2450, 0.29)
    scuff = np.clip(0.61 * noise(67, 28) + 0.29 * speck + 0.16 * grain - 0.97, 0, 1)
    mix(0.58 * dot + 0.19 * ring, (144, 45, 9))
    mix(scuff * (0.35 + 0.38 * z**6), (102, 53, 35))
    center = (v < 0.5) & (r < 0.047 + 0.007 * grain)
    mix(center, (85, 40, 22))
    relief += 0.046 * pore + 0.057 * dot + 0.13 * scuff + 0.18 * center
    shade += 0.009 * speck - 0.016 * cloud
    roughness += 0.031 * speck + 0.21 * scuff + 0.12 * ring


def _leaves(spec, part, phase):
    """Four thick overlapping sepals follow the shoulder before rolling away."""
    radius, h = spec.diameter_mm / 2000, spec.body_mm / 1000
    tip = spec.crown_mm / 1000
    shape = profile(spec)
    r, z = np.array(smooth(shape[shape.index(max(shape)) :][::-1])).T
    outline = (
        (0, 0),
        (0.105, 0.045),
        (0.174, 0.103),
        (0.237, 0.196),
        (0.269, 0.29),
        (0.295, 0.41),
        (0.28, 0.53),
        (0.254, 0.65),
        (0.23, 0.72),
        (0.183, 0.81),
        (0.121, 0.89),
        (0.076, 0.94),
        (0.041, 0.973),
        (0.015, 0.989),
        (0, 1),
    )
    for i in range(4):
        angle = phase + tau * i / 4 + 0.183 * np.cos(i * 7.8 + phase)
        axis = np.array([np.cos(angle), np.sin(angle)])
        side = np.array([-axis[1], axis[0]])
        reach = part.size[0] * (0.898 + 0.132 * np.cos(phase * 1.4 + i * 2.7))
        up = 0.51 + 0.46 * np.sin(3.3 * i + phase)
        p, f, n, uv, _, _ = unwrap(smooth(outline), 32)
        # The main vein runs along each blade. Position on the flattened
        # cross-section gives a continuous pattern across the upper surface.
        uv[:, 0] = 0.5 + 1.54 * p[:, 0]
        uv[:, 1] = 0.02 + 0.72 * p[:, 2]

        def curve(q, axis=axis, side=side, reach=reach, up=up, angle=angle):
            x, y, t = q.T
            curl = np.sin(23 * t + 5 * x + angle) + 0.58 * np.sin(36 * t + 9 * x - angle)
            across = radius * (
                x * (0.99 + 0.096 * np.cos(3 * angle) + 0.056 * curl)
                + 0.107 * t * np.sin(4 * t + angle)
            )
            along = 0.024 * radius + t * (reach - 0.024 * radius)
            xy = np.outer(along, axis) + np.outer(across, side)
            ground = np.interp(np.hypot(along, across), r, z)
            # Move the anchor with the shaped cheek, keeping each blade
            # connected to the stalk. The dry edge turns up independently.
            section = np.column_stack((xy, ground - h / 2))
            skin = bend(section, spec, (radius, h), phase)
            ridge = 0.016 * np.exp(-296 * x * x)
            edge = x * x * (0.43 + 0.51 * np.sin(angle + 6 * t) + 0.205 * curl)
            fold = 0.13 * y + ridge + 0.78 * edge + 0.33 * x * np.cos(3.8 * t + angle) * t
            lifting = tip * (0.13 + 0.492 * up * t**3)
            skin[:, 2] += h / 2 + lifting + radius * fold
            return skin

        deform(p, n, curve, 1)
        yield p, f, n, uv


def _stalk(spec, phase):
    radius = spec.diameter_mm / 2000
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    guide = (
        (0, 0),
        (1, 0),
        (0.98, 0.19),
        (0.89, 0.47),
        (0.81, 0.66),
        (0.65, 0.82),
        (0.66, 0.94),
        (0.6, 0.994),
        (0.54, 1),
        (0.31, 0.975),
        (0, 0.966),
    )
    p, f, n, uv, dist, path = unwrap(guide, 44)
    base = 0.819 * h

    def rough(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        scale = (
            radius * 0.173 * (0.91 + 0.07 * np.sin(7 * a + t + phase) + 0.063 * np.cos(4 * a + t))
        )
        z = t + 0.043 * x * t**6
        return np.column_stack((x * scale + 0.031 * radius * t**2, y * scale, (h + tip - base) * z))

    deform(p, n, rough, 1)
    p[:, 2] += h + tip - p[:, 2].max()
    uv[:, 1] = np.interp(uv[:, 1], (0, dist[np.argmax(path[:, 1])], 1), (0.773, 0.925, 0.997))
    return p, f, n, uv


def crown(spec, part, phase):
    pieces = [*_leaves(spec, part, phase), _stalk(spec, phase)]
    points, faces, normals, uv = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(p) for p in points[:-1]])
    triangles = np.vstack([f + i for f, i in zip(faces, offsets, strict=True)])
    v, u = np.mgrid[0:256, 0:192]
    t, x = 1 - (v + 0.5) / 256, (u + 0.5) / 192 - 0.5
    main = np.exp(-1120 * x * x)
    fork = np.exp(7.1 * (np.cos(63 * t - 11 * np.abs(x) - 9 * x**2) - 1))
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.standard_normal(x.shape)
    shade = 0.79 + 0.28 * main + 0.113 * fork + 0.124 * grain + 0.041 * np.sin(42 * x - 11 * t)
    dry = spec.key == "fuyu"
    tint = shade[..., None] * (np.array((145, 119, 53)) if dry else np.array((112, 121, 34)))
    mix = pigment(tint)
    edge = np.clip(4 * t + 5 * x * x - 2 + 0.19 * grain + 0.32 * np.sin(31 * x + 12 * t), 0, 1)
    mix(edge * (0.54 + 0.29 * grain), (118, 72, 28))
    mix((t < 0.756) * (0.36 + 0.12 * grain) * np.exp(-9 * t), (59, 37, 16))
    mix(0.54 * main + 0.17 * fork, (175, 152, 83))
    mix((t > 0.768), (112, 87, 41))
    mix((t > 0.768) * (0.61 * grain + 0.31 * np.cos(12 * tau * x)), (57, 42, 17))
    mix(t > 0.925, (181, 148, 83))
    mix((t > 0.942) * (0.68 + 0.28 * grain), (114, 77, 35))
    return (
        np.vstack(points) - part.center,
        triangles,
        np.vstack(normals),
        np.vstack(uv),
        (np.uint8(np.clip(tint, 0, 255)), None, None),
    )
