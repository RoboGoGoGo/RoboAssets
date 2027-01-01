"""Whole winter squash with shallow lobes and dry fluted stems."""

from math import tau

import numpy as np

from .fruit_skin import pigment, spots
from .surface_maps import deform, unwrap


def _lobes(spec, a, t, phase):
    angle = spec.ribs * a + phase + 1.2 * t + 0.41 * np.cos(3 * a - 1.7 * t)
    return (0.5 + 0.5 * np.cos(angle)) ** 2


def bend(points, spec, size, phase):
    """A full seed cavity, off-centre waist and a tighter stem end."""
    radius, h = size
    x, y, z = points.T
    r, t = np.hypot(x, y) / radius, z / h + 0.5
    a = np.arctan2(y, x)
    free = 1 - np.exp(-12 * (1 - r) - 1.23 * np.sin(2 * a) ** 2)
    groove = _lobes(spec, a, t, phase)
    top = t**7
    thin = spec.depth * (0.58 + 1.9 * top + 0.73 * (1 - t) ** 5) * groove
    uneven = 0.009 * (1 + np.cos(3 * a + 2.4 * t + phase)) + 0.012 * np.sin(a - t) ** 2
    scale = 1 - free * (thin + uneven)
    # The squat Honeynut retains a fuller waist above the seed cavity.
    honey = spec.key == "honeynut"
    waist = np.exp(-53 * (t - 0.575) ** 2) * (1 - r**12)
    scale += (0.122 if honey else 0.038) * waist
    drift = radius * (-0.042 if honey else 0.094) * waist
    z = z - top * h * r * free * (0.024 * groove + 0.013 * (1 + np.sin(a + phase)))
    return np.column_stack((x * scale + drift, y * scale - 0.34 * drift, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    honey = spec.key == "honeynut"
    stripe = noise(105, 6) + 0.33 * noise(189, 17)
    broad = noise(38, 4)
    groove = _lobes(spec, a, z, phase)
    side = 0.47 + 0.21 * np.sin(a + phase - 2 * z) + 0.15 * cloud + 0.08 * broad + 0.04 * stripe
    tint[:] = (178, 90, 33) if honey else (219, 154, 100)
    mix(side, (230, 149, 62) if honey else (238, 185, 127))
    mix(0.43 * (1 - z) ** 5 + 0.045 * speck, (235, 183, 118))
    if honey:
        # Patches of green linger between the warm bands as the squash ripens.
        green = 0.255 + 0.28 * np.sin(a + phase + 0.84 * z) + 0.27 * groove
        green += 0.139 * stripe + 0.202 * broad + 0.13 * cloud + 0.043 * pore
        green += z**5 * (0.48 + 0.36 * broad)
        mix(green, (62, 84, 48))
        mix(green * (0.42 + 0.19 * cloud + 0.067 * stripe), (114, 125, 98))
        mix(np.clip(0.23 * broad + 0.15 * stripe - 0.17, 0, 1), (219, 167, 100))
    else:
        mix(0.11 * groove + 0.046 * stripe + 0.062 * speck, (238, 198, 151))
        mix(z**6 * (0.18 * broad + 0.23 * groove), (109, 116, 63))
    dot, halo = spots(spec, r, 1900, 0.36 if honey else 0.42)
    mix(0.32 * halo + 0.25 * dot, (250, 225, 170))
    # Tiny cork scuffs interrupt the axial grain.
    cork = np.clip(0.63 * speck + 0.52 * pore + 0.23 * grain - 1.54, 0, 1)
    mix(cork, (133, 81, 32))
    top = v > 0.5
    patch = r + 0.016 * speck + 0.007 * grain
    cut = ~top & (patch < 0.121)
    rim = ~top & (patch < 0.145)
    neck = top & (patch < 0.245 + 0.08 * groove)
    mix(neck, (109, 117, 54) if honey else (147, 130, 72))
    mix(neck * (0.28 + 0.14 * stripe), (75, 65, 35))
    mix(rim, (163, 112, 60))
    mix(cut, (186, 143, 93))
    mix(cut * (0.47 * grain + 0.47 * speck + 0.17), (104, 76, 48))
    shade += 0.015 * stripe + 0.019 * speck - 0.028 * groove
    if not honey:
        shade -= 0.027 * cloud + 0.021 * speck + 0.013 * stripe
        roughness -= 0.068
    roughness += 0.13 * cork + 0.071 * halo + 0.11 * rim
    relief += (
        0.063 * stripe + 0.041 * pore + 0.19 * cork - 0.105 * dot + 0.18 * rim + 0.12 * cut * grain
    )


def crown(spec, part, phase):
    """Five flared ridges run from the shoulder to a torn, fibrous cut."""
    radius, _ = part.size
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    origin = h * 0.956
    length = h + tip - origin
    outline = (
        (0, 0),
        (0.94, 0),
        (1, 0.21),
        (0.95, 0.37),
        (0.75, 0.49),
        (0.62, 0.64),
        (0.55, 0.83),
        (0.59, 0.96),
        (0.53, 1),
        (0.42, 0.992),
        (0.27, 0.969),
        (0, 0.962),
    )
    p, f, n, uv, _, _ = unwrap(outline, 64)

    def flute(a, t):
        return 0.5 + 0.5 * np.cos(5 * a + phase + 0.76 * t + 0.39 * np.sin(2 * a))

    def shape(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        width = radius * (0.625 + 0.335 * flute(a, t) + 0.031 * np.cos(13 * a - t))
        drift = radius * t**2 * (0.29 if spec.key == "honeynut" else -0.18)
        end = 0.059 * (x + 0.41 * np.sin(4 * a) * np.hypot(x, y))
        return np.column_stack(
            (x * width + drift, y * width + 0.23 * drift, (t + end * t**6) * length)
        )

    deform(p, n, shape, 1)
    p[:, 2] += h + tip - p[:, 2].max()
    v, u = np.mgrid[0:128, 0:128]
    t, a = 1 - (v + 0.5) / 128, (u + 0.5) * tau / 128
    rng = np.random.default_rng(spec.mass_g)
    fleck = rng.standard_normal(v.shape)
    fibers = 0.098 * np.cos(37 * a + 1.7 * t) + 0.13 * fleck
    ribs = flute(a, t)
    tint = np.broadcast_to(np.array((95, 80, 46), float), (*t.shape, 3)).copy()
    if spec.key == "honeynut":
        tint[:] = (54, 74, 34)
    mix = pigment(tint)
    mix(0.23 + 0.74 * ribs + fibers, (183, 162, 97) if spec.key == "butternut" else (148, 149, 74))
    cut = uv[np.argmax(p[:, 2]), 1]
    mix(t > cut, (183, 146, 89))
    mix(t > 0.91, (137, 108, 68))
    tint *= (0.93 + fibers + 0.061 * ribs)[..., None]
    return p - part.center, f, n, uv, (np.uint8(np.clip(tint, 0, 255)), None, None)
