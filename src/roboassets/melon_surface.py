"""Two types of small cantaloupe with netted and finely stippled rinds."""

from itertools import product

import numpy as np

from .fruit_skin import pigment, spots


def _rib(spec, phase, a, t):
    lobe = (
        spec.ribs * a
        + phase
        + 0.39 * np.cos(3 * a + phase - 2 * t)
        + 0.17 * np.sin(5 * a + 0.93 * t)
    )
    return (0.5 + 0.5 * np.cos(lobe)) ** 4


def bend(points, spec, size, phase):
    radius, h = size
    x, y, z = points.T
    t, r, a = z / h + 0.5, np.hypot(x, y) / radius, np.arctan2(y, x)
    free = 1 - np.exp(-15 * (1 - r) - 1.27 * np.sin(2 * a) ** 2)
    rib = _rib(spec, phase, a, t)
    cheek = 0.012 * (1 + np.sin(2 * a + phase + t)) + 0.006 * (1 + np.cos(3 * a - t))
    fullness = 0.014 * (1 + np.sin(a + phase - 1.66 * t))
    scale = 1 - free * (cheek + fullness + spec.depth * rib * (0.51 + t**4 + 0.67 * (1 - t) ** 4))
    z = z - h * t**5 * free * r * (1 - np.maximum(0, np.cos(a)) ** 4) * (
        0.036 * rib + 0.016 * (1 + np.sin(a + phase))
    )
    return np.column_stack((x * scale, y * scale, z))


def _cork(spec, r, a, z, fields):
    """Distance to cell boundaries in the rind, continuous across the seam.

    Jitter the growing cells in 3D to avoid a grid at the poles. Two
    competing patches form a pale cork ridge where they meet.
    """
    cloud, speck, pore, grain, noise = fields
    radius = spec.diameter_mm / 2
    rng = np.random.default_rng(spec.mass_g)
    xx, yy = r * radius * np.cos(a), r * radius * np.sin(a)
    zz = (z - 0.5) * spec.body_mm
    # Distances in mm. Stretch cells a little along the stem axis and
    # perturb the boundaries at two smaller scales before measuring.
    x = (xx + 0.54 * noise(65, 32) + 0.24 * grain) / 5.1
    y = (yy + 0.53 * noise(69, 35) + 0.28 * pore) / 5.1
    height = (zz + 0.6 * noise(68, 40) + 0.22 * noise(167, 87)) / 6.8
    space = rng.uniform(0.05, 0.95, size=(32, 32, 32, 3))
    i, j, k = (np.floor(v).astype(np.int32) for v in (x, y, height))
    fx, fy, fz = x - i, y - j, height - k
    first = second = np.full_like(x, np.inf)
    for u, v, w in product((-1, 0, 1), repeat=3):
        px, py, pz = np.moveaxis(space[(i + u) % 32, (j + v) % 32, (k + w) % 32], -1, 0)
        sq = (fx - u - px) ** 2 + (fy - v - py) ** 2 + (fz - w - pz) ** 2
        second = np.minimum(second, np.maximum(sq, first))
        first = np.minimum(first, sq)
    edge = np.sqrt(second) - np.sqrt(first)
    thickness = 0.132 + 0.021 * speck + 0.017 * pore
    return np.clip(0.49 + 6.1 * (thickness - edge), 0, 1)


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    rib = _rib(spec, phase, a, z)
    netted = spec.key == "netted_melon"
    if netted:
        cork = _cork(spec, r, a, z, fields)
        tint[:] = (191, 155, 82)
        mix(0.33 + 0.23 * cloud + 0.12 * speck + 0.19 * rib, (151, 138, 78))
        mix(0.13 * speck + 0.16 * grain + 0.25, (220, 185, 108))
        mix(cork, (232, 202, 147))
        mix(cork * (0.16 * grain + 0.21 * pore), (184, 154, 111))
        relief += 0.96 * cork + 0.13 * pore + 0.11 * grain
        shade += 0.063 * grain + 0.022 * cork - 0.06 * rib
        roughness += 0.13 * cork
    else:
        tint[:] = (212, 115, 16)
        mix(0.32 + 0.16 * cloud + 0.14 * np.sin(a + phase) + 0.08 * speck, (248, 196, 63))
        patch = 0.54 * cloud + 0.55 * speck + 0.15 * pore
        mix(0.47 * rib + 0.093 * pore, (213, 203, 128))
        mix(z**6 * (0.67 + 0.34 * patch) + 0.25 * patch - 0.11, (113, 134, 65))
        dot, halo = spots(spec, r, 5200, 0.49)
        mix(0.42 * dot + 0.26 * halo, (245, 216, 157))
        spot, mottle = spots(spec, r, 105, 1.31)
        mix(mottle * (0.68 + 0.47 * pore), (105, 116, 43))
        mix(spot * (0.43 + 0.36 * speck + 0.44 * grain), (76, 62, 21))
        mix((0.41 * pore + 0.16 * grain - 0.73), (135, 94, 34))
        relief += 0.11 * pore + 0.046 * grain + 0.072 * speck - 0.39 * rib - 0.32 * spot
        shade += 0.048 * grain + 0.044 * speck - 0.043 * rib
        roughness += 0.091 * mottle + 0.096 * halo

    # Ragged slip scar at the stem, a much smaller blossom scar below.
    end = np.where(v > 0.5, 0.132 if netted else 0.103, 0.049)
    border = r / end + 0.04 * speck + 0.039 * grain
    mix(border < 1.12, (221, 198, 119))
    mix(border < 0.92, (112, 119, 46))
    mix((border < 0.81) * (0.44 + 0.29 * pore + 0.31 * grain), (196, 153, 85))
    mix(border < 0.39, (124, 91, 38))
    relief += 0.33 * (border < 1.16) - 0.64 * (border < 0.94) + 0.23 * grain * (border < 0.88)
