"""Smooth and wrinkled passion fruit with distinct shape and peel relief."""

import numpy as np

from .fruit_skin import cell_gap, pigment, spots


def _folds(spec, x, y, z):
    """A winding network of shallow creases common to the mesh and maps."""
    # Work in millimetres to match the visual frequency on the physical fruit.
    project = spec.diameter_mm / (2 * np.sqrt(x * x + y * y + z * z))
    x, y, z = x * project, y * project, z * project
    u = x + 1.09 * np.sin(0.37 * z + 0.15 * y) + 0.45 * np.cos(0.71 * y)
    v = y + 0.93 * np.cos(0.37 * x - 0.26 * z) + 0.32 * np.sin(0.67 * z)
    w = z + 1.32 * np.sin(0.24 * y - 0.29 * x) + 0.31 * np.cos(0.43 * x)
    gap = cell_gap(spec, u / 7.9, v / 8.6, w / 10.1)
    width = 0.249 + 0.058 * np.cos(0.31 * x + 0.21 * z)
    weight = 0.72 + 0.16 * np.sin(0.24 * y + 0.21 * z) + 0.14 * np.cos(0.39 * x - 0.17 * y)
    return weight * np.exp(-((gap / width) ** 2))


def bend(points, spec, size, phase):
    width, h = size
    x, y, z = points.T
    t, r, a = z / h + 0.5, np.hypot(x, y) / width, np.arctan2(y, x)
    free = 1 - np.exp(-12 * (1 - r) - 1.36 * np.sin(2 * a) ** 2)
    lobe = 0.5 + 0.5 * np.sin(3 * a + phase + 3 * t)
    uneven = 0.014 * (1 + np.sin(2 * a + 1.9 * t)) + 0.008 * lobe
    scale = 1 - free * uneven
    if spec.key == "ripe_passion":
        folds = _folds(spec, x * 1000, y * 1000, z * 1000)
        scale -= 0.071 * folds * free + 0.026 * free * lobe
        z = z * (1 - 0.089 * folds * free * 4 * t * (1 - t))
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    wrinkled = spec.key == "ripe_passion"
    tint[:] = (75, 31, 49) if wrinkled else (48, 32, 37)
    light = 0.33 + 0.25 * np.sin(a + phase - z) + 0.082 * cloud + 0.076 * speck
    mix(light, (130, 65, 83) if wrinkled else (87, 49, 55))
    mix(0.12 * cloud + 0.21 * z**7 + 0.064 * grain, (122, 102, 84))
    if wrinkled:
        radius = spec.diameter_mm / 2
        folds = _folds(
            spec, r * radius * np.cos(a), r * radius * np.sin(a), (z - 0.5) * spec.body_mm
        )
        mix(folds * 0.71, (48, 19, 30))
        relief -= folds * 0.56
        roughness += 0.086 * folds - 0.132
        shade -= 0.13 * folds
    dot, halo = spots(spec, r, 3250, 0.21)
    mix(0.47 * dot + 0.17 * halo, (224, 175, 128))
    mix(0.19 * pore - 0.14, (211, 158, 117))
    border = r + 0.007 * pore + 0.011 * speck
    point = np.where(v > 0.5, 0.083, 0.034)
    mix(border < point * 1.29, (64, 38, 30))
    mix(border < point, (155, 110, 54))
    mix((border < point * 0.67) * (0.73 + 0.24 * grain), (218, 169, 92))
    shade += 0.025 * speck + 0.017 * grain
    relief += 0.047 * grain + 0.068 * pore + 0.065 * dot
    roughness += 0.042 * halo + 0.16 * (border < point)
