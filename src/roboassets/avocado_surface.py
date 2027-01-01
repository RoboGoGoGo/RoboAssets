"""Whole avocados, including the small corky scar left by a picked stalk."""

import numpy as np

from .fruit_skin import pigment, spots


def bend(points, spec, size, phase):
    """Taper into an off-axis neck, with a slight tilt and an uneven rind."""
    width, height = size
    x, y, z = points.T
    a = np.arctan2(y, x)
    r = np.hypot(x, y) / width
    t = z / height + 0.5
    hass = spec.key == "hass"
    free = 1 - np.exp(-19 * (1 - r) - 1.5 * np.sin(2 * a) ** 2)
    cheek = 0.019 * (1 + np.cos(a + t * 3 + phase)) + 0.012 * (1 + np.cos(2 * a + t))
    pits = 0.52 * np.cos(24 * a + 2.7 * np.sin(5 * a + 29 * t) - t * 73)
    pits += 0.48 * np.sin(13 * a - np.cos(a + t * 41) + t * 89)
    pebble = (0.011 if hass else 0.004) * (1 + pits)
    scale = 1 - free * (cheek + pebble + 0.009 * (1 + np.sin(a * 3 - 7 * t)))
    neck = np.clip((t - 0.49) / 0.51, 0, 1)
    lean = width * (0.116 if hass else 0.194) * neck**2
    # The small stem scar follows the high shoulder. The tilt leaves the
    # outermost rim of the socket at the nominal top of the whole fruit.
    angle = 2.66 if hass else 0.35
    z = z - width * neck**5 * np.maximum(0, np.cos(a - angle)) * r * 0.25
    return np.column_stack((x * scale + lean * np.cos(angle), y * scale + lean * np.sin(angle), z))


def _pebbles(spec, r):
    """Scatter raised scales in the skin map. Let them meet along narrow grooves."""
    h, w = r.shape
    # Size in mm. The larger domes on the Hass peel have shorter intervening ridges.
    pitch = 2.55 if spec.key == "hass" else 2.08
    nx = round(np.pi * spec.diameter_mm / pitch)
    ny = round(np.pi * (spec.body_mm + spec.diameter_mm) / (4 * pitch))
    rng = np.random.default_rng(spec.mass_g * 117)
    centers = rng.uniform(0.03, 0.97, (ny + 2, nx, 2))
    x = (np.arange(w)[None, :] + 0.5) * nx / w
    y = (np.arange(h)[:, None] + 0.5) * ny / h
    i, j = x.astype(int), y.astype(int)
    best = second = np.full(r.shape, 8.0)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            px, py = np.moveaxis(centers[j + dy + 1, (i + dx) % nx], 2, 0)
            d = ((x - i - dx - px) * np.maximum(0.63, r)) ** 2 + (y - j - dy - py) ** 2
            second = np.minimum(second, np.maximum(d, best))
            best = np.minimum(best, d)
    valley = np.sqrt(second) - np.sqrt(best)
    return (1 - np.exp(-5.4 * valley)) * np.exp(-1.1 * best)


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    color = np.cos(a + phase + z) * 0.19 + noise(6, 5) * 0.13 + 0.063 * cloud
    gravel = _pebbles(spec, r)
    if spec.key == "hass":
        tint[:] = (39, 22, 38)
        mix(0.33 + color + 0.14 * speck, (72, 43, 43))
        mix(np.maximum(0, 0.24 * cloud + 0.09 * speck - 0.17), (74, 77, 32))
        wear = np.clip(0.14 * cloud + 0.21 * speck + 0.14, 0, 0.65)
        relief += 1.22 * gravel * (1 - wear) + 0.29 * speck + 0.16 * pore + 0.084 * grain
        roughness -= 0.15 * gravel + 0.1 * wear
        shade += 0.37 * (gravel - 0.36) + 0.051 * pore
    else:
        tint[:] = (69, 94, 33)
        mix(0.52 + color + 0.08 * speck, (117, 136, 51))
        mix((1 - z) * (0.22 + 0.48 * color + 0.063 * speck), (99, 62, 38))
        relief += 0.35 * gravel + 0.09 * pore + 0.059 * grain
        shade += 0.12 * (gravel - 0.36) + 0.047 * speck
    fleck, ring = spots(spec, r, 6300, 0.33)
    mix((0.33 if spec.key == "hass" else 0.69) * fleck + ring * 0.084, (193, 175, 83))
    # Fine irregular puckering and dry cork around the stalk scar.
    scallops = 1 + 0.07 * np.sin(7 * a + phase) + 0.046 * speck
    upper = v > 0.5
    lip = r < np.where(upper, 0.167, 0.053) * scallops
    cork = r < np.where(upper, 0.101, 0.041) * scallops
    mix(lip, (78, 50, 21))
    mix(cork, (153, 110, 49))
    mix(cork * (0.43 + 0.41 * pore + 0.28 * grain), (218, 175, 111))
    relief += lip * 0.26 - cork * 0.5
    roughness += 0.23 * lip
