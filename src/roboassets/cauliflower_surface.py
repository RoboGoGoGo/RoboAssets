"""Dense cauliflower heads, trimmed bases and the curved leaves enclosing them."""

from math import tau

import numpy as np

from .brassica_surface import assemble, material_maps
from .fruit_shape import profile
from .fruit_skin import cell_gap, pigment, smooth
from .surface_maps import deform, unwrap


def _curd(spec, phase, rho, a, t):
    # Work in directions from the centre of the head. Each direction
    # has one radial displacement, even on the nearly horizontal top.
    f = spec.grip_height_mm / spec.body_mm
    x, y, z = rho * np.cos(a), rho * np.sin(a), (t - f) / (1 - f)
    scale = np.maximum(0.01, np.sqrt(x * x + y * y + z * z))
    x, y, z = x / scale, y / scale, z / scale
    freq = {"wrapped_curd": 3.2, "loose_curd": 3.3, "dome_curd": 3.7}[spec.shape]
    u = x * freq + 0.12 * np.sin(8 * y - 3 * z + phase)
    v = y * freq + 0.11 * np.cos(4 * x + 9 * z + phase)
    w = z * freq + 0.1 * np.sin(7 * x - 6 * y + phase)
    # Distinguish broad curds from the finer bumpy tips on each.
    cleft = np.exp(-26 * cell_gap(spec, u, v, w) ** 2)
    nub = np.sin(9 * u + 4 * v) * np.sin(8 * v - 5 * w) * np.cos(9 * w - 2 * u)
    return cleft, nub


def bend(points, spec, size, phase):
    r, h = size
    x, y, z = points.T
    rho, a, t = np.hypot(x, y) / r, np.arctan2(y, x), z / h + 0.5
    grip = spec.grip_height_mm / spec.body_mm
    cleft, nub = _curd(spec, phase, rho, a, t)
    # Keep the support plane, four crown extents and both contact sites.
    pad = np.sin(a) ** 2 + 0.68 * (t - grip) ** 2
    cap = np.minimum(1, rho * 6)
    exposed = np.clip((t - 0.13) * 6, 0, 1)
    rim = 1 - np.exp(-19 * pad)
    depth = (0.042 * cleft + 0.022 * (1 + nub)) * exposed * cap
    base = 0.045 * (1 - np.cos(9 * a + 5 * t)) * rho
    radial = (
        1
        - rim * (depth + 0.034 * (1 - exposed) + 0.095 * np.clip((0.98 - t) * 6, 0, 1))
        - base * (1 - exposed)
    )
    crown = (t - grip) * h * np.clip((t - grip) * 4, 0, 1)
    return np.column_stack((x * radial, y * radial, z - depth * crown))


def skin(spec, phase, coords, fields, out):
    t, rho, a, _ = coords
    cloud, speck, _, grain, noise = fields
    tint, shade, roughness, relief = out
    mix = pigment(tint)
    cleft, nub = _curd(spec, phase, rho, a, t)
    x, y, z = rho * np.cos(a), rho * np.sin(a), t * 1.65
    knuckles = 1 - np.exp(-4 * cell_gap(spec, 13 * x, 13 * y, 13 * z))
    bud = 1 - np.exp(-6 * cell_gap(spec, 42 * x, 42 * y, 42 * z))
    bottom = 0.22 + 0.058 * np.cos(7 * a + phase) + 0.016 * cloud
    bloom = np.clip((t - bottom) * 17 + 0.5, 0, 1)
    scar = np.clip(1 - 68 * t, 0, 1)
    stalk = (182, 170, 116) if spec.key != "graffiti_cauliflower" else (196, 157, 172)
    mix(1 - bloom, stalk)
    mix(scar, (219, 209, 160))
    fiber = noise(145, 10)
    shade += 0.024 * speck + 0.017 * grain
    shade *= 1 + bloom * (
        -0.116 * cleft - 0.033 * nub + 0.26 * (knuckles - 0.70) + 0.19 * (bud - 0.76)
    )
    shade -= (1 - bloom) * (0.04 * fiber + 0.087 * np.sin(9 * a + 5 * t)) * (1 - scar)
    relief += (0.31 * bud + 0.62 * knuckles - 0.32 * cleft) * bloom + 0.033 * grain
    relief += 0.11 * fiber * (1 - bloom)
    roughness += 0.06 * bloom


# Bearing, tip height and half-span in degrees. Leave a bare side for
# the two fingers. Purple outer ribs differ from the trimmed orange head.
_BRACKETS = {
    "white_cauliflower": (
        (39, 0.71, 20),
        (86, 0.82, 21),
        (119, 0.73, 17),
        (148, 0.69, 13),
        (219, 0.8, 19),
        (247, 0.62, 11),
        (275, 0.72, 16),
        (322, 0.77, 16),
    ),
    "cheddar_cauliflower": (
        (39, 0.63, 20),
        (89, 0.72, 25),
        (137, 0.62, 22),
        (220, 0.68, 20),
        (268, 0.66, 24),
        (316, 0.64, 21),
    ),
    "graffiti_cauliflower": (
        (40, 0.8, 20),
        (88, 0.73, 18),
        (122, 0.8, 18),
        (149, 0.53, 11),
        (215, 0.64, 14),
        (248, 0.69, 12),
        (273, 0.78, 16),
        (321, 0.72, 18),
    ),
}


def _wrap(spec, number, bearing, top, arc):
    h = spec.body_mm / 1000
    section = smooth(
        (
            (0, 0),
            (0.12, 0.01),
            (0.26, 0.1),
            (0.41, 0.2),
            (0.71, 0.32),
            (0.91, 0.49),
            (0.98, 0.60),
            (1, 0.67),
            (0.95, 0.75),
            (0.86, 0.84),
            (0.8, 0.9),
            (0.53, 0.952),
            (0.24, 0.99),
            (0, 1),
        )
    )
    v, f, n, uv, *_ = unwrap(section, 56)
    q = number * 2.4 + spec.roughness
    radius, level = np.array(smooth(profile(spec))).T
    base = 0.046

    def turn(p):
        x, y, t = p.T
        u = base + (top - base) * t
        a = np.deg2rad(bearing) + 0.056 * np.sin(5 * t + q)
        wave = np.sin(31 * t + 5 * y + q)
        a += np.deg2rad(arc) * y * (1 + 0.052 * wave + 0.075 * np.cos(17 * t + q))
        side = np.interp(u * h, level, radius)
        rib = np.exp(-86 * y**2)
        foot = np.clip((t - 0.04) * 4, 0, 1)
        spread = 0.55 + 0.409 * foot**2 * (3 - 2 * foot)
        # A broad blade hugs the side and turns back in toward the top.
        lip = (0.012 * wave - 0.028) * y * y + 0.006 * np.sin(13 * t + q)
        d = side * (spread + lip) + x * (0.00079 + 0.0016 * rib)
        return np.column_stack((d * np.cos(a), d * np.sin(a), h * (u - 0.5)))

    deform(v, n, turn, 1)
    return v, f, n, uv


def leaves(spec, part, phase):
    pieces = [_wrap(spec, i, *row) for i, row in enumerate(_BRACKETS[spec.key])]
    v, u = np.mgrid[0:208, 0:224]
    y = np.sin((u + 0.5) * tau / 224)
    t = 1 - (v + 0.5) / 208
    purple = spec.key == "graffiti_cauliflower"
    hue = (150, 67, 93) if purple else (189, 205, 132)
    base = (61, 87, 56) if purple else part.finish.rgb
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.standard_normal(y.shape)
    main = np.exp(-51 * y**2)
    ribs = (0.5 + 0.5 * np.cos(49 * t - 9 * np.abs(y) + np.sin(13 * t))) ** 15
    vein = np.clip(0.82 * main + 0.35 * ribs + np.exp(-t * 4.2), 0, 1)
    shade = 1.02 - 0.32 * t + 0.06 * np.cos(22 * t - 3 * y) + 0.045 * grain
    rgb = shade[..., None] * np.array(base)
    rgb += vein[..., None] * (np.array(hue) - rgb)
    xyz, f, n, uv, texture = assemble(
        pieces, material_maps(rgb, vein * 0.8 + grain * 0.049, 0.70 + 0.04 * grain)
    )
    # Outer ribs set the full depth. The two bare curds set the jaw span.
    depth = np.where(xyz[:, 1] >= 0, xyz[:, 1].max(), -xyz[:, 1].min())
    scale = (spec.diameter_mm / 2000) / depth
    xyz[:, 1] *= scale
    n[:, 1] /= scale
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return xyz, f, n, uv, texture
