"""Whole chestnut mushrooms at two stages of opening."""

import numpy as np

from .fruit_skin import pigment, spots


def profile(spec, part):
    """Retain the cut foot and the cap grip, refine the stem and inrolled edge."""
    radius, h = part.size
    if spec.key == "brown_cap":
        # From cut stem out to the torn ring, then up into the gill cavity.
        guide = (
            (0, 0),
            (31, 0),
            (32, 4),
            (30, 13),
            (28, 21),
            (28.5, 24),
            (32, 27),
            (33.5, 31),
            (32.5, 32),
            (28, 31),
            (26.8, 34),
            (29, 43),
            (32, 49),
            (36, 53.5),
            (42, 54.7),
            (60, 54),
            (78, 48.5),
            (88, 42),
            (91, 39.5),
            (94, 38.4),
            (96, 38.7),
            (98, 40.7),
        )
    else:
        # The pale veil still bridges the stem and cap in a closed button.
        guide = (
            (0, 0),
            (34, 0),
            (35, 4),
            (32, 18),
            (33.5, 26.5),
            (36.5, 29),
            (40, 30.3),
            (44, 30),
            (49, 31.6),
            (60, 32),
            (69, 30.8),
            (76, 31),
            (83, 32.7),
            (91, 37),
            (96, 41),
            (99, 49),
        )
    rows = tuple((r * radius / 100, (z / 100 - 0.5) * h) for r, z in guide)
    return rows + part.profile[part.profile.index(max(part.profile)) :]


def bend(points, spec, size, phase):
    radius, h = size
    x, y, z = points.T
    t, r, a = z / h + 0.5, np.hypot(x, y) / radius, np.arctan2(y, x)
    free = 1 - np.exp(-8 * (1 - r) - 1.36 * np.sin(2 * a) ** 2)
    waves = np.cos(3 * a + phase + t) + 0.48 * np.sin(5 * a - 2 * t)
    skirt = np.exp(-51 * (t - 0.30) ** 2 - 29 * (r - 0.27) ** 2)
    flutes = 0.52 * np.sin(15 * a + phase + 7 * t) + 0.34 * np.sin(23 * a - 1.9 * t)
    scale = 1 - free * (
        0.014 * (1.5 + waves) + 0.014 * (1 + np.sin(2 * a + t)) + 0.029 * skirt * flutes
    )
    # A slightly tilted cap and a stem growing off centre. The undersides
    # of the stems keep their flat cuts at z = 0 in world coordinates.
    lean = radius * (0.079 if spec.key == "brown_cap" else -0.061)
    lean *= (1 - r**4) * np.exp(-26 * (t - 0.092) ** 2 - 7 * r**4)
    roll = 0.029 * np.sin(a + phase + 0.55 * t) + 0.016 * waves + 0.008 * flutes
    z = z + h * free * t * (1 - t) * (roll * r * 4 + 0.042 * skirt * flutes)
    return np.column_stack((x * scale + lean, y * scale - 0.43 * lean, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    open_cap = spec.key == "brown_cap"
    tint[:] = (114, 69, 41) if open_cap else (147, 95, 59)
    across = noise(8, 8, planar=True)
    fine = noise(33, 33, planar=True)
    cap = np.clip(1.48 - 1.56 * r, 0, 1)
    shade += (0.033 * (across - cloud) + 0.014 * (fine - speck)) * cap
    cloud = cloud * (1 - cap) + across * cap
    speck = speck * (1 - cap) + fine * cap
    streak = (noise(124, 12) + 0.27 * noise(196, 37)) * (1 - cap)
    side = 0.22 * r * np.cos(a + phase) + 0.16 * cloud + 0.065 * speck
    mix(0.29 + side + 0.056 * streak, (172, 117, 80) if open_cap else (211, 160, 114))
    mix((1 - z) ** 2 + 0.18 * streak * (1 - z), (220, 188, 152))
    flake = np.clip(0.46 * speck + 0.29 * pore + 0.14 * grain - 0.54, 0, 1)
    mix(0.56 * flake, (241, 218, 188))
    fleck, halo = spots(spec, r, 250, 0.21)
    mix(0.25 * halo + 0.71 * fleck, (81, 51, 30))
    underside = v < v[np.argmax(r[:, 0]), 0]
    step = 0.012 * speck + 0.005 * grain
    fibers = noise(83, 12) + 0.27 * streak
    if open_cap:
        # Alternating full-length and shorter radial gills underneath a
        # ragged pale rim. Keep their narrow spacing at the outer edge.
        edge = 0.939 + step
        lower = underside & (r > 0.351 + step) & (r < edge)
        collar = underside & (r > 0.35) & (z < 0.418 + 0.026 * speck)
        mix(collar, (209, 181, 138))
        phi = 80 * a + 0.40 * streak + 0.54 * cloud + 0.9 * r
        primary = np.clip(0.5 + 0.5 * np.cos(phi), 0, 1) ** 3
        short = np.clip(0.5 - 0.5 * np.cos(phi), 0, 1) ** 3 * np.clip(
            6 * (r - 0.59) + 0.36 * speck, 0, 1
        )
        lines = primary + short
        mix(lower, (64, 32, 26))
        mix(lower * (lines + 0.09 * speck), (147, 91, 68))
        relief += lower * (1.22 * lines + 0.11 * speck)
        stem = underside & (r <= 0.351 + step)
    else:
        lower = underside & (r < 0.73 + 0.034 * cloud + step)
        mix(lower, (216, 194, 156))
        mix(lower * (0.73 + 0.26 * streak + 0.22 * speck), (243, 229, 208))
        seam = np.exp(-760 * (r - 0.432 - step) ** 2) * lower
        mix(0.72 * seam, (146, 107, 78))
        relief -= 0.26 * seam
        stem = underside & (r < 0.388 + step)
    mix(stem, (228, 213, 191))
    mix(stem * (0.18 * fibers + 0.13 * speck + 0.66 * z), (167, 121, 79))
    foot = stem & (z < 0.021 + 0.006 * speck)
    mix(foot, (209, 181, 136) if open_cap else (235, 220, 191))
    mix(foot * (r**3 * 8.6 + 0.12 * grain + 0.16 * fine), (144, 105, 68))
    relief += 0.09 * streak + 0.09 * pore + 0.21 * flake - 0.13 * fleck + 0.15 * fibers * stem
    roughness += 0.11 * flake + 0.054 * pore + 0.074 * lower
    shade += 0.029 * streak + 0.025 * grain + 0.021 * speck - 0.13 * lower * r**6
