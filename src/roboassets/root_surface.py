"""Trimmed market roots and the hollowed faces of cut petioles."""

from math import tau

import numpy as np

from .fruit_shape import profile as meridian
from .fruit_skin import pigment
from .surface_maps import deform, unwrap

# Radial guides below the main body. The clipped taproot starts just beyond
# the original, flat contact patch and blends gradually into the shoulder.
_BASES = {
    "red_beet": ((0, 0), (10, 0), (13, 2.6), (20, 6.8), (33, 11.6), (55, 18.1), (71, 24.4)),
    "gold_beet": ((0, 0), (14, 0), (17, 2.7), (27, 5.4), (47, 9.2), (66, 15), (81, 23)),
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


def beet(points, spec, size, phase):
    """A slightly skewed storage root under the bunch of cut leaves."""
    radius, height = size
    x, y, z = points.T
    t = z / height + 0.5
    r, a = np.hypot(x, y) / radius, np.arctan2(y, x)
    free = 1 - np.exp(-7.6 * (1 - r) - 0.95 * np.sin(2 * a) ** 2)
    furrow = 0.5 + 0.5 * np.cos(spec.ribs * a + phase - 2.4 * t + 0.65 * np.sin(3 * a - t))
    dent = 0.5 + 0.5 * np.cos(2 * a + phase - 3 * t)
    scale = 1 - free * (
        spec.depth * furrow**2 * (0.64 + t**2)
        + 0.025 * dent
        + 0.009 * (1 + np.sin(11 * a + 2 * np.cos(21 * t + a)))
        + 0.012 * (1 + np.cos(a + 7 * t + phase))
    )
    z = z - height * t**5 * free * r * (0.041 * furrow + 0.035 * dent)
    lean = radius * 0.066 * np.exp(-38 * (t - 0.116) ** 2) * np.sin(12 * t) * free
    return np.column_stack((x * scale + lean * np.cos(phase), y * scale + lean * np.sin(phase), z))


def beet_skin(spec, phase, coordinates, fields, maps):
    """Irregular arcs of dry cork, shallow pitting and paired rootlet furrows."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    gold = spec.key == "gold_beet"
    side = 0.5 + 0.5 * np.sin(a + phase - 0.8 * z)
    color = 0.24 + 0.34 * side + 0.062 * cloud + 0.044 * speck
    if gold:
        tint[:] = (177, 57, 29)
        mix(color, (211, 94, 33))
        mix(0.85 * (1 - z) ** 5 + 0.05 * cloud + 0.039 * speck, (241, 159, 27))
    else:
        tint[:] = (78, 25, 47)
        mix(color, (130, 45, 61))
        mix(0.07 * cloud + 0.055 * speck + 0.052 * pore, (130, 78, 93))
    grit = np.clip(0.17 * noise(76, 58) + 0.12 * grain + 0.069 * speck, 0, 1)
    mix(grit, (161, 119, 78))
    # The marks thin out near the clipped neck. Each arc breaks before
    # crossing the full circumference of the root.
    rings = np.cos(92 * z + 1.54 * cloud + 0.47 * speck + 0.12 * pore)
    scar = np.exp(23 * (rings - 1)) * np.clip(0.87 * speck + 0.27 * pore + 0.41, 0, 1)
    pale = np.clip(noise(17, 138) + 0.55 * speck + 0.11 * grain - 1.08, 0, 1)
    line = np.exp(37 * (np.cos(2 * a + phase + z + 0.14 * cloud) - 1))
    furrow = line * np.clip(1.17 - 1.38 * z, 0, 1)
    mix(0.43 * scar + 0.22 * pale, (231, 166, 99) if gold else (188, 133, 98))
    mix(0.39 * furrow + 0.28 * grit + 0.18 * z**5, (99, 53, 32))
    mix(furrow * (0.61 * speck + 0.23 * pore), (190, 122, 72))
    mix((v < 0.5) & (r < (0.14 if gold else 0.1)), (218, 141, 22) if gold else (107, 24, 47))
    shade += 0.032 * speck + 0.054 * grain + 0.042 * pale - 0.14 * furrow
    relief += 0.12 * speck + 0.15 * pore + 0.075 * grain + 0.34 * scar + 0.16 * pale
    roughness += 0.14 * scar + 0.12 * grit + 0.064 * cloud


def _stalk_sites(spec, phase):
    """Attachment azimuth, height on the swollen stem and amount of trimmed stalk left."""
    green = spec.key == "green_kohlrabi"
    heights = (0.94, 0.88, 0.81, 0.76, 0.67, 0.55, 0.44, 0.34, 0.29)
    for i, t in enumerate(heights):
        a = phase + i * 2.39 + 0.16 * np.sin(i + phase)
        yield a, t, i < (3 if green else 4)


def kohlrabi(points, spec, size, phase):
    """Longitudinal ribs and shallow dimples where older leaf stalks were trimmed."""
    radius, height = size
    x, y, z = points.T
    a, t = np.arctan2(y, x), z / height + 0.5
    r = np.hypot(x, y) / radius
    free = 1 - np.exp(-9 * (1 - r) - 0.97 * np.sin(2 * a) ** 2)
    fold = (0.5 + 0.5 * np.cos(spec.ribs * a + phase + np.cos(3 * a) - t)) ** 2
    scale = 1 - free * (spec.depth * fold + 0.014 * (1 + np.cos(a - 3 * t)))
    for angle, h, _ in _stalk_sites(spec, phase):
        radial = np.exp(24 * (np.cos(a - angle) - 1))
        scale -= 0.046 * free * radial * np.exp(-53 * (h - t) ** 2)
    z = z - height * t**5 * r * free * (0.041 * fold + 0.021 * (1 + np.cos(a + phase)))
    return np.column_stack((x * scale, y * scale, z))


def kohlrabi_skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    violet = spec.key == "violet_kohlrabi"
    strip = noise(104, 8)
    wax = np.clip(0.22 + 0.125 * cloud + 0.093 * speck + 0.066 * strip + 0.078 * grain, 0, 1)
    tone = 0.42 + 0.26 * np.cos(a + phase) + 0.19 * z + 0.08 * cloud + 0.044 * speck
    if violet:
        tint[:] = (80, 23, 72)
        mix(tone, (141, 47, 102))
        mix(wax * 0.38, (178, 157, 193))
        mix((1 - z) ** 4, (101, 35, 69))
    else:
        tint[:] = (156, 184, 79)
        mix(tone, (214, 226, 133))
        mix(wax * 0.36, (224, 224, 181))
        mix(0.7 * (1 - z) ** 3, (203, 190, 91))
    for angle, h, attached in _stalk_sites(spec, phase):
        # Older breaks are horizontal corky crescents. The upper cuts
        # retain a halo of pale skin under their clipped petioles.
        d = a - angle
        # The edges of each removed leaf leave two short tapering
        # lines leading up the shoulder from the break.
        above = z - h
        reach = np.clip(7.5 * (0.22 + 0.061 * np.cos(angle) - above), 0, 1)
        reach *= np.clip(50 * above, 0, 1)
        spread = 0.064 + 1.57 * above + 0.022 * cloud + 0.004 * speck
        paths = np.exp(-910 * (np.cos(d - 0.49 * above) - np.cos(spread)) ** 2)
        paths *= reach * np.clip(3.8 * above + 0.11 * speck, 0, 1)
        mix(0.47 * paths, (84, 22, 60) if violet else (123, 154, 55))
        relief -= 0.41 * paths
        along = (z - h) * (spec.body_mm / 1.56)
        across = 2 * np.sin(d * 0.5) * r * spec.diameter_mm / 7.4
        border = np.hypot(along + 0.37 * across**2, across)
        border += 0.15 * speck + 0.061 * pore
        mark = np.clip(1.2 - border, 0, 1)
        ring = np.exp(-4 * (border - 1.06) ** 2)
        mix(ring * 0.47, (178, 94, 123) if violet else (151, 158, 75))
        mix(mark, (158, 108, 78) if not attached else (176, 170, 101))
        mix(mark * (0.62 + 0.36 * grain), (231, 207, 150))
        relief += 0.37 * ring - 0.14 * mark
        roughness += 0.15 * mark
    cut = (v < 0.5) & (r < (0.19 + 0.015 * speck))
    mix(cut, (163, 117, 58))
    mix(cut * (0.54 + 0.26 * pore + 0.18 * grain), (235, 219, 147))
    relief += 0.12 * cut + 0.049 * strip + 0.065 * speck + 0.063 * pore
    roughness += 0.13 * wax
    shade += 0.009 * speck + 0.015 * strip - 0.015 * cloud


def _kohlrabi_stalks(spec, phase):
    radius = spec.diameter_mm / 2000
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    for i in range(4 if spec.key == "green_kohlrabi" else 3):
        a = phase + i * 2.39 + 0.84
        d = (0.13 if i else 0.036) * radius
        start = (np.cos(a) * d, np.sin(a) * d, 0.89 * h)
        end = h + tip * (1 if i == 0 else 0.59 + 0.24 * np.sin(3.9 * i))
        width = radius * (0.083 + 0.025 * np.cos(3 * a))
        yield _petiole(start, a, width, end - start[2], 0.079 * radius, 0.24 * np.cos(a))
    # Run the bases inside the swollen stem and clear the changing
    # shoulder at the cut. Keep even the outer edges within the grip.
    outline = meridian(spec)
    upper = np.array(outline[outline.index(max(outline)) : -1])
    for a, t, attached in _stalk_sites(spec, phase):
        if not attached:
            continue
        d = np.interp(h * t, upper[:, 1], upper[:, 0])
        inset = d - 0.15 * radius
        start = (np.cos(a) * inset, np.sin(a) * inset, h * (t - 0.105))
        width = radius * (0.112 + 0.021 * np.sin(4.5 * a))
        reach = min(0.918 * radius - inset, radius * (0.218 + 0.035 * np.sin(a)))
        height = (0.194 + 0.025 * np.cos(3 * a)) * h
        yield _petiole(start, a, width, height, reach, 0.18 * np.sin(a))


def _beet_stalks(spec, phase):
    radius = spec.diameter_mm / 2000
    height, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    for i in range(9 if spec.key == "red_beet" else 7):
        a = phase + i * 2.4
        d = 0 if i == 0 else (0.154 + 0.018 * i) * radius
        start = (d * np.cos(a), d * np.sin(a), 0.847 * height)
        end = height + tip * (1 if i == 0 else 0.62 + 0.33 * np.sin(5.16 * i + phase))
        width = radius * (0.117 + 0.028 * np.sin(4.1 * i + phase))
        reach = radius * (0.054 if i == 0 else 0.093 + 0.081 * np.cos(i * 2.61))
        yield _petiole(start, a, width, end - start[2], reach, 0.17 * np.sin(2 * a))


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
    grow = {"radish": _radish_stalks, "beetroot": _beet_stalks, "kohlrabi": _kohlrabi_stalks}
    pieces = grow[spec.food](spec, phase)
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
    if spec.key == "red_beet":
        tint[:] = (112, 25, 48)
        mix(0.68 * t + 0.21 * np.cos(a), (169, 45, 70))
        mix(t > 0.84, (221, 92, 114))
        mix(t > 0.87, (201, 104, 105))
    elif spec.key == "gold_beet":
        tint[:] = (117, 158, 27)
        mix(0.64 * (1 - t) + 0.19 * np.cos(a), (202, 190, 42))
        mix(t > 0.84, (221, 213, 96))
    elif spec.food == "kohlrabi":
        violet = spec.key == "violet_kohlrabi"
        tint[:] = (96, 36, 79) if violet else (131, 168, 70)
        mix(0.38 * (1 - t) + 0.24 * np.cos(a), (160, 70, 111) if violet else (204, 214, 114))
        mix(t > 0.84, (177, 90, 147) if violet else (173, 191, 111))
        mix(t > 0.87, (237, 228, 187))
    color = tint * (0.93 + vein + 0.05 * grain)[..., None]
    return (
        np.vstack(points) - part.center,
        triangles,
        np.vstack(normals),
        np.vstack(uv),
        (np.uint8(np.clip(color, 0, 255)), None, None),
    )
