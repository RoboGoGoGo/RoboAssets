"""Unequal mango cheeks, sun blush, lenticels and the dry stem scar."""

import numpy as np

from .fruit_skin import pigment, spots


def bend(points, spec, size, phase):
    radius, length = size
    x, y, z = points.T
    t = z / length + 0.5
    theta = np.arctan2(y, x)
    rho = np.hypot(x, y) / radius
    # Form a ridge along the edge of the stone. Keep the tip, widest
    # cheek, two finger pads and support ring at their measured positions.
    keel = {"ataulfo": 0.105, "tommy_atkins": 0.065, "keitt": 0.089}[spec.key]
    amplitude = keel * (0.4 + 0.6 * t) * (1 + 0.51 * np.cos(theta - phase))
    side = 1 - amplitude * np.sin(2 * theta) ** 2 * rho
    socket = np.clip(1 - (rho / 0.22) ** 2, 0, 1) ** 2 * (1 - t) ** 10
    rise = 0.017 * socket * (1 + 0.33 * np.cos(6 * theta + phase) * rho)
    lip = 0.028 * rho * (1 + np.sin(theta + phase)) * np.maximum(0, 2 * t - 1) ** 4
    # Pull the blossom end to one side without moving the highest vertex.
    return np.column_stack((x * side, y * side, z + length * (rise - lip)))


def skin(spec, phase, coordinates, fields, maps):
    t, rho, a, _ = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    # Lenticels get denser and more conspicuous on the blushed side. The
    # large colour fields cross the UV seam and each fruit ripens differently.
    sun = 0.5 + 0.5 * np.cos(a + 1.26 - 1.74 * t)
    streak = noise(63, 8)
    blush = 0.68 * sun + 0.32 * (1 - t) + 0.082 * cloud + 0.03 * speck
    if spec.key == "ataulfo":
        mix(0.28 + 0.14 * cloud + 0.31 * sun, (255, 202, 39))
        mix(0.36 * (1 - sun) + 0.049 * streak, (244, 119, 11))
        mix(0.52 * (1 - t) ** 6, (176, 156, 29))
        spot, rim = spots(spec, rho, 1500, 0.28)
        mix(0.59 * spot, (205, 120, 41))
        mix(0.23 * rim, (250, 213, 86))
    elif spec.key == "tommy_atkins":
        band = 0.58 * t + 0.42 * (1 - sun) + 0.049 * cloud + 0.024 * streak
        mix(0.41 * cloud + 0.12 * speck + 0.23, (219, 77, 39))
        mix((blush - 0.62) * 1.6 + 0.06 * cloud, (150, 44, 24))
        mix(3.9 * (band - 0.33), (228, 151, 43))
        mix(3.5 * (band - 0.57), (129, 146, 36))
        mix(2.8 * (band - 0.72), (78, 110, 37))
        spot, rim = spots(spec, rho, 2380, 0.35)
        mix(0.76 * spot, (254, 216, 130))
    else:
        mix(0.16 + 0.25 * cloud - 0.046 * streak, (85, 108, 38))
        mix(np.clip(1.65 * (blush - 0.33), 0, 1), (205, 167, 36))
        mix(0.57 * t**3 + 0.079 * speck, (73, 98, 23))
        spot, rim = spots(spec, rho, 2540, 0.37)
        mix(0.43 * rim, (94, 78, 26))
        mix(0.8 * spot, (225, 191, 100))
    freckles, halo = spots(spec, rho, 85, 0.51)
    mix(freckles * 0.81, (84, 46, 27))
    # Cut stem fibres are at the broad end, the blossom pinhole at the beak.
    scale = np.where(t < 0.5, 7.3, 26.4)
    edge = rho * scale + 0.077 * speck + 0.056 * np.sin(5 * a + phase)
    scar = np.clip(4.2 * (1.13 - edge), 0, 1)
    mix(scar, (91, 64, 26))
    mix((t < 0.5) * np.clip(4.3 * (0.85 - edge) + 0.35 * pore, 0, 1), (165, 125, 59))
    shade += 0.009 * streak + 0.024 * cloud + scar * (0.14 * grain + 0.17 * pore)
    roughness += 0.04 * cloud + 0.095 * rim + 0.13 * halo + 0.33 * scar
    relief += 0.04 * streak + 0.038 * pore + 0.078 * rim - 0.19 * spot + 0.13 * scar * grain
