"""Whole dark and green figs, with bent stalks and a closed, puckered eye."""

from math import tau

import numpy as np

from .fruit_skin import pigment, spots
from .surface_maps import deform, unwrap


def _ribs(spec, a, t, phase):
    ridge = spec.ribs * a + phase + 0.58 * np.cos(3 * a + phase) + 1.5 * t
    return (0.5 + 0.5 * np.cos(ridge)) ** 3


def _offset(spec, t):
    dark = spec.key == "mission_fig"
    curve = np.clip((t - 0.59) / 0.41, 0, 1)
    amount = (0.079 if dark else -0.057) * curve**2
    return amount + (0.046 if dark else -0.057) * np.sin(np.pi * curve) ** 2


def bend(points, spec, size, phase):
    """Unequal cheeks taper into a slightly leaning neck."""
    radius, h = size
    x, y, z = points.T
    r, t, a = np.hypot(x, y) / radius, z / h + 0.5, np.arctan2(y, x)
    free = 1 - np.exp(-11 * (1 - r) - 1.34 * np.sin(2 * a) ** 2)
    crease = _ribs(spec, a, t, phase)
    cheek = 0.013 * (1 + np.cos(3 * a + phase + 2 * t)) + 0.024 * (1 + np.sin(2 * a + t))
    # Pronounced ridges around the shoulder, nearly flat over the base.
    scale = 1 - free * (cheek + spec.depth * (0.54 + 0.78 * t) * crease)
    lean = radius * _offset(spec, t)
    z = z - h * t**4 * free * r * (0.039 * crease + 0.032 * (1 + np.sin(a - 2 * t)))
    return np.column_stack((x * scale + lean, y * scale + 0.28 * lean, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    dark = spec.key == "mission_fig"
    rib = _ribs(spec, a, z, phase)
    veins = noise(90, 9) + 0.49 * noise(178, 16)
    side = 0.46 + 0.21 * np.cos(a + phase - 2 * z) + 0.097 * cloud + 0.081 * veins
    if dark:
        tint[:] = (33, 17, 36)
        mix(side, (85, 46, 67))
        bloom = 0.49 + 0.15 * cloud + 0.11 * speck + 0.09 * pore + 0.057 * grain
        mix(bloom, (65, 79, 108))
        mix(0.24 * rib + 0.056 * veins, (96, 49, 66))
    else:
        tint[:] = (126, 146, 53)
        mix(side, (209, 203, 96))
        mix(0.13 * rib + 0.11 * veins + 0.072 * cloud, (216, 207, 126))
        mix(0.43 * (1 - z) ** 4, (228, 208, 119))
    neck = np.clip(6.7 * z - 5.23 + 0.13 * veins + 0.09 * speck, 0, 1)
    mix(neck, (120, 144, 43) if dark else (99, 133, 31))
    dot, halo = spots(spec, r, 1980, 0.19)
    mix(0.46 * dot + 0.17 * halo, (229, 208, 151))
    crease = np.clip(0.76 * veins + 0.21 * grain + 0.42 * speck - 1.29, 0, 1)
    mix(crease * 0.57, (189, 133, 76))
    relief += 0.082 * veins + 0.066 * pore + 0.075 * dot - 0.19 * crease
    roughness += 0.071 + 0.073 * speck + 0.054 * halo + 0.16 * crease
    shade += 0.022 * veins + 0.029 * speck - 0.05 * rib
    border = r + 0.012 * speck + 0.009 * grain + 0.014 * np.sin(9 * a + phase)
    eye = (v < 0.5) & (border < 0.136)
    mix(eye, (132, 49, 57))
    mix(eye * (0.42 + 0.27 * grain + 0.23 * pore), (227, 141, 98))
    mix((v < 0.5) & (border < 0.068), (73, 28, 30))
    relief += 0.33 * eye


def crown(spec, part, phase):
    """Continue the curve of the neck into a short clipped stem."""
    radius = spec.diameter_mm / 2000
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    guide = (
        (0, 0),
        (1, 0),
        (0.98, 0.27),
        (0.81, 0.42),
        (0.71, 0.51),
        (0.69, 0.63),
        (0.61, 0.77),
        (0.56, 0.90),
        (0.55, 0.96),
        (0.50, 0.995),
        (0.39, 1),
        (0.22, 0.973),
        (0, 0.968),
    )
    p, f, n, uv, distance, path = unwrap(guide, 44)
    base = 0.949 * h
    shift = _offset(spec, 1)

    def curve(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        width = radius * 0.149 * (0.944 + 0.065 * np.sin(6 * a + phase + 2 * t))
        lean = shift * radius * (1 + 0.72 * t**2)
        end = 0.043 * t**5 * (x + 0.22 * np.sin(5 * a) * np.hypot(x, y))
        return np.column_stack(
            (x * width + lean, y * width + 0.28 * lean, base + (t + end) * (h + tip - base))
        )

    deform(p, n, curve, 1)
    p[:, 2] += h + tip - p[:, 2].max()
    v, u = np.mgrid[0:96, 0:64]
    a, t = (u + 0.5) * tau / 64, 1 - (v + 0.5) / 96
    grain = np.random.default_rng(spec.mass_g).standard_normal(t.shape)
    tint = (0.93 + 0.11 * np.sin(13 * a + 3 * t) + 0.077 * grain)[..., None] * (130, 148, 50)
    mix = pigment(tint)
    mix((1 - t) ** 2 * 0.77 + 0.08 * grain, (151, 136, 68))
    edge = distance[np.argmax(path[:, 1])]
    mix(t > edge - 0.053, (153, 127, 58))
    mix((t > edge) * (0.87 + 0.14 * grain), (222, 208, 136))
    return p - part.center, f, n, uv, (np.uint8(np.clip(tint, 0, 255)), None, None)
