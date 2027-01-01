"""Tomato skin and sepals at native scale. See docs/fresh.md for references."""

from math import tau
from zlib import crc32

import numpy as np

from .surface_maps import deform, unwrap


def lobes(spec, angle, t, phase):
    """Vary the spacing and depth of furrows within a single fruit."""
    # Romas have two fuller cheeks. The larger beefsteaks have compound lobes
    # and much narrower pleats near the stalk. Small cherry fruit stay smooth.
    a = angle + phase
    k = spec.ribs
    if spec.shape in ("roma", "grape"):
        return 0.48 * (1 + np.cos(2 * a - 0.8 * t)) * (1.15 - 0.7 * t)
    spacing = 0.62 * np.sin(2 * a - t) + 0.38 * np.sin(3 * a + t)
    furrow = 0.5 + 0.5 * np.cos(k * a + spacing + 0.66 * t)
    depth = 0.87 + 0.20 * np.cos(a + t) + 0.17 * np.sin(3 * a - 2 * t)
    return furrow ** (1.0 + t) * depth


def bend(points, spec, size, phase):
    r, h = size
    x, y, z = points.T
    angle = np.arctan2(y, x)
    radius = np.hypot(x, y) / r
    t = z / h + 0.5
    # Preserve the left/right contact locations and the two support planes.
    free = np.minimum(1, 6 * np.maximum(0, 1 - radius) + np.sin(2 * angle) ** 2)
    folds = lobes(spec, angle, t, phase)
    grooves = spec.depth * folds * (0.4 + 0.6 * t)
    # Unequal shoulder growth while retaining the grip and foot.
    a = angle + phase
    grooves += (0.014 + 0.09 * spec.depth) * (1 + np.cos(a + t * 3)) * t
    if spec.shape in ("grape", "roma"):
        grooves += (0.058 if spec.key == "roma" else 0.032) * (1 - t) ** 2
    d = free * (grooves + 0.008 * (1 + np.cos(3 * angle + 6 * t)))
    z = z - h * spec.depth * 0.61 * folds * t**5 * radius * free
    # Keep the blossom end and the highest point at their authored heights.
    return np.column_stack((x * (1 - d), y * (1 - d), z))


def skin(spec, phase, coordinates, fields, maps):
    """Break up wax gloss, ripening color and the two scars in the UV frame."""
    z, r, a, _ = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps

    def mix(weight, color):
        tint[:] += np.clip(weight, 0, 1)[..., None] * (np.asarray(color) - tint)

    # Color breaks follow the fruit ridges. The shoulder of a ripe red Roma
    # is nearly the same shade as the rest of the skin, even without a stem.
    veins = noise(76, 5)
    shoulder = z**5 * (0.52 + 0.13 * cloud + 0.082 * veins + 0.16 * np.cos(a + phase))
    if spec.key == "cocoa":
        mix(shoulder * 1.4, (87, 102, 42))
        mix(0.21 + 0.1 * cloud, (102, 36, 28))
    elif spec.key == "sunrise":
        # Dark broken stripes with fine orange filaments between them.
        band = 16 * a + 0.89 * cloud + 0.35 * speck + 1.45 * np.sin(3 * a + 4 * z)
        stripes = 0.49 + 0.24 * np.sin(band) + 0.27 * noise(49, 4) + 0.17 * veins
        mix(stripes, (200, 36, 19))
        mix(0.09 + 0.32 * veins + 0.19 * cloud + 0.16 * np.sin(2 * band), (255, 163, 46))
        mix(0.56 * shoulder, (248, 157, 60))
    elif spec.key == "honey":
        mix(0.28 * (1 - z) + 0.07 * speck, (246, 89, 7))
        mix(0.56 * shoulder, (252, 201, 61))
    elif spec.crown_mm:
        mix(0.64 * shoulder, (232, 96, 31) if spec.color == "red" else (253, 116, 63))
        mix(z**12 * (0.33 + 0.13 * cloud), (139, 123, 44))
    else:
        mix(0.26 * shoulder, (238, 72, 17))
        mix(0.13 + 0.063 * np.cos(a + phase), (130, 15, 7))

    folds = lobes(spec, a, z, phase)
    shade += 0.023 * veins * z - 0.96 * spec.depth * folds * z**2
    shade -= 0.056 * np.exp(-r * 5)
    # Pinpricks and faint rub marks interrupt the wax film irregularly.
    spots = np.clip(1.2 * pore + 0.45 * speck + 0.25 * grain - 2.18, 0, 1)
    mix(0.36 * spots, (248, 191, 108))
    grain_mask = np.clip(0.55 - 0.28 * cloud, 0.1, 1.0)
    roughness += 0.12 - 0.077 * r + 0.037 * cloud + 0.092 * spots
    relief += 0.024 * grain_mask * (pore + 0.78 * grain) + 0.009 * veins - 0.045 * spots

    # A fibrous disc bordered by a dried ring on plucked fruit. A much
    # smaller blossom mark remains visible on the opposite end.
    top = z > 0.5
    scar = np.where(top, 0.092 if spec.crown_mm else 0.115, 0.034)
    rim = r / scar + 0.064 * speck + 0.05 * np.sin(5 * a + phase)
    mix(np.exp(-2.7 * (rim - 1) ** 2), (139, 68, 24))
    core = np.clip(5 * (0.98 - rim), 0, 1)
    mix(core, (183, 136, 66))
    shade += core * (0.22 * pore + 0.11 * grain + 0.14 * np.sin(17 * a + cloud))
    roughness += core * 0.65
    relief += core * (0.21 * grain + 0.13 * pore) - 0.14 * np.exp(-7 * (rim - 1.1) ** 2)


def calyx(spec, part, phase):
    """Cupped calyx with individually bent, folded sepals joined at the pedicel."""
    from .fruit_shape import profile

    radius = spec.diameter_mm / 2000
    shape = profile(spec)
    rim = shape[shape.index(max(shape)) :][::-1]
    r, z = np.asarray(rim).T
    height = (spec.body_mm + spec.crown_mm) / 1000
    count = min(7, max(5, spec.ribs))
    # A thickened heel at the stalk, tapered blade and curled tip.
    template = (
        (0, 0),
        (0.058, 0.05),
        (0.097, 0.14),
        (0.102, 0.24),
        (0.087, 0.34),
        (0.059, 0.49),
        (0.044, 0.62),
        (0.034, 0.74),
        (0.025, 0.84),
        (0.016, 0.92),
        (0.009, 0.97),
        (0, 1),
    )
    points, triangles, ns, coords = [], [], [], []
    for index in range(count):
        a = tau * index / count + phase + 0.14 * np.sin(index * 17 + phase)
        axis = np.array([np.cos(a), np.sin(a), 0])
        side = np.array([-axis[1], axis[0], 0])
        up = 0.5 + 0.5 * np.sin(phase * 3 + index * 8)
        reach = (0.942 - 0.32 * up) * part.size[0]
        p, f, n, uv, _, _ = unwrap(template, 16)

        def curve(q, axis=axis, side=side, reach=reach, up=up, i=index):
            x, y, t = q.T
            along = t * reach * (1 - 0.13 * up * t**4)
            width = 0.9 + 0.22 * np.cos(phase + i * 5)
            curl = (0.178 * t**2 - 0.068 * t) * np.sin(i * 7 + phase + 2.1 * t)
            across = (width * x + curl) * radius
            xyz = np.outer(along, axis) + np.outer(across, side)
            ground = np.interp(along, r, z)
            # Retain the authored maximum stem projection, even on the
            # small cherry. Keep the base inside the collar.
            lifting = (0.27 + 0.6 * up) * t**2
            rise = (height - ground) * lifting
            arch = 0.035 * radius * np.sin(t * np.pi)
            roll = (0.48 * x + 0.014 * t) * np.cos(phase * 2 + i * 3 + 1.7 * t) * t
            fold = (0.245 * y - 0.36 * np.abs(x) + roll) * radius
            xyz[:, 2] = ground + rise + arch + fold - part.center[2]
            return xyz

        deform(p, n, curve, 1)
        triangles.append(f + len(p) * index)
        ns.append(n)
        points.append(p)
        coords.append(uv)

    rng = np.random.default_rng(int(phase / tau * 2**32))
    v, u = np.mgrid[0:96, 0:96] / 96
    vein = np.exp(-35 * np.cos(tau * u) ** 2)
    ribs = np.sin(tau * (9 * u + 1.7 * v))
    dust = rng.standard_normal(u.shape)
    fade = 0.72 + 0.05 * ribs + 0.105 * dust + 0.24 * (1 - v) + 0.07 * np.sin(phase)
    rgb = fade[..., None] * np.array(part.finish.rgb)
    rgb += vein[..., None] * [32, 33, 14]
    rgb += np.exp(-v[..., None] * 21) * [46, 21, 6]
    return (
        np.vstack(points),
        np.vstack(triangles),
        np.vstack(ns),
        np.vstack(coords),
        (np.uint8(np.clip(rgb, 0, 255)), None, None),
    )


def stem(spec, part, phase):
    radius, h = part.size
    r = radius * 0.31
    profile = (
        (0, -0.5),
        (1.6, -0.5),
        (1.24, -0.32),
        (0.92, -0.14),
        (0.8, 0.18),
        (0.74, 0.43),
        (0.66, 0.5),
        (0, 0.5),
    )
    points, faces, normals, uv, _, _ = unwrap(tuple((x * r, z * h) for x, z in profile), 20)

    def bend(p):
        x, y, z = p.T
        t = z / h + 0.5
        angle = phase + 0.28 * t
        lean = radius * t**2 * (0.54 + 0.16 * np.sin(angle))
        # A ridged pedicel with a bent axis. The cut end retains its
        # original height, and the flared base remains inside the skin.
        theta = np.arctan2(y, x) + angle
        scale = 1.1 + 0.081 * np.sin(5 * theta) + 0.046 * np.cos(7 * theta)
        x, y = x * scale, y * scale
        lean += radius * 0.16 * np.sin(np.pi * t) * np.cos(angle * 3)
        return np.column_stack((x + lean * np.cos(angle), y + lean * np.sin(angle), z))

    deform(points, normals, bend, radius)
    v, u = np.mgrid[0:48, 0:64]
    stripe = 0.09 * np.sin(15 * u * tau / 64 + v * 0.04) - v * 0.004
    rgb = (1 + stripe[..., None]) * np.array(part.finish.rgb)
    rgb[:5] = (155, 125, 61)
    fleck = np.random.default_rng(crc32(spec.key.encode())).normal(size=u.shape)
    rgb *= (0.85 + 0.082 * fleck)[..., None]
    rgb[:3] += [52, 39, 19]
    return points, faces, normals, uv, (np.uint8(rgb), None, None)
