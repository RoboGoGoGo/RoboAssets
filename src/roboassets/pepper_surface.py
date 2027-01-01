"""Bell pepper cheeks, wax, blossom scar and one continuous calyx and cut stem."""

from math import tau

import numpy as np

from .fruit_skin import pigment, smooth, spots
from .surface_maps import deform, unwrap


def _folds(spec, a, t, phase):
    """Furrows are deep between the feet and shallow on the flanks."""
    grip = spec.grip_height_mm / spec.body_mm
    drift = (t - grip) * t
    # A slow twist offsets the scallops of the shoulders from the toes.
    theta = a + drift * (0.36 * np.cos(phase) + 0.2 * np.sin(a + phase))
    theta += 0.084 * np.sin(2 * theta) * np.sin(3 * a + phase + 3 * t)
    valley = np.sin(2 * theta) ** 2
    depth = 0.94 + 0.15 * np.cos(a + phase + t) + 0.11 * np.sin(2 * a - phase)
    if spec.ribs == 3:
        # Two quarters grow into one broad cheek.
        depth *= 1 - (0.5 + 0.5 * np.cos(a + tau / 8)) ** 5
    return depth * valley ** (1.35 + 1.95 * (2 * t - 1) ** 2)


def bend(points, spec, size, phase):
    r, h = size
    x, y, z = points.T
    a, t, rho = np.arctan2(y, x), z / h + 0.5, np.hypot(x, y) / r
    folds = _folds(spec, a, t, phase)
    shoulder = t**4
    grip = spec.grip_height_mm / spec.body_mm
    free = (t - grip) ** 2
    high = (1 + np.sin(3 * a - 2 * t + phase)) * 0.5
    ripples = 1 + np.cos(9 * a + 4 * t) * np.sin(5 * a + t + phase)
    indent = spec.depth * folds * (0.61 + 0.48 * shoulder + 0.82 * (1 - t) ** 4)
    indent += free * (0.12 * high + 0.16 * (1 + np.sin(a + phase)))
    indent += (0.014 if spec.color == "green" else 0.008) * ripples * (1 - rho)
    s = 1 - indent * rho * (2 - rho)
    # Raise only the valleys between the contact pads. The four extremes
    # on the widest ring, including the two finger contacts, stay fixed.
    feet = 0.146 * np.maximum(0, 1 - t / grip) ** 3 * folds
    lobes = np.maximum(0, (t - grip) / (1 - grip)) ** 2 * (0.095 * folds + 0.038 * high)
    z = z + h * rho * (feet - lobes)
    return np.column_stack((x * s, y * s, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    warm, shoulder = {
        "green": ((129, 148, 32), (37, 63, 19)),
        "red": ((253, 54, 12), (122, 8, 16)),
        "orange": ((251, 154, 7), (227, 47, 4)),
        "yellow": ((255, 218, 34), (246, 142, 4)),
    }[spec.color]
    veins = noise(96, 5)
    folds = _folds(spec, a, z, phase)
    mix(0.23 + 0.16 * cloud + 0.035 * veins + 0.14 * np.sin(2 * a - z + phase), warm)
    mix(0.14 * z + folds * 0.38 + 0.088 * speck, shoulder)
    mix(z**5 * np.clip(1 - r * 2.5, 0, 1) * (1 + 0.3 * speck), (135, 123, 39))
    shade -= 0.17 * folds * (0.44 + (2 * z - 1) ** 2)
    shade += 0.008 * veins - 0.009 * grain
    small, halo = spots(spec, r, 170, 0.36)
    mix(0.42 * small, (227, 169, 81))
    # Short corky seam at the blossom end, surrounded by a lighter margin.
    u, w = r * np.cos(a + phase), r * np.sin(a + phase)
    scar = np.hypot(14 * u, 38 * w + 0.45 * np.sin(35 * u)) + 0.14 * grain
    end = v < 0.24
    mix(end * np.clip(1.9 - scar, 0, 1), (200, 126, 51))
    mix(end * np.clip(2.5 * (1 - scar), 0, 1), (81, 48, 21))
    roughness += 0.068 * cloud + 0.035 * veins + 0.16 * halo + 0.41 * (end & (scar < 1.4))
    relief += 0.031 * veins + 0.018 * pore - 0.073 * small


# Azimuth and total bend in radians. A clipped stem can turn past horizontal.
_STEM = {
    "red_bell": (3.5, 1.72),
    "green_bell": (0.34, 1.88),
    "yellow_bell": (-0.48, 1.24),
    "orange_bell": (3.05, 1.64),
}


def crown(spec, part, phase):
    height = part.size[1]
    turn, sweep = _STEM[spec.key]
    # Work in millimetres along the centreline. The bell flares outward into
    # the recessed shoulder. Its rolled edge extends into small uneven points.
    socket = spec.body_mm * {"red": 0.86, "green": 0.83, "yellow": 0.89, "orange": 0.87}[spec.color]
    rise = spec.size_mm[2] - socket
    start = 8
    arc = (rise - start - 3.65) / np.sin(min(sweep, tau / 4))
    length = start + arc * sweep
    profile = [
        (0, -3),
        (6, -3),
        (10, -1),
        (13, 2),
        (14, 4.4),
        (13, 4.8),
        (10.4, 4.3),
        (8, 4.9),
        (6, 6.4),
        (5.4, 8),
        (4.3, length * 0.54),
        (3.7, length - 3),
        (3.8, length - 0.6),
        (3.6, length),
        (2.8, length),
        (2.5, length - 0.25),
        (0, length - 0.25),
    ]
    points, faces, normals, uv, distance, path = unwrap(smooth(profile), 48)

    def bend(p):
        x, y, h = p.T
        a = np.arctan2(y, x)
        rho = np.hypot(x, y)
        cap = (rho / 14) ** 3
        leaf = (0.5 + 0.5 * np.cos(6 * a + phase + 0.37 * np.sin(3 * a))) ** 2
        veins = np.sin(5 * a + 0.9 * h / length + phase)
        width = 1 + 0.046 * veins + cap * (0.20 * leaf - 0.088)
        x, y = x * width, y * width
        h = h + cap * (2.35 * leaf + 0.88 * np.cos(3 * a + phase))
        angle = np.maximum(0, (h - start) / arc)
        reach = arc * (1 - np.cos(angle)) + x * np.cos(angle)
        z = np.minimum(h, start) + (arc - x) * np.sin(angle)
        y = y + 1.1 * np.sin(angle * 2)
        c, s = np.cos(turn), np.sin(turn)
        return np.column_stack((c * reach - s * y, s * reach + c * y, z))

    deform(points, normals, bend, 14)
    # Preserve the exact declared height at the outermost point of the cut.
    points[:, 2] += height * 500 - points[:, 2].max()
    points *= 0.001

    j, i = np.mgrid[0:192, 0:192]
    u, v = (i + 0.5) / 192, 1 - (j + 0.5) / 192
    angle = tau * u
    r = np.interp(v, distance, path[:, 0])
    h = np.interp(v, distance, path[:, 1])
    grain = np.random.default_rng(spec.mass_g).standard_normal(v.shape)
    veins = np.sin(5 * angle + 0.9 * h / length + phase)
    fine = np.sin(33 * angle + 2.4 * np.sin(2 * angle) + 0.31 * h)
    shade = 0.93 + 0.16 * veins + 0.063 * fine + 0.055 * grain
    base = (73, 103, 18) if spec.color == "green" else (96, 132, 34)
    rgb = shade[..., None] * base
    cut = (h > length - 0.37) & (r < 3.58)
    rgb[cut] = (0.92 + 0.14 * grain[cut, None]) * [188, 164, 84]
    return points, faces, normals, uv, (np.uint8(np.clip(rgb, 0, 255)), None, None)
