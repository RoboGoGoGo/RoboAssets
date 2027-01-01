"""Three whole broccoli heads, including the cut stalk, branches and leaves."""

import numpy as np

from .brassica_surface import foliage, head, shoots
from .fruit_skin import pigment

# Separate plans for the irregular branches, nested semi-dome and tall dome.
# Each entry gives bearing (degrees), distance from stem, height and radius (mm).
# fmt: off
_HEADS = {
    "calabrese": (
        (0, 4, 121, 25),
        (16, 24, 117, 22), (77, 27, 113, 24), (148, 28, 118, 20),
        (211, 26, 118, 22), (285, 24, 113, 23),
        (6, 51, 94, 21), (39, 46, 104, 23), (86, 49, 91, 22),
        (119, 54, 97, 20), (161, 45, 105, 24), (200, 53, 99, 19),
        (235, 49, 89, 23), (274, 47, 107, 21), (313, 51, 90, 25),
        (342, 46, 100, 20),
    ),
    "green_magic": (
        (0, 5, 103, 26), (45, 27, 102, 22), (103, 23, 105, 23),
        (167, 25, 104, 21), (222, 27, 99, 26), (290, 22, 104, 21),
        (358, 42, 86, 24), (42, 45, 84, 20), (84, 42, 88, 23),
        (127, 43, 84, 23), (174, 44, 90, 22), (216, 43, 82, 20),
        (261, 41, 87, 25), (304, 45, 84, 21), (335, 43, 89, 18)
    ),
    "purple_magic": (
        (8, 4, 122, 26),
        (19, 22, 118, 24), (68, 27, 112, 27), (132, 23, 116, 25),
        (196, 26, 119, 23), (254, 29, 114, 21), (319, 25, 115, 24),
        (3, 49, 94, 26), (42, 49, 92, 25), (78, 49, 97, 21),
        (109, 49, 93, 21), (151, 46, 98, 26), (195, 50, 95, 24),
        (232, 49, 95, 23), (272, 49, 90, 27), (309, 47, 94, 26),
        (351, 43, 109, 21)
    ),
}
# fmt: on


def stem_color(spec):
    return (150, 91, 128) if spec.key == "purple_magic" else (147, 178, 79)


def leaf_color(spec):
    return (71, 86, 99) if spec.key == "purple_magic" else (54, 97, 53)


def stalk(spec):
    r, h = spec.diameter_mm / 2000, spec.body_mm / 1000
    return tuple(
        (r * radius, h * (t - 0.5))
        for radius, t in (
            (0, 0),
            (0.82, 0),
            (0.94, 0),
            (0.99, 0.012),
            (1, 0.08),
            (1, 0.16),
            (1, 0.25),
            (1.02, 0.29),
            (1.17, 0.355),
            (1.3, 0.405),
            (1.19, 0.46),
            (0.91, 0.54),
            (0.65, 0.68),
            (0, 0.72),
        )
    )


def bend(points, spec, size, phase):
    x, y, z = points.T
    a, t = np.arctan2(y, x), z / size[1] + 0.5
    ribs = 0.5 + 0.5 * np.sin(8 * a + phase + 5 * t)
    scale = 1 - np.sin(2 * a) ** 2 * (0.04 + 0.088 * ribs)
    run = np.maximum(t - 0.24, 0)
    scale += 0.19 * run * np.sin(5 * a + 3 * t + phase)
    return np.column_stack((x * scale * spec.loft.x_mm / spec.loft.width(spec), y * scale, z))


def skin(spec, phase, coords, fields, maps):
    t, rho, a, _ = coords
    cloud, _, _, grain, noise = fields
    tint, shade, roughness, relief = maps
    ribs = np.cos(8 * a + phase + t * 3.6)
    fiber = noise(126, 6)
    cut = np.clip(1 - t * 60, 0, 1)
    mix = pigment(tint)
    mix(0.21 * cloud + 0.25 * np.sin(a * 3 + phase), (199, 203, 140))
    for i, level in enumerate((0.11, 0.238, 0.34, 0.42, 0.48, 0.51)):
        angle = phase + 2.4 * i
        d = 2 * (1 - np.cos(a - angle)) / 0.35**2 + ((t - level) / 0.057) ** 2 + 0.09 * grain
        ridge = np.exp(-8 * (d - 0.86) ** 2)
        mix(np.clip(3.5 * (1 - d), 0, 1), (205, 211, 145))
        mix(0.52 * ridge, (96, 111, 53))
        relief += 0.74 * ridge
    mix(cut, (217, 221, 169))
    mix(cut * np.clip((rho - 0.70) * 5, 0, 1), stem_color(spec))
    relief += 0.095 * fiber + 0.3 * ribs + cut * 0.13 * grain
    shade += (1 - cut) * (0.08 * ribs + 0.033 * fiber)
    shade -= 0.17 * t**2
    roughness -= cut * 0.2


# Bearing, lower attachment height, reach, tip height, blade half-width.
_LEAVES = {
    "calabrese": (
        (-23, 46, 69, 92, 16),
        (49, 54, 69, 116, 16),
        (119, 49, 68, 95, 11),
        (170, 55, 68, 109, 16),
        (262, 46, 62, 94, 13),
    ),
    "green_magic": ((-53, 42, 66, 91, 12), (156, 43, 64, 92, 14), (28, 42, 45, 68, 7)),
    "purple_magic": (
        (-112, 45, 71, 90, 16),
        (-36, 47, 75, 109, 20),
        (20, 49, 73, 102, 15),
        (132, 52, 75, 102, 20),
        (211, 50, 71, 93, 15),
    ),
}


def sprays(spec, part, phase):
    return shoots(_HEADS[spec.key], spec, part, phase)


def florets(spec, part, phase, coarse=False):
    return head(_HEADS[spec.key], spec, phase, coarse)


def leaves(spec, part, phase):
    return foliage(_LEAVES[spec.key], spec, part, phase)
