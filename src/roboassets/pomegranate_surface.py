"""Faceted pomegranate cheeks, leathery rind and the dry flower at the tip."""

from math import tau

import numpy as np

from .fruit_skin import pigment, spots
from .surface_maps import deform, unwrap


def _facets(spec, a, t, phase):
    theta = spec.ribs * a + phase + 0.33 * np.cos(3 * a - 1.97 * t) + 0.43 * t
    return (0.5 + 0.5 * np.cos(theta)) ** 0.77


def bend(points, spec, size, phase):
    radius, h = size
    x, y, z = points.T
    r, t, a = np.hypot(x, y) / radius, z / h + 0.5, np.arctan2(y, x)
    free = 1 - np.exp(-10 * (1 - r) - 2.26 * np.sin(2 * a) ** 2)
    face = _facets(spec, a, t, phase)
    cheek = 0.016 * (1 + np.cos(3 * a + 2 * t + phase))
    scale = 1 - free * (spec.depth * face + cheek + 0.011 * (1 + np.sin(a + phase - 1.3 * t)))
    roll = 0.035 * face + 0.017 * (1 + np.sin(2 * a + phase + 0.78 * t))
    z = z - h * t**5 * r * free * roll
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    dark = spec.key == "dark_pomegranate"
    tint[:] = (36, 14, 26) if dark else (150, 16, 35)
    light = 0.35 + 0.24 * np.sin(a + phase + z) + 0.115 * cloud + 0.049 * speck
    mix(light, (81, 32, 54) if dark else (219, 45, 45))
    # A fine purple bloom on the dark fruit, a broad bronze blush
    # and scattered parchment-colored spots on the larger red fruit.
    if dark:
        mix(0.12 * cloud + 0.082 * speck + 0.063 * grain + 0.12 * z**4, (105, 85, 117))
    else:
        patch = np.cos(a - 2.8 * z + phase)
        bronze = np.clip(0.57 * patch + 0.17 * cloud + 0.14 * speck + 0.066 * pore - 0.21, 0, 1)
        mix(bronze, (223, 148, 60))
        mix(z**8 * (0.61 + 0.19 * speck), (166, 50, 36))
        roughness += 0.11 * bronze
    dot, halo = spots(spec, r, 4550, 0.31)
    mix((0.28 if dark else 0.52) * dot, (219, 166, 99))
    fleck = np.clip(0.53 * speck + 0.39 * pore + 0.21 * grain - 1.06, 0, 1)
    mix(0.71 * fleck, (75, 44, 18))
    bottom = v < 0.5
    d = r + 0.005 * speck + 0.004 * grain
    mix(bottom & (d < 0.108), (61, 37, 25))
    mix(bottom & (d < 0.088), (177, 132, 81))
    mix((bottom & (d < 0.054)) * (0.53 + 0.21 * grain), (99, 69, 35))
    relief += 0.08 * pore + 0.028 * speck + 0.092 * fleck - 0.083 * dot
    roughness += 0.048 + 0.095 * halo + 0.12 * fleck
    shade += 0.016 * speck + 0.025 * grain - 0.099 * fleck


def crown(spec, part, phase):
    """One hollow collar, drying into five or six unequal tips."""
    radius, _ = part.size
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    dark = spec.key == "dark_pomegranate"
    guide = (
        (0, -0.51),
        (0.91, -0.51),
        (0.94, -0.31),
        (0.79, -0.13),
        (0.64, 0.04),
        (0.57, 0.19),
        (0.59, 0.39),
        (0.68, 0.64),
        (0.82, 0.86),
        (0.91, 0.967),
        (0.92, 0.986),
        (0.921, 0.994),
        (0.918, 0.999),
        (0.912, 1),
        (0.90, 0.998),
        (0.868, 0.985),
        (0.79, 0.94),
        (0.66, 0.82),
        (0.54, 0.65),
        (0.44, 0.46),
        (0.39, 0.31),
        (0.32, 0.23),
        (0.12, 0.14),
        (0, 0.15),
    )
    p, f, n, uv, distance, path = unwrap(guide, 128)

    def blades(a):
        frequency = spec.ribs * a + phase + 0.57 * np.sin(3 * a) + 0.44 * np.sin(2 * a + phase)
        blade = (0.5 + 0.5 * np.cos(frequency)) ** 1.16
        return blade * (0.82 + 0.11 * np.cos(a + phase) + 0.10 * np.sin(3 * a))

    ring = p[p[:, 2] == 1]
    peak = blades(np.arctan2(ring[:, 1], ring[:, 0])).max()

    def crimp(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        blade = blades(a) / peak
        up = np.maximum(0, t)
        lean = (0.25 if dark else 0.17) * (1 - blade) + 0.066 * np.sin(5 * a + phase)
        scale = radius * (0.945 - lean * up**2 + 0.043 * np.sin(7 * a + t * 1.3))
        z = t - 0.62 * up**1.19 * (1 - blade)
        flick = 0.089 * np.sin(2 * a + phase) * np.maximum(0, z) ** 2
        return np.column_stack(
            (
                (x * np.cos(flick) - y * np.sin(flick)) * scale,
                (x * np.sin(flick) + y * np.cos(flick)) * scale,
                h + z * tip,
            )
        )

    deform(p, n, crimp, 1)
    v, u = np.mgrid[0:160, 0:224]
    a, t = tau * (u + 0.5) / 224, 1 - (v + 0.5) / 160
    edge = distance[np.argmax(path[:, 1])]
    grain = np.random.default_rng(spec.mass_g).standard_normal(a.shape)
    strand = 0.071 * np.cos(45 * a + t * 3.8) + 0.045 * np.sin(79 * a - 6 * t)
    color = (0.91 + 0.17 * blades(a) + strand + 0.077 * grain)[..., None] * np.array(
        (58, 22, 38) if dark else (160, 45, 31)
    )
    mix = pigment(color)
    mix((t > edge - 0.093) * (0.34 + 0.19 * grain), (68, 35, 19) if not dark else (36, 18, 22))
    mix(t > edge, (61, 31, 21) if not dark else (34, 20, 23))
    mix((t > edge) * (0.27 + 0.17 * grain + strand), (155, 98, 64))
    # Fine remnants around the darker base of the dried flower.
    fibers = np.clip(0.46 + 0.42 * np.sin(58 * a + 2 * t) + 0.52 * grain, 0, 1)
    mix((t > 0.862) * fibers, (172, 119, 68))
    mix((t > 0.94) * (0.62 + 0.29 * grain), (68, 40, 24))
    return p - part.center, f, n, uv, (np.uint8(np.clip(color, 0, 255)), None, None)
