"""Trimmed market roots and the hollowed faces of cut petioles."""

from math import tau

import numpy as np

from .fruit_skin import pigment
from .surface_maps import deform, unwrap

# Radial guides below the main body. The clipped taproot starts just beyond
# the original, flat contact patch and blends gradually into the shoulder.
_BASES = {
    "globe_radish": (
        (0, 0),
        (9, 0),
        (13, 2),
        (18, 5),
        (30, 9.5),
        (52, 16),
        (70, 24),
        (84, 33),
        (94, 43),
        (99, 52),
    ),
    "white_tip": ((0, 0), (13, 0), (17, 2.5), (25, 7), (39, 11.5), (65, 18), (82, 26)),
}


def profile(spec, part):
    radius, height = part.size
    guide = _BASES[spec.key]
    base = tuple((x * radius / 100, (z / 100 - 0.5) * height) for x, z in guide)
    return base + tuple(row for row in part.profile if row[1] > base[-1][1] + 1e-7)


def radish(points, spec, size, phase):
    """A slight bend in the trimmed root. Maintain the flat foot and widest grip ring."""
    radius, height = size
    x, y, z = points.T
    t = z / height + 0.5
    r = np.hypot(x, y) / radius
    a = np.arctan2(y, x)
    free = 1 - np.exp(-6.5 * (1 - r) - 0.84 * np.sin(2 * a) ** 2)
    crease = np.cos(5 * a + phase + t + 0.46 * np.sin(3 * a))
    grooves = spec.depth * (0.5 + 0.5 * crease) ** 2
    scale = 1 - free * (grooves + 0.024 * (1 + np.cos(a + phase + t * 4)))
    root = 0.084 if spec.key == "white_tip" else 0.061
    lean = root * radius * np.exp(-71 * (t - 0.13) ** 2) * np.sin(11 * t) * free
    z = z - height * 0.026 * r * t**5 * free * (1 + crease)
    return np.column_stack((x * scale + lean * np.cos(phase), y * scale + lean * np.sin(phase), z))


def radish_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    white = spec.key == "white_tip"
    tint[:] = (196, 20, 53) if white else (173, 12, 34)
    mix(0.4 + 0.32 * np.sin(a + phase) + 0.12 * cloud + 0.06 * speck, (237, 39, 59))
    band = (0.367 + 0.041 * np.cos(2 * a + phase)) if white else 0.089
    fade = np.clip(0.57 + 13 * (band - z) + 0.47 * cloud + 0.24 * speck + 0.15 * pore, 0, 1)
    mix(fade, (248, 237, 214))
    mix(0.16 * fade * cloud, (221, 175, 103))
    # Fine transverse abrasions and the scars of severed rootlets.
    scratch = noise(17, 127) + 0.66 * speck + 0.15 * grain
    scratch = np.clip(scratch - 1.78 + 0.58 * (1 - z), 0, 1)
    mix(0.53 * scratch, (236, 170, 125))
    rootlet = np.exp(76 * (np.cos(2 * a + 0.09 * cloud + phase) - 1))
    mark = np.clip(0.96 * speck + 0.48 * pore - 0.96, 0, 1) * rootlet * (1 - z)
    mix(mark, (119, 55, 21))
    mix(z**9 * (0.74 + 0.21 * speck), (110, 30, 49))
    cut = (v < 0.5) & (r < (0.13 if white else 0.09))
    mix(cut, (202, 171, 106))
    shade += 0.021 * speck + 0.028 * grain - 0.19 * mark
    relief += 0.056 * pore + 0.078 * scratch - 0.33 * mark
    roughness += 0.15 * scratch + 0.17 * mark + 0.047 * fade


def _petiole(start, angle, width, height, reach, curl):
    """A tapered stalk with an open groove on one side and a pale clipped end."""
    outline = (
        (0, 0),
        (1, 0),
        (1.08, 0.16),
        (0.99, 0.33),
        (0.88, 0.54),
        (0.77, 0.76),
        (0.81, 0.94),
        (0.809, 0.991),
        (0.765, 1),
        (0.64, 0.988),
        (0.33, 0.983),
        (0, 0.98),
    )
    p, f, n, uv, distance, path = unwrap(outline, 32)
    u, v = np.array([np.cos(angle), np.sin(angle)]), np.array([-np.sin(angle), np.cos(angle)])

    def bend(q):
        x, y, t = q.T
        # Vary the cut plane without lifting the outer edges off the shoulder.
        end = (0.18 * x + 0.067 * np.sin(7 * y + angle)) * (width / height)
        level = t + end * t**5
        groove = (0.34 + 0.13 * t) * y**2
        radial = (x * 0.55 - groove) * width + reach * (0.44 * level + 0.56 * level**2)
        sideways = width * (y + curl * np.sin(level * 3.14))
        return np.column_stack((np.outer(radial, u) + np.outer(sideways, v), level * height))

    deform(p, n, bend, 1.0)
    scale = height / p[:, 2].max()
    p[:, 2] *= scale
    n[:, 2] /= scale
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    # Reserve the last sixth of the map for the exposed pith on every stem.
    uv[:, 1] = np.interp(uv[:, 1], (0, distance[np.argmax(path[:, 1])], 1), (0, 0.84, 1))
    return p + start, f, n, uv


def _radish_stalks(spec, phase):
    radius = spec.diameter_mm / 2000
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    for i in range(6 if spec.key == "globe_radish" else 5):
        a = phase + i * 2.4
        d = 0 if i == 0 else (0.151 + 0.017 * np.sin(i * 7)) * radius
        start = (d * np.cos(a), d * np.sin(a), 0.87 * h)
        end = h + tip * (1 if i == 0 else 0.62 + 0.28 * np.cos(i * 4.31 + phase))
        width = (0.108 + 0.021 * np.sin(4 * i + phase)) * radius
        reach = radius * (0.05 if i == 0 else 0.118 + 0.102 * np.sin(i * 2.2))
        yield _petiole(start, a, width, end - start[2], reach, 0.27 * np.sin(a))


def crown(spec, part, phase):
    """Join the cut petioles into the original rigid crown part."""
    pieces = _radish_stalks(spec, phase)
    points, faces, normals, uv = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(p) for p in points[:-1]])
    triangles = np.vstack([f + start for f, start in zip(faces, offsets, strict=True)])
    v, u = np.mgrid[0:96, 0:96]
    t, a = 1 - (v + 0.5) / 96, (u + 0.5) * tau / 96
    vein = 0.12 * np.cos(5 * a + t) + 0.081 * np.cos(17 * a + 0.22 * t)
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.normal(size=a.shape)
    tint = np.broadcast_to(np.array((123, 162, 42), float), (*a.shape, 3)).copy()
    mix = pigment(tint)
    mix(0.85 * (1 - t) ** 3 + 0.24 * np.cos(a), (197, 173, 80))
    mix(t > 0.84, (181, 191, 77))
    mix(t > 0.87, (226, 228, 152))
    color = tint * (0.93 + vein + 0.05 * grain)[..., None]
    return (
        np.vstack(points) - part.center,
        triangles,
        np.vstack(normals),
        np.vstack(uv),
        (np.uint8(np.clip(color, 0, 255)), None, None),
    )
