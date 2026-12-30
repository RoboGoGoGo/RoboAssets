"""One skin for the GLB, Studio and live RGB, depth and instance cameras."""

from functools import lru_cache
from math import tau
from zlib import crc32

import numpy as np

from .fresh import specimen_info
from .surface_maps import deform, unwrap


def _smooth(profile):
    """Shape-preserving cubic segments. Keep every extremum, including the grasp ring."""
    p = np.asarray(profile)
    d = np.diff(p, axis=0)
    a, b = d[:-1], d[1:]
    tangent = np.zeros_like(a)
    np.divide(2 * a * b, a + b, where=a * b > 0, out=tangent)
    slopes = np.vstack((d[0], tangent, d[-1]))
    t = np.arange(3)[None, :, None] / 3
    w = t**2 * (3 - 2 * t)
    q = (
        p[:-1, None]
        + w * d[:, None]
        + t * (1 - t) ** 2 * slopes[:-1, None]
        - (1 - t) * t**2 * slopes[1:, None]
    )
    return tuple(map(tuple, np.vstack((q.reshape(-1, 2), p[-1]))))


def _skin(spec, part, coarse):
    r, h = part.size
    profile = part.profile if coarse else _smooth(part.profile)
    xyz, faces, normals, uv, distance, path = unwrap(profile, 36 if coarse else 96)

    def bend(points):
        x, y, z = points.T
        angle = np.arctan2(y, x)
        radius = np.hypot(x, y) / r
        t = z / h + 0.5
        # Preserve the left/right contact locations and the two support planes.
        free = np.minimum(1, 6 * np.maximum(0, 1 - radius) + np.sin(2 * angle) ** 2)
        ripple = 0.5 + 0.5 * np.cos(spec.ribs * angle + 0.76 * t + 0.33 * np.sin(3 * angle))
        grooves = spec.depth * ripple**2 * (0.4 + 0.6 * t)
        if spec.bulb:
            grooves += 0.004 * (1 + np.cos(41 * angle + 1.7 * t)) * t
            if spec.food == "garlic":
                grooves += 0.085 * ripple**4 * (1.0 - t)
            if spec.food == "shallot":
                grooves += 0.042 * (1 + np.cos(2 * angle + _angle(spec) + 1.2 * t)) * t
                grooves += 0.057 * (1 + np.cos(angle + _angle(spec))) * t**2
        if spec.food == "plum":
            grooves += 0.068 * np.exp(26 * (np.cos(angle + 1.32 - 0.42 * t) - 1))
        if spec.food == "avocado":
            grooves += 0.009 * (1 + np.sin(angle * 32 + 9 * t) * np.cos(97 * t + angle * 7))
        d = free * (grooves + 0.008 * (1 + np.cos(3 * angle + 6 * t)))
        z = z - h * spec.depth * 0.61 * ripple**2 * t**5 * radius * free
        # Keep the blossom end and the highest point at their authored heights.
        return np.column_stack((x * (1 - d), y * (1 - d), z))

    deform(xyz, normals, bend, r)
    maps = _paint(spec, part.finish.rgb, distance, path)
    return xyz, faces, normals, uv, maps


def _paint(spec, color, distance, path):
    # Use periodic fields so the longitude seam stays invisible even in a wrist view.
    rng = np.random.default_rng(crc32(spec.key.encode()))
    h, w = 256, 384
    v, u = np.mgrid[0:h, 0:w]
    u, v = (u + 0.5) / w, 1 - (v + 0.5) / h
    radius, z = path.T
    rho = np.interp(v, distance, radius) / max(radius)
    level = (np.interp(v, distance, z) - min(z)) / np.ptp(z)
    angle = tau * u

    def noise(nx, ny):
        field = rng.standard_normal((ny + 1, nx))
        x = (u * nx).astype(int)
        y = (v * ny).astype(int)
        sx, sy = u * nx - x, v * ny - y
        fx, fy = sx * sx * (3 - 2 * sx), sy * sy * (3 - 2 * sy)
        next_x = (x + 1) % nx
        low = field[y, x] * (1 - fx) + field[y, next_x] * fx
        high = field[y + 1, x] * (1 - fx) + field[y + 1, next_x] * fx
        return low * (1 - fy) + high * fy

    cloud, speck, pore = noise(13, 8), noise(47, 32), noise(151, 105)
    grain = rng.standard_normal(u.shape)
    tint = np.broadcast_to(np.asarray(color), (h, w, 3)).copy()
    roughness = 0.8 + 0.043 * speck + 0.021 * grain
    relief = 0.023 * pore + 0.012 * grain
    shade = 1 + 0.033 * cloud + 0.014 * speck + 0.012 * grain
    if spec.food == "tomato":
        # Chlorophyll at the shoulders, a pale stalk scar, striations and a
        # waxier equator. A ripe skin still has small variations across lobes.
        veins = noise(68, 6)
        blush = np.clip(level**5 * (0.58 + 0.12 * cloud + 0.072 * veins), 0, 1)
        shoulders = (136, 129, 38) if spec.color == "brown" else (255, 133, 40)
        tint += blush[..., None] * (np.array(shoulders) - tint)
        if spec.key == "sunrise":
            stripes = noise(50, 5) + 0.43 * noise(122, 11)
            tint += np.clip(stripes, -0.7, 1.4)[..., None] * [8, 50, 9]
        tint += (pore > 2.05)[..., None] * [7, 12, 5]
        shade += 0.017 * veins * level - 0.07 * np.exp(-rho * 5)
        roughness += 0.072 - 0.041 * rho + 0.025 * cloud
        relief += 0.009 * veins
    elif spec.food in ("lime", "lemon"):
        oil = np.clip(pore - 0.35, 0, 1)
        tint += cloud[..., None] * [6, 5, 0]
        shade += 0.04 * speck - 0.085 * oil
        relief += 0.14 * pore - 0.37 * oil**2 + 0.053 * grain
        roughness += 0.10 * oil
    elif spec.food == "apple":
        stripes = noise(71, 8) * 0.45 + noise(140, 5) * 0.41
        if spec.color == "red":
            red = np.clip(0.27 * (np.cos(angle + 0.8) + cloud + stripes), 0, 1)
            tint += red[..., None] * [50, 122, 40]
        shade += 0.026 * stripes + 0.035 * speck
        tint += (grain + pore > 2.52)[..., None] * [36, 56, 34]
    elif spec.food == "pear":
        russet = np.clip(0.31 * cloud + 0.24 * pore + level**6, 0, 1)
        tint += russet[..., None] * [-42, -73, -19]
        shade -= 0.33 * (pore + grain > 2.55)
        relief += 0.13 * russet
    elif spec.bulb:
        # Long fibres follow the outer tunic. The short vein fields are
        # smoother toward the collar where the dried skin gathers and twists.
        grain_long = noise(136, 4)
        grain_wide = noise(36, 3)
        seam = np.cos(3 * angle + 0.54 * level + 0.13 * cloud + _angle(spec))
        split = np.exp(190 * (seam - 1)) * np.clip((level - 0.18) * 1.7, 0, 1)
        shade += 0.048 * grain_long + 0.036 * grain_wide - 0.17 * split
        relief += 0.13 * grain_long + 0.06 * grain_wide + 0.18 * split
        roughness += 0.047 * grain_wide + 0.08 * split
        if spec.food == "garlic":
            stripe = np.clip(
                0.28 * grain_wide
                + 0.20 * grain_long
                + 0.12 * cloud
                + 0.068 * speck
                + 0.078 * grain
                + 0.25,
                0,
                1,
            )
            if spec.key == "purple_stripe":
                tint += stripe[..., None] * [-80, -142, -100]
            else:
                tint += stripe[..., None] * [0, -14, -36]
            fold = np.cos(spec.ribs * angle + 0.76 * level + 0.33 * np.sin(3 * angle))
            shade -= 0.13 * np.exp(3 * (fold - 1))
        else:
            edge = np.clip(0.22 * cloud + 0.15 * grain_wide + 0.56 * level**2, 0, 0.9)
            tint += edge[..., None] * [31, 20, 5]
            bald = np.clip((0.22 - level) * 4 + 0.13 * grain_wide + 0.08 * cloud, 0, 1)
            tint += bald[..., None] * [48, 51, 21]
            fleck = np.clip(0.8 * speck + 0.3 * grain_wide + 0.23 * pore - 1.4, 0, 1)
            tint += fleck[..., None] * [51, 45, 23]
            shade -= 0.18 * np.clip(pore + speck - 2.25, 0, 1)
        dry = np.clip((level - 0.865) * 5.1 + 0.045 * grain_long + 0.05 * cloud, 0, 1)
        tint += dry[..., None] * (np.array([192, 144, 98]) - tint)
    elif spec.food == "plum":
        bloom = np.clip(0.24 + 0.17 * cloud + 0.09 * speck + 0.029 * grain, 0, 1)
        tint += bloom[..., None] * [40, 50, 63]
        roughness += 0.15 * bloom
        shade -= 0.15 * np.exp(48 * (np.cos(angle + 1.32 - 0.42 * level) - 1))
    else:
        bumps = np.tanh(pore * 0.8 + 0.65 * speck)
        relief += (0.49 if spec.shape == "hass" else 0.20) * bumps + 0.09 * grain
        shade += 0.14 * bumps + 0.10 * speck
        tint += (pore > 1.94)[..., None] * [31, 26, 5]
    # Stem socket and blossom scar. The calyx sits inside the upper depression.
    top = v > 0.5
    scar = np.where(top, 0.088, 0.038)
    if spec.food in ("lemon", "lime"):
        scar = np.where(top, 0.03, 0.082)
    if spec.bulb:
        scar = np.where(top, 0.094, 0.29 if spec.food == "garlic" else 0.17)
    patch = rho < scar * (1 + 0.08 * speck)
    tint[patch] = (148, 103, 55)
    shade -= 0.21 * np.exp(-rho * 8) + 0.065 * patch
    relief += patch * 0.1
    du = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) * 0.5
    fade = np.minimum(1, rho * 5)
    normals = np.stack((-du * fade, np.gradient(relief, axis=0) * fade, np.ones_like(du)), axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    metal_rough = np.stack((np.ones_like(du), roughness, np.zeros_like(du)), axis=-1)
    return tuple(
        np.uint8(np.clip(np.rint(x), 0, 255))
        for x in (shade[..., None] * tint, 127.5 * (1 + normals), 255 * metal_rough)
    )


def _angle(spec):
    """A repeatable azimuth, independent of sampler order and process hash seeds."""
    return tau * crc32(spec.key.encode()) / 2**32


def _neck(spec, part):
    """Trimmed sheath with a flared collar, crimped rim and pale cut core."""
    radius, h = part.size
    garlic = spec.food == "garlic"
    meridian = (
        (0, 0),
        (0.54, 0),
        (0.44, 0.09),
        (0.34, 0.22),
        (0.29, 0.46),
        (0.26, 0.70),
        (0.249, 0.86),
        (0.26, 1.0),
        (0.216, 0.98),
        (0.188, 0.91),
        (0.14, 0.95),
        (0, 0.96),
    )
    points, faces, normals, uv, _, _ = unwrap(
        tuple((x * radius, (z - 0.5) * h) for x, z in meridian), 48
    )
    phase = _angle(spec)

    def bend(p):
        x, y, z = p.T
        t = z / h + 0.5
        a = np.arctan2(y, x)
        rho = np.hypot(x, y) / radius
        flutes = np.cos(9 * a + phase + 0.75 * t) + 0.5 * np.sin(17 * a - 1.5 * t)
        width = 1 + (0.08 if garlic else 0.17) * flutes * (0.5 + 0.5 * t)
        tilt = (0.25 if garlic else 0.46) * radius * np.maximum(0, t) ** 1.45
        cut = (0.138 if garlic else 0.25) * h * t**5 * rho * (1 + np.sin(5 * a + phase) * 0.8)
        return np.column_stack(
            (width * x + tilt * np.cos(phase), width * y + tilt * np.sin(phase), z - cut)
        )

    deform(points, normals, bend, radius)
    # Trim the cut plane to the authored height, keeping the collar embedded.
    points[:, 2] = (points[:, 2] + h / 2) * h / (points[:, 2].max() + h / 2) - h / 2
    v, u = np.mgrid[0:96, 0:128]
    a = u * tau / 128
    grain = np.sin(27 * a + v * 0.017) + np.cos(13 * a - v * 0.026) + np.sin(5 * a + phase)
    grain += 0.17 * np.sin(23 * a + v * 0.81)
    color = np.array(part.finish.rgb)
    base = color + np.clip((v - 59) / 31, 0, 1)[..., None] * (np.asarray(spec.rgb) - color)
    base[v < 15] = (187, 156, 105) if garlic else (110, 67, 40)
    base *= (1.0 + 0.09 * grain)[..., None]
    return points, faces, normals, uv, (np.uint8(np.clip(base, 0, 255)), None, None)


def _roots(spec, part):
    """Dry root stubs fold out from the basal plate along the support plane."""
    radius, h = part.size
    garlic = spec.food == "garlic"
    count = 31 if garlic else 17
    phase = _angle(spec)
    vertices, faces, ns, coords = [], [], [], []
    for i in range(count):
        theta = tau * i / count + phase + 0.09 * np.sin(9 * i)
        direction = np.array([np.cos(theta), np.sin(theta)])
        lateral = np.array([-direction[1], direction[0]])
        r = (0.027 if garlic else 0.018) * radius * (1 + 0.34 * np.sin(5 * i + phase))
        length = 0.48 + 0.46 * (0.5 + 0.5 * np.cos(10 * i + phase))
        shape = (
            (0, 0),
            (0.46, 0.1),
            (0.56, 0.22),
            (0.66, 0.46),
            (0.97, 0.68),
            (1.2, 0.89),
            (1.2, 1),
            (0, 1),
        )
        p, f, n, uv, _, _ = unwrap(tuple((w * r, (t - 0.5) * h * 0.68) for w, t in shape), 6)

        def bend(xyz, i=i, length=length, direction=direction, lateral=lateral):
            t = xyz[:, 2] / (h * 0.68) + 0.5
            z = h * (-0.39 + t * 0.80 + 0.074 * np.sin(7 * t + 2 * i))
            axis = radius * (length - (length - 0.25) * np.maximum(0, t) ** 0.79)
            offset = radius * 0.085 * np.sin(9 * t + 6 * i)
            xy = xyz[:, :2] + axis[:, None] * direction + offset[:, None] * lateral
            return np.column_stack((xy, z))

        deform(p, n, bend, r)
        faces.append(f + len(p) * i)
        vertices.append(p)
        ns.append(n)
        coords.append(uv)
    v, u = np.mgrid[0:48, 0:32]
    fiber = 0.84 + 0.09 * np.cos(5 * u * tau / 32 + 0.21 * v) + 0.004 * v
    rgb = fiber[..., None] * np.array(part.finish.rgb)
    return (
        np.vstack(vertices),
        np.vstack(faces),
        np.vstack(ns),
        np.vstack(coords),
        (np.uint8(rgb), None, None),
    )


def _stalk(spec, part):
    radius, h = part.size
    r = radius * (0.31 if spec.food == "tomato" else 0.215)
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
        angle = _angle(spec) + 0.28 * t
        lean = radius * t**2 * (0.54 + 0.16 * np.sin(angle))
        return np.column_stack((x + lean * np.cos(angle), y + lean * np.sin(angle), z))

    deform(points, normals, bend, radius)
    v, u = np.mgrid[0:48, 0:64]
    stripe = 0.09 * np.sin(15 * u * tau / 64 + v * 0.04) - v * 0.004
    rgb = (1 + stripe[..., None]) * np.array(part.finish.rgb)
    rgb[:5] = (155, 125, 61)
    return points, faces, normals, uv, (np.uint8(rgb), None, None)


def _calyx(spec, part):
    """Curled, tapered sepals follow the shoulder with a folded midrib and lifted tips."""
    from .fruit_shape import profile

    radius = spec.diameter_mm / 2000
    shape = profile(spec)
    rim = shape[shape.index(max(shape)) :][::-1]
    r, z = np.asarray(rim).T
    count = min(7, max(5, spec.ribs))
    phase = _angle(spec)
    template = (
        (0, 0),
        (0.041, 0.05),
        (0.076, 0.19),
        (0.084, 0.34),
        (0.065, 0.5),
        (0.049, 0.65),
        (0.035, 0.79),
        (0.02, 0.91),
        (0, 1),
    )
    points, triangles, ns, coords = [], [], [], []
    for index in range(count):
        a = tau * index / count + phase + 0.13 * np.sin(index * 17 + phase)
        axis = np.array([np.cos(a), np.sin(a), 0])
        side = np.array([-axis[1], axis[0], 0])
        reach = (0.77 + 0.18 * np.sin(phase * 3 + index * 8)) * part.size[0]
        p, f, n, uv, _, _ = unwrap(template, 12)

        def curve(q, axis=axis, side=side, reach=reach, i=index):
            x, y, t = q.T
            along = t * reach
            width = 0.91 + 0.25 * np.cos(phase + i * 5)
            curl = np.sin(i * 7 + phase) * (0.16 * t**3 - 0.035 * t)
            across = (width * x + curl) * radius
            xyz = np.outer(along, axis) + np.outer(across, side)
            ground = np.interp(along, r, z)
            tip = (0.39 + 0.35 * np.sin(i * 3.6 + phase)) * spec.crown_mm / 1000
            arch = 0.00027 + 0.00068 * np.sin(t * np.pi) + tip * t**4
            roll = 0.33 * x * np.cos(phase * 2 + i * 3) * t
            fold = (0.18 * y - 0.39 * np.abs(x) + roll) * radius
            xyz[:, 2] = ground + arch + fold - part.center[2]
            return xyz

        deform(p, n, curve, 1)
        triangles.append(f + len(p) * index)
        ns.append(n)
        points.append(p)
        coords.append(uv)
    v, u = np.mgrid[0:48, 0:64]
    vein = np.exp(-(((u - 16) / 2) ** 2))
    rgb = (1.08 - v[..., None] * 0.005) * np.array(part.finish.rgb)
    rgb += vein[..., None] * [42, 36, 13]
    rgb += np.sin(phase) * np.array([12, 7, -4])
    rgb += (3 * np.sin(u * tau / 4 + 0.3 * v))[..., None]
    return (
        np.vstack(points),
        np.vstack(triangles),
        np.vstack(ns),
        np.vstack(coords),
        (np.uint8(rgb), None, None),
    )


@lru_cache(maxsize=128)
def surface(key, part, coarse=False):
    spec = specimen_info(key)
    if part.name == "skin":
        return _skin(spec, part, coarse)
    if part.name == "stem":
        return _neck(spec, part) if spec.bulb else _stalk(spec, part)
    if part.name == "roots":
        return _roots(spec, part)
    if part.name == "calyx":
        return _calyx(spec, part)
    raise ValueError("Unknown produce surface")


def glb_surface(key, part):
    import trimesh as tm
    from PIL import Image

    p, f, n, uv, (base, normal, roughness) = surface(key, part)
    material = tm.visual.material.PBRMaterial(
        name=f"{key}_{part.name}",
        baseColorTexture=Image.fromarray(base),
        normalTexture=None if normal is None else Image.fromarray(normal),
        metallicRoughnessTexture=None if roughness is None else Image.fromarray(roughness),
        metallicFactor=0,
        roughnessFactor=part.finish.roughness / (0.8 if roughness is not None else 1),
    )
    return tm.Trimesh(vertices=p.copy(), faces=f, vertex_normals=n, process=False), material, uv


@lru_cache(maxsize=96)
def camera_surface(key, part, coarse):
    import robographics as rg

    p, f, n, uv, (base, _, roughness) = surface(key, part, coarse)
    coords = np.column_stack((uv[:, 0], 1 - uv[:, 1]))
    mesh = rg.Mesh(p, f, n, uv=coords, texture=base, metallic_roughness=roughness)
    gloss = part.finish.roughness / (0.8 if roughness is not None else 1)
    return mesh, rg.Material((255, 255, 255), gloss)
