"""Greenhouse ribs, field cucumber bumps, blossom stripes and clipped stems."""

import numpy as np

from .fruit_skin import pigment, spots


def ridges(spec, a, t, phase):
    count = {"telegraph": 10, "marketmore_76": 5, "picolino": 7}[spec.key]
    wave = count * a + 0.4 * np.cos(3 * a + phase + 5 * t) + 0.39 * np.sin(14 * t + phase)
    return np.cos(wave), np.sin(wave)


def bumps(spec, t, a, rho, phase):
    # A broken row of bumps down each side of the garden slicer. Work in
    # cells which wrap at the UV seam. Mark the pale tips on the maps.
    around = 11
    along = 18
    u = around * a / (2 * np.pi)
    v = t * along
    i = np.floor(u) % around
    j = np.floor(v)
    seed = phase + i * 97.7 + 56.1 * j + 26.1 * i * j
    dx = (
        (u - np.floor(u) - 0.5 + 0.21 * np.cos(seed))
        * np.pi
        * spec.diameter_mm
        / around
        * np.maximum(rho, 0.55)
    )
    dy = (v - j - 0.5 + 0.2 * np.sin(3 * seed)) * spec.loft.x_mm / along
    strength = (0.6 + 0.4 * np.cos(7.1 * seed)) * np.minimum(1, 2 * rho)
    return strength * np.exp(-(dx * dx + dy * dy) / 3.1)


def bend(points, spec, size, phase):
    radius, length = size
    x, y, z = points.T
    a = np.arctan2(y, x)
    t = z / length + 0.5
    rho = np.hypot(x, y) / radius
    ridge, _ = ridges(spec, a, t, phase)
    if spec.key == "marketmore_76":
        stripe = 0.018 * ridge + 0.045 * bumps(spec, t, a, rho, phase)
    elif spec.key == "picolino":
        stripe = 0.024 * ridge + 0.009 * np.sin(3 * a + 21 * t)
    else:
        stripe = 0.027 * ridge - 0.029 * np.exp(6 * (-ridge - 1))
    irregular = 0.009 * np.sin(15 * a + 32 * t + phase)
    scale = 1 + np.sin(2 * a) ** 2 * (stripe + irregular) * rho
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, uv, fields, maps):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    ridge, flank = ridges(spec, a, t, phase)
    streak = noise(121, 11)
    grainline = noise(49, 154)
    bands = ridge * 0.14 + cloud * 0.10 + streak * 0.079 + 0.09 * np.cos(3 * a - 2 * t + phase)
    mix(0.28 + 0.32 * t - bands, (20, 74, 31))
    if spec.key == "marketmore_76":
        bump = bumps(spec, t, a, rho, phase)
        mix(0.35 + 0.13 * cloud + 0.14 * ridge + 0.08 * grainline, (94, 139, 44))
        mix(0.65 * bump + 0.16 * np.sqrt(bump), (27, 76, 15))
        mix(np.maximum(0, (bump - 0.55) * 1.52), (234, 216, 149))
        shade += 0.06 * bump + 0.037 * cloud
        roughness += 0.069
        relief += 0.69 * bump
        stripe = np.clip(0.82 - 1.7 * t + 0.82 * ridge, 0, 1) * np.exp((ridge - 1) * 2.1)
    elif spec.key == "picolino":
        mix(0.15 + 0.15 * speck + bands * 0.27, (86, 131, 51))
        stripe = np.clip(0.98 - 3.6 * t + 0.32 * ridge, 0, 1)
    else:
        mix(0.12 + 0.077 * cloud + 0.035 * ridge, (68, 121, 66))
        stripe = np.clip(0.85 - 3.2 * t + 0.51 * ridge, 0, 1)
        relief += 0.13 * grainline
    mix(stripe * (0.31 + 0.10 * streak + 0.09 * flank), (179, 191, 83))
    pores, halo = spots(spec, rho, 1580, 0.29, margin=7)
    mix(0.39 * pores, (195, 198, 108))
    # Dry blossom point and the short, rough cut peduncle.
    spot = (t < 0.5) * np.clip(5 * (1 - 7.6 * rho) + 0.34 * speck, 0, 1)
    mix(spot, (90, 66, 31))
    mix(spot * np.clip(1 - 13 * rho + 0.31 * pore, 0, 1), (217, 180, 93))
    stem = np.clip((t - 0.960) * 34 + 0.12 * streak, 0, 1)
    mix(stem, (87, 124, 36))
    tip = np.clip(1.85 - 6.9 * rho + 0.17 * speck, 0, 1) * (t > 0.9)
    mix(tip, (159, 152, 65))
    shade += 0.027 * ridge + 0.023 * streak + 0.018 * grainline + 0.18 * grain * (spot + tip)
    relief += (
        0.11 * streak + 0.062 * pore + 0.38 * pores - 0.23 * halo + 0.11 * grain * (spot + tip)
    )
    roughness += 0.067 * streak + 0.05 * cloud + 0.43 * (spot + tip)
