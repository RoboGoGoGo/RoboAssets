"""Tuber eyes, stolon scars and the fine reticulation of a russet skin."""

import numpy as np

from .fruit_skin import pigment, spots


def eyes(spec, t, theta, rho, phase):
    """Place buds on a loose spiral, closer together at the rose end."""
    count = {"russet_burbank": 15, "yukon_gold": 10, "red_norland": 8}[spec.key]
    d = np.full_like(theta, np.inf)
    seam = np.full_like(theta, np.inf)
    for i in range(count):
        pos = 0.97 - 0.91 * ((i + 0.29) / count) ** 1.51
        angle = phase + 2.40 * i + 0.21 * np.sin(13 * i)
        depth = 0.90 + 0.29 * np.cos(3.5 * i + phase)
        r = spec.diameter_mm * rho * 0.5
        x = r * np.sin(theta - angle)
        z = r * (1 - np.cos(theta - angle))
        y = (t - pos) * spec.loft.x_mm + 0.37 * x * np.cos(i)
        d = np.minimum(d, (0.68 * x * x + 1.96 * y * y + z * z) / depth**2)
        # Narrow crescent where the dry leaf scar meets the eye.
        edge = y - 0.9 * depth + x * x * 0.105
        seam = np.minimum(seam, (0.21 * x * x + 5.3 * edge * edge + z * z) / depth**2)
    return d, seam


def bend(points, spec, size, phase):
    radius, length = size
    x, y, z = points.T
    theta = np.arctan2(y, x)
    rho = np.hypot(x, y) / radius
    t = z / length + 0.5
    # A few broad, unequal facets flatten or swell between the support and
    # the finger contacts. The eyes and stolon scar indent the actual mesh.
    cheeks = np.cos(3 * theta + phase + 3.1 * t) + 0.57 * np.sin(5 * theta - 8 * t)
    waves = np.cos(7 * theta + 15 * t + phase) + 0.73 * np.cos(5 * theta - 21 * t)
    d, line = eyes(spec, t, theta, rho, phase)
    dip = np.exp(-d / 12) + 0.41 * np.exp(-line / 7)
    scale = 1 + (0.043 * cheeks + 0.011 * waves - 0.051 * dip) * np.sin(2 * theta) ** 2 * rho
    mouth = np.where(t < 0.5, spec.loft.rows[0][1], spec.loft.rows[-1][1]) / 100
    end = np.maximum(0, 1 - (rho / mouth) ** 2) ** 2
    rise = (1.14 * (1 - t) ** 8 - 0.52 * t**8) * end
    return np.column_stack((x * scale, y * scale, z + rise / 1000))


def skin(spec, phase, uv, fields, maps):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    lenticel, halo = spots(spec, rho, 980, 0.38)
    scab, edge = spots(spec, rho, 142, 0.92, margin=17)
    # Keep broader colour fields continuous around the tuber.
    band = np.sin(a + phase - 2.65 * t)
    flecks = noise(102, 75)
    if spec.key == "russet_burbank":
        # The skin has small raised, corky cells over a lighter net.
        net = np.exp(-10 * (noise(83, 61) + 0.24 * grain) ** 2)
        mix(0.24 + 0.16 * cloud + 0.09 * band, (232, 199, 160))
        mix(0.17 + 0.21 * speck + 0.067 * pore, (143, 96, 63))
        mix(0.18 * net, (241, 213, 161))
        mix(0.23 * edge, (147, 101, 66))
        mix(0.65 * scab + 0.13 * np.maximum(0, cloud - 0.83), (95, 63, 39))
        mix(0.34 * lenticel, (118, 75, 46))
        relief += 0.10 * flecks - 0.18 * net + 0.06 * grain
        shade += 0.023 * grain + 0.026 * pore
        bruise = (95, 52, 28)
    elif spec.key == "yukon_gold":
        mix(0.29 + 0.18 * cloud - 0.12 * band, (245, 213, 161))
        mix(0.13 + 0.09 * (flecks + speck), (172, 121, 71))
        mix(0.44 * scab + 0.13 * edge, (122, 68, 45))
        bruise = (134, 68, 51)
    else:
        mix(0.27 + 0.26 * band + 0.17 * speck, (194, 80, 95))
        mix(0.22 + 0.14 * cloud - 0.17 * band, (114, 26, 49))
        mix(edge * (0.15 + 0.08 * pore), (208, 144, 114))
        mix(0.1 + 0.12 * np.maximum(0, cloud), (225, 180, 165))
        bruise = (76, 21, 32)

    mix(halo * 0.21, (250, 204, 144))
    mix(0.44 * lenticel, bruise)
    d, line = eyes(spec, t, a, rho, phase)
    cup = np.exp(-d / 10)
    bud = np.exp(-0.93 * d)
    groove = np.exp(-line)
    mix(cup * (0.36 + 0.15 * speck), bruise)
    mix(0.77 * groove + bud * (1.15 + 0.53 * grain), (70, 38, 27))
    mix(bud * (0.24 - 0.35 * pore), (194, 145, 90))
    relief -= 0.8 * groove + 0.22 * grain * cup
    # Small brown navel at the point where the tuber met the plant.
    edge_r = 8.7 * rho + 0.15 * speck + 0.09 * np.cos(7 * a + phase)
    navel = np.clip(4 * (1.13 - edge_r), 0, 1) * (1 - t) ** 12
    mix(navel, (113, 72, 40))
    mix(navel * np.clip(1.8 - 2.1 * edge_r + 0.41 * grain, 0, 1), (210, 170, 121))
    shade += 0.024 * speck + 0.014 * (grain + flecks) - 0.13 * cup + 0.15 * grain * navel
    relief += 0.071 * pore + 0.031 * grain + 0.14 * halo - 0.19 * lenticel
    relief += 0.21 * scab - 0.72 * cup - 0.52 * bud + 0.23 * navel * grain
    roughness += 0.10 * flecks + 0.16 * edge + 0.2 * navel
