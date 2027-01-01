"""Sweet potato shoulders, tapered root tips, growth lines and lateral root scars."""

import numpy as np

from .fruit_skin import pigment, spots


def furrows(spec, t, a, phase):
    # Shallow depressions run lengthwise along a storage root. The scars of
    # lateral roots follow the same curving paths.
    turns = {"covington": 5, "carolina_ruby": 4, "purple_splendor": 6}[spec.key]
    return turns * a + phase + 0.63 * np.sin(9 * t + a) + 0.96 * t


def bend(points, spec, size, phase):
    radius, length = size
    x, y, z = points.T
    theta = np.arctan2(y, x)
    t = z / length + 0.5
    rho = np.hypot(x, y) / radius
    folds = furrows(spec, t, theta, phase)
    ridge = 0.021 * np.sin(folds) - 0.054 * np.exp(8 * (np.cos(folds) - 1))
    lump = 0.023 * np.cos(theta * 3 + 7 * t + phase)
    waves = np.sin(23 * t + 7 * theta) + np.sin(34 * t - 4 * theta)
    pinch = (0.014 if spec.key == "purple_splendor" else 0.009) * waves
    scale = 1 + np.sin(2 * theta) ** 2 * (ridge + lump + pinch) * np.minimum(1, rho * 4)
    return np.column_stack((x * scale, y * scale, z))


def _scars(spec, t, a, folds, rho, phase):
    """Clusters of dry transverse slits, in millimetres, between longer ridges."""
    d = np.full_like(t, np.inf)
    radius = spec.diameter_mm / 2
    x = radius * rho * np.sin(folds) * 0.19
    lift = radius * rho * (1 - np.cos(folds)) * 0.19
    for i in range(11):
        side = 2.4 * i + phase
        where = (i + 0.87 + 0.28 * np.sin(i * 4)) / 12
        off = spec.loft.x_mm * (t - where) + 0.64 * np.sin(2 * a + 5 * i)
        cut = off + 0.19 * x + 0.11 * x * x
        y = 0.14 * x * x + lift * lift + 1.48 * cut * cut
        d = np.minimum(d, y + 3.2 * (1 - np.cos(a - side)))
    return d


def skin(spec, phase, uv, fields, maps):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    folds = furrows(spec, t, a, phase)
    sweep = noise(123, 17)
    cut = _scars(spec, t, a, folds, rho, phase)
    patch = np.exp(-cut / 6.5)
    scar = np.exp(-cut * 0.51)
    groove = np.exp(6 * (np.cos(folds) - 1))
    flash = np.sin(2 * a + phase + 8 * t)
    grit, dust = spots(spec, rho, 710, 0.51, margin=10)
    if spec.key == "purple_splendor":
        mix(0.32 + 0.14 * cloud + 0.11 * flash, (132, 78, 88))
        mix(0.41 - 0.21 * cloud + 0.1 * sweep, (68, 39, 52))
        peel = (208, 155, 125)
        earth = (145, 110, 91)
    elif spec.key == "carolina_ruby":
        mix(0.33 + 0.26 * cloud + 0.11 * speck, (190, 64, 56))
        mix(0.17 - 0.14 * flash + 0.12 * sweep, (112, 61, 43))
        peel = (219, 154, 82)
        earth = (147, 108, 79)
    else:
        mix(0.29 + 0.17 * flash - 0.14 * cloud, (214, 130, 87))
        mix(0.17 + 0.08 * sweep + 0.13 * speck, (142, 81, 52))
        peel = (247, 162, 81)
        earth = (148, 107, 71)
    # Abraded flecks and rough transverse creases interrupt the smooth skin.
    lift = speck + 0.71 * cloud + 0.38 * pore
    crack = noise(41, 211)
    wrinkle = np.exp(-7 * (crack + 0.35 * speck) ** 2)
    gritline = np.clip(0.64 * groove + 0.18 * flash + 0.23 * cloud + 0.19 * sweep, 0, 1)
    mix(0.24 * dust + gritline + 0.25 * lift - 0.1, earth)
    mix(0.16 * pore + 0.33 * grit + np.maximum(0, lift - 1.76) * 0.48, (91, 66, 47))
    # Papery skin sheds in irregular, interrupted bands across the root.
    scrape = noise(23, 64) + 0.28 * cloud + 0.43 * crack + 0.25 * grain
    torn = np.clip((scrape - 1.72) * 3.3, 0, 1)
    mix(0.49 * torn + 0.57 * patch * (1 + 0.39 * pore), peel)
    mix(np.clip((scrape - 1.29) * 3, 0, 1) * (1 - torn) * 0.69, (88, 62, 45))
    relief += -0.37 * torn + 0.17 * grain * patch
    mix(0.22 * wrinkle * gritline + 0.97 * scar, (72, 45, 32))
    # A cut end shows just the dry, fibrous surface.
    tip = np.clip(6 * (0.22 - rho) + 0.17 * speck, 0, 1)
    mix(tip, (98, 68, 46))
    mix(tip * np.clip(1 - 7 * rho + 0.18 * grain, 0, 1), peel)
    shade += 0.037 * speck + 0.023 * sweep - 0.07 * groove + 0.038 * grain
    shade += 0.16 * tip * grain - 0.22 * scar
    relief += 0.07 * grain + 0.07 * crack + 0.07 * sweep + 0.11 * grit
    relief += 0.28 * patch - 0.65 * scar - 0.29 * groove + 0.29 * wrinkle * gritline
    roughness += 0.072 + 0.09 * cloud + 0.13 * gritline + 0.23 * tip
