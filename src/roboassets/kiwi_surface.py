"""Green and gold kiwifruit with clipped dry ends and different skins."""

import numpy as np

from .fruit_skin import pigment, spots


def bend(points, spec, size, phase):
    """A broader fuzzy green fruit and a narrower, tapered gold fruit."""
    radius, h = size
    x, y, z = points.T
    r, t, a = np.hypot(x, y) / radius, z / h + 0.5, np.arctan2(y, x)
    green = spec.key == "green_kiwi"
    free = 1 - np.exp(-15 * (1 - r) - 1.72 * np.sin(2 * a) ** 2)
    broad = (0.086 if green else 0.042) * np.sin(a + phase) ** 2
    ripple = 0.004 * (1 + np.cos(12 * a + 2 * t + 0.81 * np.cos(3 * a)))
    ridge = 0.012 * (1 + np.sin(3 * a + phase + t))
    scale = 1 - free * (broad + ridge + ripple)
    rise = 0.026 * (1 + np.cos(a + phase)) * (1 - np.maximum(0, np.cos(a)) ** 2)
    z = z - h * t**5 * free * r * rise
    return np.column_stack((x * scale, y * scale, z))


def _hairs(spec, r):
    """Comb short tapered strokes over the skin, wrapping across the UV seam."""
    rows, cols = r.shape
    rng = np.random.default_rng(spec.mass_g)
    count = 23000
    x, y = rng.random((2, count))
    use = rng.random(count) < r[(y * rows).astype(int), 0]
    x, y = x[use] * cols, y[use] * rows
    angle = 0.24 * np.sin(y / 53) + 0.55 * rng.standard_normal(x.shape)
    length = rng.uniform(1.6, 6.4, len(x))
    dx = length * np.sin(angle)
    dy = length * np.cos(angle)
    light = rng.random(x.shape)
    hairs = np.zeros_like(r)
    for t in np.linspace(0, 1, 8):
        px = x + t * dx + 0.26 * np.sin(t * np.pi)
        py = y + t * dy
        i, j = px.astype(int), py.astype(int)
        fade = (0.29 + 0.71 * light) * (1 - 0.56 * t)
        for ox, oy in ((0, 0), (0, 1), (1, 0), (1, 1)):
            strength = fade * (1 - np.abs(px - i - ox)) * (1 - np.abs(py - j - oy))
            np.maximum.at(hairs, (np.clip(j + oy, 0, rows - 1), (i + ox) % cols), strength)
    return hairs


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    green = spec.key == "green_kiwi"
    light = 0.44 + 0.24 * np.sin(a + phase + 1.3 * z) + 0.087 * cloud + 0.11 * speck
    if green:
        tint[:] = (130, 82, 45)
        mix(light, (173, 123, 73))
        hairs = _hairs(spec, r)
        mix(hairs * 0.77, (236, 193, 126))
        relief += 0.48 * hairs + 0.064 * grain + 0.062 * pore
        shade += 0.089 * hairs + 0.027 * grain
        roughness += 0.21 * hairs + 0.067 * speck
    else:
        tint[:] = (143, 98, 52)
        mix(light, (191, 146, 86))
        mix(0.22 * cloud + 0.43 * z**5 + 0.47 * (1 - z) ** 6, (127, 87, 50))
        relief += 0.055 * grain + 0.039 * pore
    dot, halo = spots(spec, r, 5200, 0.215 if green else 0.256)
    mix(0.36 * dot + 0.19 * halo, (72, 39, 18))
    relief -= 0.14 * dot
    roughness += 0.08 * halo
    # The stem end is a pale cork ring with a recessed core. The smaller
    # blossom end shows a few remnants of the dried flower.
    top = v > 0.5
    scale = np.where(top, 0.19 if green else 0.181, 0.104 if green else 0.082)
    radial = (r + 0.005 * speck + 0.004 * grain) / scale
    serrated = radial + np.where(top, 0.024, 0.137) * np.sin(11 * a + phase)
    edge = serrated < 1.08
    mix(edge, (87, 48, 31))
    mix(serrated < 1, (208, 165, 101))
    mix((serrated < 0.81) * (0.84 + 0.22 * grain), (111, 69, 39))
    mix((serrated < 0.59) * (0.51 + 0.26 * pore), (172, 122, 67))
    mix((serrated < 0.4) * (0.79 + 0.32 * pore), (80, 43, 23))
    relief += 0.35 * edge - 0.58 * (serrated < 0.8) + 0.16 * grain * edge
    roughness += 0.12 * edge
