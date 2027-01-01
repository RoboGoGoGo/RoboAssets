"""Visible whole citrus peel and the ends of the fruit."""

from math import tau

import numpy as np

from .fruit_skin import pigment, spots
from .surface_maps import deform, unwrap

# Radial guides from the upper cheek to the style scar. Keep the physical
# meridian through the maximum diameter. Distances are percent of radius and height.
_TIPS = {
    "eureka": ((83, 76), (66, 85), (48, 91), (31, 95), (23, 96.5), (14, 98.8), (7, 99.7), (0, 100)),
    "lisbon": (
        (83, 74),
        (66, 83),
        (51, 87),
        (33, 90.5),
        (23, 93.5),
        (17, 96.5),
        (11, 99),
        (4, 100),
        (0, 99.8),
    ),
    "meyer": ((82, 78), (68, 86), (50, 93), (31, 97), (14, 99.5), (7, 100), (0, 99.5)),
    "key_lime": ((84, 77), (68, 86), (48, 93), (27, 97), (14, 98.2), (6, 100), (0, 99.5)),
    "persian": (
        (87, 75),
        (66, 86),
        (48, 92),
        (24, 96.2),
        (16, 96.9),
        (9, 99.5),
        (4, 100),
        (0, 99.7),
    ),
    "orchard_lime": ((88, 74), (72, 85), (53, 92), (33, 96.6), (15, 99.4), (8, 100), (0, 99.5)),
}

_LEAN = {
    "eureka": 0.072,
    "lisbon": 0.132,
    "meyer": 0.042,
    "key_lime": 0.035,
    "persian": 0.093,
    "orchard_lime": 0.062,
}


def profile(spec, part):
    """Replace the cylindrical end with a continuous rounded or tapered tip."""
    r, h = part.size
    tip = _TIPS[spec.key]
    keep = tuple(p for p in part.profile if p[1] / h + 0.5 < tip[0][1] / 100 - 1e-7)
    if spec.key == "orchard_lime":
        # The smaller Tahiti fruit is fuller on its tree-facing side.
        keep = (
            keep[:2]
            + ((r * 0.46, -h * 0.45), (r * 0.66, -h * 0.393), (r * 0.84, -h * 0.292))
            + keep[5:]
        )
    return keep + tuple((r * x / 100, h * (z / 100 - 0.5)) for x, z in tip)


def bend(points, spec, size, phase):
    """A slightly asymmetric cheek and a blossom end off the stem axis."""
    x, y, z = points.T
    width, height = size
    a = np.arctan2(y, x)
    t = z / height + 0.5
    r = np.hypot(x, y) / width
    free = 1 - np.exp(-13 * (1 - r) - 0.66 * np.sin(2 * a) ** 2)
    tilt = _LEAN[spec.key]
    lean = width * tilt * np.maximum(0, (t - 0.63) / 0.37) ** 2
    cheek = 0.012 * (1 + np.cos(a - phase + 3 * t))
    crease = 0.016 * (1 + np.sin(5 * a + 1.2 * np.sin(a) + 1.3 * t))
    # The rind is less regular at the stem end. Limit the detail to broad
    # changes in silhouette. Fine pores are represented by the normal map.
    scale = 1 - free * (
        cheek + (t**3 + (1 - t) ** 4) * crease + 0.006 * (1 + np.cos(3 * a + phase))
    )
    return np.column_stack((x * scale + lean * np.cos(phase), y * scale + lean * np.sin(phase), z))


def skin(spec, phase, coordinates, fields, maps):
    """Small oil glands, fine scratches, wax and dry stem button."""
    z, r, a, v = coordinates
    light = 0.5 + 0.5 * np.cos(a + phase + 0.92 * z)
    tips = (1 - z) ** 5 + 0.23 * z**6
    if spec.food == "lime":
        _lime(spec, light, tips, r, fields, maps)
    else:
        _lemon(spec, light, tips, r, fields, maps)
    _ends(phase, a, r, v, fields, maps)


def _lime(spec, light, tips, rho, fields, maps):
    """Ripening on one cheek, with oil pits and small scuffs at peel scale."""
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    if spec.key == "key_lime":
        tint[:] = (150, 173, 27)
        mix(0.34 + 0.50 * light + 0.15 * cloud + 0.045 * speck, (222, 206, 27))
        mix(0.41 * tips + 0.13 * speck, (95, 140, 17))
    elif spec.key == "persian":
        tint[:] = (37, 105, 19)
        mix(0.21 + 0.31 * light + 0.076 * cloud + 0.034 * speck, (107, 153, 16))
        mix(0.15 * tips + 0.089 * cloud + 0.05 * speck, (170, 176, 35))
    else:
        tint[:] = (69, 124, 23)
        mix(0.08 + 0.56 * light**2 + 0.13 * cloud + 0.041 * speck, (157, 184, 24))
        mix(0.5 * tips + 0.08 * cloud, (56, 97, 21))
    glands, ring = spots(spec, rho, 7200, 0.235)
    mix(0.26 * ring, (204, 200, 54))
    mix((0.32 if spec.key == "key_lime" else 0.60) * glands, (68, 85, 11))
    pitting = 0.6 if spec.key == "key_lime" else 0.92
    relief += pitting * (0.085 * pore + 0.18 * ring - 0.66 * glands + 0.021 * grain)
    shade += 0.011 * pore - 0.05 * glands + 0.024 * speck
    roughness += 0.077 * glands - 0.037 * np.clip(speck, -1, 1)
    scuff = np.clip(noise(45, 23) + 0.56 * speck - 2, 0, 1) * (0.31 + 0.73 * ring)
    mix(scuff, (141, 94, 31))
    roughness += scuff * 0.11


def _lemon(spec, light, tips, r, fields, maps):
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    meyer = spec.key == "meyer"
    if meyer:
        tint[:] = (248, 145, 11)
        mix(0.10 + 0.47 * light + 0.12 * cloud, (252, 178, 17))
        roughness *= 0.93
    else:
        tint[:] = (244, 198, 38) if spec.key == "eureka" else (247, 208, 43)
        mix(0.26 * light + 0.084 * cloud + 0.060 * speck, (252, 166, 19))
        mix(0.46 * tips + 0.08 * cloud + 0.039 * speck, (176, 183, 29))
    glands, halo = spots(spec, r, 10800, 0.26 if meyer else 0.31)
    size = 0.52 if meyer else 1.0
    mix(0.31 * halo, (250, 224, 93))
    mix(0.45 * glands, (192, 129, 22))
    relief += size * (0.11 * pore + 0.21 * halo - 0.71 * glands + 0.032 * grain)
    shade += size * (0.022 * pore - 0.076 * glands + 0.028 * speck)
    roughness += 0.098 * glands + 0.065 * np.clip(speck, -1, 1)
    # Small cork abrasions cluster around some oil glands.
    fleck = np.clip(noise(50, 31) + 0.58 * cloud - 2.2, 0, 1) * (halo + 0.22 * grain)
    mix(fleck, (116, 65, 22))


def _ends(phase, a, r, v, fields, maps):
    """Attached calyx at the lower end, tiny dry point at the opposite end."""
    _, speck, pore, grain, _ = fields
    tint, _, roughness, relief = maps
    mix = pigment(tint)
    top = v > 0.5
    petals = np.maximum(0, np.cos(5 * a + 0.27 * speck + phase)) ** 2
    button = (~top) & (r < (0.104 + 0.031 * petals) * (1 + 0.038 * speck))
    mix(button, (96, 113, 25))
    mix(button * (0.49 * petals + 0.14 * pore), (152, 147, 45))
    scar = r < np.where(top, 0.027, 0.047) * (1 + 0.11 * speck)
    mix(scar, (128, 84, 38))
    mix(scar * (0.15 * pore + 0.24 * grain + 0.51), (207, 166, 92))
    relief += 0.37 * button - 0.18 * scar
    roughness += 0.15 * button + 0.13 * scar


def _creases(spec, phase, a, t):
    return (
        0.5
        + 0.5
        * np.cos(spec.ribs * a + phase + 1.2 * t + 0.7 * np.sin(4 * a) + 0.36 * np.cos(5 * a + t))
    ) ** 4


def orange(points, spec, size, phase):
    """Very shallow sutures at the button and a slightly unequal cheek."""
    radius, h = size
    x, y, z = points.T
    t, r, a = z / h + 0.5, np.hypot(x, y) / radius, np.arctan2(y, x)
    free = 1 - np.exp(-9 * (1 - r) - 1.55 * np.sin(2 * a) ** 2)
    seam = _creases(spec, phase, a, t)
    dent = (0.51 + t**3 + (1 - t) ** 5) * spec.depth * seam
    cheek = 0.014 * (1 + np.sin(a + phase - 2 * t)) + 0.006 * (1 + np.cos(3 * a + 0.52 * t))
    scale = 1 - free * (dent + cheek)
    z = z - h * t**6 * r * free * (0.011 * seam + 0.008 * (1 + np.cos(a - phase)))
    return np.column_stack((x * scale, y * scale, z))


def _peel(spec, phase, coordinates, fields, maps, *, count, radius, depth):
    """Dimpled oil glands, occasional dry scuffs and the blossom scar."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    pit, ring = spots(spec, r, count, radius)
    mix(0.33 * ring, (255, 210, 83))
    mix(0.38 * pit, (170, 91, 10))
    crease = _creases(spec, phase, a, z)
    relief += depth * (0.08 * pore + 0.23 * ring - 0.85 * pit + 0.033 * grain)
    shade += 0.021 * speck - 0.017 * cloud - 0.069 * pit - 0.051 * crease * z**5
    roughness += 0.079 * pit - 0.033 * ring + 0.015 * pore
    scuff = np.clip(0.62 * noise(54, 31) + 0.29 * speck + 0.16 * pore - 1.35, 0, 1)
    mix(0.81 * scuff, (121, 76, 23))
    roughness += 0.17 * scuff
    top = v > 0.5
    d = r * (1 + 0.094 * speck + 0.098 * pore)
    scar = (~top) & (d < 0.046)
    rim = (~top) & (d < 0.078)
    mix(rim * (0.48 + 0.19 * grain), (189, 110, 14))
    mix(scar, (112, 65, 24))
    mix(scar * (0.39 + 0.21 * pore + 0.16 * grain), (214, 146, 68))
    relief += 0.15 * rim - 0.37 * scar
    roughness += 0.15 * scar


def orange_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    valencia = spec.key == "valencia"
    tint[:] = (230, 92, 4) if valencia else (239, 108, 6)
    light = 0.49 + 0.18 * np.cos(a + phase + 0.52 * z) + 0.071 * cloud + 0.039 * speck
    mix(light, (249, 130, 7) if valencia else (249, 147, 12))
    roughness += 0.105
    shade -= 0.012 * cloud + 0.019 * speck
    shoulder = z**10 * (0.21 + 0.15 * np.sin(3 * a + phase) + 0.13 * cloud + 0.079 * speck)
    mix(shoulder, (132, 156, 23) if valencia else (191, 154, 17))
    _peel(
        spec,
        phase,
        coordinates,
        fields,
        maps,
        count=12200,
        radius=0.314 if valencia else 0.27,
        depth=0.91 if valencia else 0.81,
    )


def button(spec, part, phase):
    """A small five-lobed calyx and the clipped stalk set into its centre."""
    radius = part.size[0] * 0.84
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    outline = (
        (0, -3.1),
        (0.29, -2.9),
        (0.57, -1.62),
        (0.87, -0.76),
        (1, -0.12),
        (0.96, 0.14),
        (0.7, 0.31),
        (0.49, 0.34),
        (0.36, 0.29),
        (0.33, 0.42),
        (0.30, 0.82),
        (0.28, 1),
        (0.23, 0.97),
        (0.13, 0.91),
        (0, 0.94),
    )
    p, f, n, uv, dist, path = unwrap(outline, 80)

    def ridges(a):
        return (0.5 + 0.5 * np.sin(5 * a + phase + 0.49 * np.sin(2 * a))) ** 2

    def lobes(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        r = np.hypot(x, y)
        # Short curved sepals turn outward at different lengths while
        # the narrower central stalk keeps an almost circular section.
        blade = 0.67 + 0.26 * ridges(a) + 0.058 * np.cos(3 * a + phase)
        extent = np.clip(1.86 * (r - 0.31), 0, 1)
        scale = radius * ((1 - extent) * (0.927 + 0.042 * np.cos(6 * a)) + extent * blade)
        z = t + 0.195 * extent * np.sin(7 * a + phase)
        return np.column_stack((x * scale, y * scale, h + z * tip))

    deform(p, n, lobes, 1)
    uv[:, 1] = np.interp(uv[:, 1], (0, dist[np.argmax(path[:, 1])], 1), (0, 0.81, 1))
    v, u = np.mgrid[0:96, 0:160]
    a, t = (u + 0.5) * tau / 160, 1 - (v + 0.5) / 96
    fibers = 0.061 * np.sin(19 * a + 4 * t)
    grain = np.random.default_rng(spec.mass_g).standard_normal(t.shape)
    tone = 0.83 + 0.24 * ridges(a) + fibers + 0.085 * grain
    color = tone[..., None] * part.finish.rgb
    mix = pigment(color)
    mix(0.26 * grain + 0.21 * ridges(a), (147, 129, 45))
    mix(t > 0.815, (122, 79, 32))
    mix((t > 0.847) * (0.8 + 0.21 * grain), (201, 167, 97))
    return p - part.center, f, n, uv, (np.uint8(np.clip(color, 0, 255)), None, None)


def satsuma(points, spec, size, phase):
    """A loose flattened rind puckering around the button and style scar."""
    radius, h = size
    x, y, z = points.T
    a, r, t = np.arctan2(y, x), np.hypot(x, y) / radius, z / h + 0.5
    free = 1 - np.exp(-12 * (1 - r) - 1.32 * np.sin(2 * a) ** 2)
    upper = _creases(spec, phase, a, t)
    lower = _creases(spec, phase + 0.93, a, 1 - t)
    pleat = (
        0.27 * np.cos(3 * a + phase - 2 * t) + 0.50 * np.sin(a + 3 * t) + 0.18 * np.sin(7 * a + t)
    )
    folds = upper * (0.21 + 0.76 * t**4) + lower * (1 - t) ** 4
    scale = 1 - free * (spec.depth * folds + 0.024 * (1 + pleat))
    bunch = (0.034 if spec.key == "ueno" else 0.024) * (0.89 + 0.32 * np.sin(5 * a + t))
    z = z - h * r * free * t**6 * (bunch * upper + 0.027 * (1 + pleat))
    # Pull the underside into the dimple while keeping the support ring.
    z += h * r * free * t * (1 - t) ** 7 * (0.25 * lower + 0.16 * (1 - pleat))
    return np.column_stack((x * scale, y * scale, z))


def satsuma_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    early = spec.key == "ueno"
    glow = 0.41 + 0.23 * np.cos(a + phase + 1.1 * z) + 0.11 * cloud + 0.037 * speck
    tint[:] = (238, 109, 8) if early else (225, 76, 3)
    mix(glow, (254, 153, 13) if early else (251, 129, 6))
    # The earlier fruit retains yellow-green patches by the stem.
    if early:
        fade = (z**6 + 0.31 * (1 - z) ** 6) * (
            0.42 + 0.35 * np.sin(a + phase) + 0.16 * cloud + 0.11 * speck
        )
        mix(fade, (158, 163, 23))
    else:
        mix(z**9 * (0.55 + 0.23 * cloud), (229, 152, 11))
    groove = _creases(spec, phase, a, z)
    wrinkle = (0.42 * noise(58, 8) + 0.15 * pore - 0.23) * z**5
    mix(0.21 * groove * z**7 + 0.17 * wrinkle, (186, 102, 9))
    relief -= 0.42 * wrinkle + 0.10 * groove * z**3
    roughness += 0.14 + 0.11 * wrinkle
    _peel(
        spec,
        phase,
        coordinates,
        fields,
        maps,
        count=9650,
        radius=0.31 if early else 0.34,
        depth=0.95,
    )


def grapefruit(points, spec, size, phase):
    """The Marsh has a flattened top, the pale fruit a slightly higher cheek."""
    radius, h = size
    x, y, z = points.T
    r, a, t = np.hypot(x, y) / radius, np.arctan2(y, x), z / h + 0.5
    free = 1 - np.exp(-12 * (1 - r) - 0.94 * np.sin(2 * a) ** 2)
    groove = _creases(spec, phase, a, t)
    ripple = 0.5 + 0.5 * np.sin(3 * a + phase + 1.2 * t)
    side = 0.5 + 0.5 * np.cos(2 * a - 3.7 * t + phase)
    lean = np.cos(a + phase + 0.85 * t)
    slope = 0.021 if spec.key == "marsh" else 0.039
    scale = 1 - free * (
        0.014 * ripple + 0.016 * side + 0.013 * (1 + lean) + spec.depth * groove * t**4
    )
    z = z - h * t**4 * free * r * (0.014 * groove + slope * (1 + lean))
    return np.column_stack((x * scale, y * scale, z))


def grapefruit_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    yellow = spec.key == "marsh"
    side = 0.5 + 0.5 * np.cos(a + phase + 1.8 * z)
    tint[:] = (232, 177, 47) if yellow else (235, 156, 69)
    mix(
        0.27 + 0.44 * side + 0.14 * cloud + 0.078 * speck,
        (251, 211, 78) if yellow else (248, 203, 145),
    )
    if yellow:
        mix((z**6 + 0.13) * (0.41 + 0.22 * cloud + 0.16 * pore), (157, 168, 49))
    else:
        mix(0.31 * (1 - side) ** 3 + 0.085 * cloud, (234, 123, 69))
    _peel(
        spec,
        phase,
        coordinates,
        fields,
        maps,
        count=14900,
        radius=0.324 if yellow else 0.363,
        depth=0.77,
    )
    specks, stain = spots(spec, r, 1700 if yellow else 2350, 0.46)
    rusty = np.clip(0.5 * noise(19, 14) + 0.35 * speck + 0.36, 0, 1)
    mix(rusty * (0.16 * stain + 0.35 * specks), (131, 73, 19))
    mix(0.19 * noise(65, 52, planar=True) - 0.13, (248, 225, 172))
    shade -= 0.008 * cloud + 0.021 * speck
    relief += 0.075 * stain + 0.062 * specks
    roughness += 0.05 + 0.07 * stain
