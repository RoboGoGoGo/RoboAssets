"""Visible whole citrus peel and the ends of the fruit."""

import numpy as np

from .fruit_skin import pigment, spots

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
