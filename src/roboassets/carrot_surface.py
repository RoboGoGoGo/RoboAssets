"""Carrot tapers, shallow transverse ridges and cut leaf bases."""

import numpy as np

from .fruit_skin import pigment, spots


def _folds(spec, phase, t, a):
    # Curved transverse root scars share positions on the mesh and all maps.
    length = t * spec.loft.x_mm
    warp = 1.67 * np.sin(a * 3 + phase + t * 12) + 0.71 * np.cos(7 * a + t * 4)
    trace = (length + warp) * 0.56 + 1.71 * np.sin(t * 26) + 0.91 * np.sin(52 * t + phase)
    return np.cos(trace), np.sin(trace + 3.9 * np.cos(a + phase) - 4 * t)


def bend(points, spec, size, phase):
    radius, length = size
    x, y, z = points.T
    a = np.arctan2(y, x)
    t = z / length + 0.5
    rho = np.hypot(x, y) / radius
    fold, _ = _folds(spec, phase, t, a)
    crest = np.cos(5 * a + phase + 1.1 * t) + 0.51 * np.cos(8 * a - 3 * t)
    trough = np.exp((fold - 1) * 5)
    taper = np.minimum(rho * 3, 1)
    scale = 1 + taper * np.sin(2 * a) ** 2 * (0.026 * crest - 0.024 * trough)
    # A short cut crown distinguishes the broad end from the fine root tip.
    stub = np.clip(1 - (1 - t) * 180, 0, 1)
    scale += stub * np.cos(a * 7 + phase) * rho * 0.46
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, uv, fields, maps):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    fold, side = _folds(spec, phase, t, a)
    arc = np.clip((side - 0.30) * 1.38 + 0.39 * speck, 0, 1)
    furrow = np.exp(14 * (fold - 1)) * arc
    streak = noise(142, 10)
    cross = noise(20, 227)
    grit, halo = spots(spec, rho, 332, 0.34, margin=9)
    if spec.key == "cosmic_purple":
        mix(0.32 + 0.26 * cloud + 0.14 * streak, (134, 41, 84))
        mix(t**4 * 0.88 + 0.22 * speck, (50, 31, 50))
        mix(np.clip(6.3 * (0.17 - t) + 0.095 * streak, 0, 1), (226, 125, 76))
        flesh, high, low = (242, 137, 51), (204, 135, 146), (58, 28, 32)
    else:
        mix(0.26 + 0.11 * cloud - 0.14 * streak, (249, 116, 24))
        mix(0.21 + 0.17 * speck + 0.08 * streak, (208, 63, 14))
        flesh, high, low = (247, 144, 62), (255, 197, 131), (135, 62, 22)
        if spec.key == "royal_chantenay":
            mix(0.27 * cloud + 0.13 * np.sin(2 * a + 5 * t), (241, 147, 68))
        mix(0.67 * np.clip((t - 0.9) * 9 + 0.064 * streak, 0, 1), (206, 153, 37))
    # Dry paler slits with soil on the lower side. Vary their length and
    # spacing independently of the gradual growth ridges.
    mix(halo * 0.23 + 0.68 * grit, low)
    lines = np.clip(0.75 * cross + 0.31 * speck - 0.74, 0, 1)
    mix(0.49 * furrow + 0.47 * lines, high)
    mix(0.26 * furrow * np.maximum(0, -cross), low)
    shade += 0.023 * streak + 0.032 * cross + 0.014 * pore
    relief += 0.089 * streak + 0.077 * cross - 0.29 * furrow - 0.14 * lines
    relief -= 0.19 * grit
    # The severed leaf bases surround a dry, pale core.
    shoulder = np.clip((t - 0.98) * 52 + 0.05 * pore, 0, 1)
    collar = np.clip((0.46 - rho) * 7 + 0.08 * speck, 0, 1) * shoulder
    mix(0.47 * shoulder, flesh)
    mix(collar, (93, 93, 41))
    cut = np.clip((0.214 - rho) * 22 + 0.13 * streak, 0, 1) * shoulder
    vein = 0.3 * np.cos(a * 8 + phase + 1.3 * rho) + 0.15 * speck
    mix(cut, (58, 77, 27))
    mix(cut * (0.55 + vein), (157, 171, 61))
    mix(np.clip((0.14 - rho) * 22, 0, 1) * shoulder, (207, 187, 113))
    shade -= 0.11 * collar
    roughness += 0.095 + 0.07 * streak + 0.13 * lines + 0.14 * cut
    relief += 0.28 * vein * cut + 0.27 * grain * collar
