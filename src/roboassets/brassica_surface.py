"""Branched heads. Closed florets, supporting stems and thin folded leaves."""

from functools import lru_cache
from math import tau

import numpy as np

from .fruit_skin import cell_gap, smooth
from .surface_maps import deform, unwrap


def assemble(pieces, maps):
    points, triangles, normals, uv = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(x) for x in points[:-1]])
    faces = [f + i for f, i in zip(triangles, offsets, strict=True)]
    return np.vstack(points), np.vstack(faces), np.vstack(normals), np.vstack(uv), maps


def material_maps(rgb, relief, roughness):
    normal = np.stack(
        (
            np.roll(relief, 1, 1) - np.roll(relief, -1, 1),
            2 * np.gradient(relief, axis=0),
            np.ones_like(relief),
        ),
        axis=2,
    )
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    metal = np.stack((np.ones_like(relief), roughness, np.zeros_like(relief)), axis=2)
    return tuple(
        np.uint8(np.clip(np.rint(x), 0, 255)) for x in (rgb, 127.5 * (normal + 1), 255 * metal)
    )


@lru_cache(maxsize=8)
def _bud_maps(spec):
    """Map closed buds in 3D so they stay small over the top of every floret."""
    h, w = 256, 512
    v, u = np.mgrid[0:h, 0:w]
    theta = tau * (u + 0.5) / w
    phi = np.pi * (v + 0.5) / h
    x, y, z = np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta), np.cos(phi)
    rng = np.random.default_rng(spec.mass_g)
    streak = rng.normal(0, 1, x.shape)
    scale = {"calabrese": 14, "green_magic": 16, "purple_magic": 12}[spec.key]
    spacing = cell_gap(spec, x * scale, y * scale, z * scale)
    buds = 1 - np.exp(-5 * spacing)
    groups = 1 - np.exp(-5 * cell_gap(spec, 3.7 * x, 3.7 * y, 3.7 * z))
    relief = 0.32 * buds + 0.26 * groups + 0.034 * streak
    shade = (0.66 + 0.71 * buds + 0.047 * streak) * (0.89 + 0.21 * groups)
    shade *= 0.73 + 0.34 * np.clip((z + 0.82) * 1.12, 0, 1)
    base = np.array(spec.rgb)
    rgb = shade[..., None] * base
    cast = (12, 12, 16) if spec.key == "purple_magic" else (18, 15, -4)
    rgb += np.maximum(buds - 0.52, 0)[..., None] * np.array(cast)
    roughness = np.clip(0.83 - 0.13 * buds + 0.07 * streak, 0, 1)
    return material_maps(rgb, relief, roughness)


def _petal(center, radius, index, phase, coarse):
    """A closed dome with secondary lobes over a neck at the branch tip."""
    curve = np.linspace(-np.pi / 2, np.pi / 2, 17 if coarse else 32)
    # Start with a unit sphere. Leave a ring close to each pole.
    guide = ((0, -1), *((np.cos(t), np.sin(t)) for t in curve[1:-1]), (0, 1))
    xyz, faces, normals, uv, *_ = unwrap(guide, 32 if coarse else 64)
    q = phase + 2.4 * index
    # Unequal flower groups across the whole surface, with no polar pinch.
    count = 18 + index % 5
    j = np.arange(count)
    z = (2 * j + 1) / count - 1
    w = np.sqrt(1 - z * z)
    a = 2.4 * j + q + 0.17 * np.cos(1.7 * j - q)
    centers = np.column_stack((w * np.cos(a), w * np.sin(a), z))

    def bloom(p):
        direction = p / np.linalg.norm(p, axis=1, keepdims=True)
        x, y, z = direction.T
        growth = np.sum(((direction @ centers.T + 1) * 0.5) ** 28, axis=1)
        deep = (0.5 + 0.5 * np.sin(11 * x + 4 * y + q) * np.cos(11 * y - 3 * z - q)) ** 2
        fold = 0.86 + 0.16 * growth - 0.042 * deep
        skirt = np.minimum(z, 0) ** 2
        span = fold * (1 + 0.13 * z - 0.28 * skirt + 0.046 * np.sin(4 * x + 7 * y + q))
        x, y = span * p[:, 0], span * p[:, 1] * 0.94
        h = p[:, 2] * fold * 0.91
        return np.column_stack((x * np.cos(q) - y * np.sin(q), x * np.sin(q) + y * np.cos(q), h))

    deform(xyz, normals, bloom, 1)
    return center + radius * xyz, faces, normals, uv


def _radial(degrees):
    angle = np.deg2rad(degrees)
    return np.array([np.cos(angle), np.sin(angle), 0])


def head(layout, spec, phase, coarse=False):
    """Keep the bloom tips flush with the shelf envelope at both resolutions."""
    half = np.array(spec.size_mm) / 2
    clusters = []
    for i, (bearing, distance, height, r) in enumerate(layout):
        position = distance * _radial(bearing)
        position[2] = height - half[2]
        clusters.append(_petal(position, r, i, phase, coarse))
    xyz, faces, normals, uv, maps = assemble(clusters, _bud_maps(spec))
    extent = xyz.max(0) - xyz.min(0)
    # Center the crown on the stalk. Keep the branch junctions at their
    # original height and let the top flower reach the measured tip.
    scale = 2 * half / extent
    scale[2] = (half[2] - xyz[:, 2].min()) / extent[2]
    xyz -= xyz.min(0)
    xyz *= scale
    xyz -= half
    xyz[:, 2] += 2 * half[2] - extent[2] * scale[2]
    normals /= scale
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return xyz / 1000, faces, normals, uv, maps


def _shoot(bearing, start, end, radius, flare):
    vec = _radial(bearing)
    side = _radial(bearing + 90)
    guide = (
        (0, 0),
        (0.56, 0.036),
        (0.82, 0.084),
        (0.96, 0.16),
        (1, 0.22),
        (0.89, 0.4),
        (0.76, 0.58),
        (0.81, 0.69),
        (0.96, 0.806),
        (0.92, 0.88),
        (0.64, 0.95),
        (0.32, 0.99),
        (0, 1),
    )
    v, f, n, uv, *_ = unwrap(smooth(guide), 16)

    def curve(p):
        x, y, t = p.T
        offset = start + t[:, None] * (end - start)
        offset += (flare * t * (1 - t))[:, None] * vec
        return offset + radius * (x[:, None] * vec + y[:, None] * side)

    deform(v, n, curve, 1)
    return v / 1000, f, n, uv


def shoots(layout, spec, part, phase):
    """Taper each fork from the central stalk into its supporting floret."""
    half = spec.body_mm / 2
    pieces = []
    for i, (bearing, distance, h, r) in enumerate(layout):
        vec = _radial(bearing)
        start = vec * (0.18 * spec.diameter_mm)
        start[2] = half * (0.13 - distance / 126 + 0.039 * np.cos(i * phase))
        end = vec * distance
        end[2] = h - half - r * 0.48
        reach = 0.50 * distance
        pieces.append(_shoot(bearing, start, end, r * 0.43, reach))
        if distance > 33:
            # Fork left and right beneath each outside floret.
            middle = 0.55 * start + 0.45 * end + 0.24 * reach * vec
            for sign in (-1, 1):
                target = end + sign * 0.54 * r * _radial(bearing + 90)
                pieces.append(_shoot(bearing, middle, target, 0.21 * r, 0.16 * reach))
    v, u = np.mgrid[0:96, 0:128]
    a = (u + 0.5) * tau / 128
    shade = 0.98 + 0.09 * np.sin(5 * a + 0.031 * v)
    grain = np.random.default_rng(spec.mass_g).normal(0, 1, a.shape)
    relief = 0.22 * np.cos(5 * a) + 0.07 * np.cos(40 * a + np.sin(v * 0.027)) + 0.035 * grain
    rgb = (shade + 0.047 * grain)[..., None] * np.array(part.finish.rgb)
    return assemble(pieces, material_maps(rgb, relief, 0.81 + grain * 0.06))


def _leaf(height, bearing, root, start, reach, end, width, phase):
    radial, side = _radial(bearing), _radial(bearing + 90)
    up = np.array([0, 0, 1])
    # The petiole flares into an undulating blade above the stalk.
    guide = (
        (0, 0),
        (0.095, 0.02),
        (0.13, 0.13),
        (0.16, 0.26),
        (0.3, 0.35),
        (0.54, 0.43),
        (0.64, 0.52),
        (0.81, 0.59),
        (0.93, 0.68),
        (1, 0.76),
        (0.94, 0.82),
        (0.88, 0.86),
        (0.69, 0.91),
        (0.49, 0.96),
        (0.24, 0.99),
        (0, 1),
    )
    v, f, n, uv, *_ = unwrap(smooth(guide), 48)

    def shape(p):
        x, y, t = p.T
        ripple = np.sin(28 * t + 1.9 * y + phase)
        margin = (1 - 0.055 * ripple**2) * (1 + 0.09 * np.cos(15 * t + phase))
        lateral = width * (y * margin + 0.13 * t * np.sin(3 * t + phase))
        midrib = np.exp(-92 * y**2)
        thickness = 0.83 + 1.21 * midrib
        fold = width * (0.046 * ripple * y**2 - 0.17 * y**2)
        dist = root + (reach - root) * t * (2.04 - 1.04 * t) + fold + x * thickness
        z = start + (end - start) * t - height / 2
        return dist[:, None] * radial + lateral[:, None] * side + z[:, None] * up

    deform(v, n, shape, 1)
    return v / 1000, f, n, uv


def foliage(layout, spec, part, phase):
    pieces = []
    for i, (angle, start, reach, end, width) in enumerate(layout):
        pieces.append(
            _leaf(spec.body_mm, angle, spec.diameter_mm * 0.17, start, reach, end, width, phase + i)
        )
    v, u = np.mgrid[0:192, 0:192]
    y = np.sin((u + 0.5) * tau / 192)
    t = 1 - (v + 0.5) / 192
    midrib = np.exp(-108 * y * y)
    secondary = (0.5 + 0.5 * np.cos(47 * t - 5.6 * np.abs(y))) ** 20
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.normal(0, 1, t.shape)
    tone = 0.88 + 0.18 * t + 0.04 * grain
    tint = np.array(part.finish.rgb) * tone[..., None]
    vein = np.clip(midrib * 0.78 + 0.29 * secondary + np.exp(-t * 6), 0, 1)
    rgb = tint + (np.array((170, 187, 125)) - tint) * vein[..., None]
    return assemble(pieces, material_maps(rgb, vein * 0.66 + grain * 0.043, 0.77 + 0.032 * grain))
