"""Along the arc of individual bananas, from the blossom to the cut stalk."""

import numpy as np

from .fruit_skin import pigment, spots


def ridges(a, t, phase):
    return 5 * a + 0.46 * np.sin(a + phase) + 0.91 * t + phase


def bend(points, spec, size, phase):
    x, y, z = points.T
    radius, length = size
    t = z / length + 0.5
    rho = np.hypot(x, y) / radius
    a = np.arctan2(y, x)
    # Five gently twisted ridges with flattened facets between them.
    ridge = ridges(a, t, phase)
    depth = {"yellow_banana": 0.135, "baby_banana": 0.092, "red_banana": 0.071}[spec.key]
    gap = (np.cos(ridge) - 0.43) * depth
    shape = np.sin(2 * a) ** 2
    rib = np.cos(9 * a + phase) + 0.54 * np.cos(15 * a - 7 * t)
    scale = 1 + shape * (gap * rho + np.clip((t - 0.85) * 8, 0, 1) * 0.035 * rib)
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, uv, fields, maps):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    fibre = noise(136, 9)
    streak = noise(82, 4)
    ridge = ridges(a, t, phase)
    rib = np.clip(0.5 + 0.5 * np.cos(ridge), 0, 1)
    edge = np.exp(19 * (rib - 1))
    sun = np.sin(a + phase + 1.7 * t)
    freckles, halo = spots(spec, rho, 156 if spec.key == "baby_banana" else 121, 0.56, margin=13)
    if spec.key == "red_banana":
        mix(0.19 + 0.19 * sun + 0.22 * cloud + 0.07 * streak, (176, 98, 62))
        mix(0.33 + 0.26 * cloud + 0.09 * rib, (84, 45, 38))
        mix(0.17 + 0.078 * fibre - 0.14 * sun, (213, 137, 99))
        mix(np.clip(1.02 - 3.37 * t + 0.059 * streak, 0, 1), (113, 108, 52))
        base = (84, 86, 46)
    elif spec.key == "baby_banana":
        mix(0.17 + 0.15 * cloud - 0.13 * sun, (229, 173, 44))
        mix(0.46 - 0.14 * cloud + 0.14 * rib, (254, 225, 137))
        mix(0.76 * halo + 0.12 * speck, (156, 93, 26))
        base = (153, 151, 40)
    else:
        mix(0.5 + 0.14 * sun - 0.15 * cloud, (255, 213, 46))
        mix(0.45 * rib + 0.17 * speck + 0.17 * sun, (245, 160, 20))
        mix(0.93 * t**9 + 0.06 * fibre, (154, 162, 47))
        base = (143, 147, 39)

    # Fine lengthwise fibres, freckles and short bruises high on the ribs.
    rub = np.clip(0.66 * streak + 0.32 * cloud + 0.21 * speck - 0.72, 0, 1)
    mix(0.65 * rub * edge + 0.63 * halo, (116, 68, 20))
    mix(0.97 * freckles + edge * rub**2, (74, 42, 21))
    shade += 0.018 * fibre + 0.034 * streak - 0.049 * edge
    relief += 0.05 * streak + 0.073 * fibre + 0.17 * edge - 0.19 * freckles
    # The withered flower cap is shorter and darker than the cut stem.
    flower = np.clip(1.86 - t * 61 + 0.12 * speck + 0.11 * streak, 0, 1)
    stem = np.clip(1.66 - 2.27 * rho + 0.09 * streak, 0, 1) * (t > 0.76)
    mix(stem, base)
    mix(stem * (0.26 * cloud + 0.18 * fibre + 0.18), (101, 68, 28))
    cut = np.clip(63 * (t - 0.968) + 0.27 * cloud + 0.21 * streak, 0, 1)
    mix(flower + cut, (70, 45, 30))
    mix(flower * (0.34 * speck + 0.4 * grain + 0.29), (166, 119, 66))
    mix(cut * np.clip(1.26 - 2.31 * rho + 0.28 * pore, 0, 1), (184, 137, 83))
    shade += 0.082 * stem * fibre + (flower + cut) * (0.14 * pore + 0.19 * grain)
    relief += 0.36 * stem * fibre + 0.27 * (flower + cut) * grain
    roughness += 0.063 + 0.081 * cloud + 0.22 * stem + 0.33 * (flower + cut) + 0.09 * freckles
