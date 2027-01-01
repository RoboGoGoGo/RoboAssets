"""Dehusked mature shells and two young coconut trims."""

from math import tau

import numpy as np

from .fruit_skin import pigment, smooth
from .surface_maps import deform, unwrap


def _eyes(a, t, rho):
    """Planar distances to the three germination pores, in shell radii."""
    x, y = rho * np.cos(a), rho * np.sin(a)
    first = ((x + 0.267) / 0.099) ** 2 + ((y - 0.137) / 0.093) ** 2
    second = ((x - 0.237) / 0.095) ** 2 + ((y - 0.19) / 0.084) ** 2
    third = ((x - 0.041) / 0.124) ** 2 + ((y + 0.292) / 0.117) ** 2
    return np.minimum(np.minimum(first, second), third) + np.maximum(0, 0.90 - t) * 300


def _planes(a, t):
    """Radial fall-off toward the middle of each knife cut."""
    angle = a + 0.023 * np.sin(4 * a) + 0.038 * (t - 0.45) * np.sin(5 * a + 1.2)
    half = tau / 24
    delta = (angle % (2 * half)) - half
    return 1 - np.cos(half) / np.cos(delta)


def bend(points, spec, size, phase):
    radius, height = size
    x, y, z = points.T
    a, t, rho = np.arctan2(y, x), z / height + 0.5, np.hypot(x, y) / radius
    if spec.shape == "diamond_husk":
        plane = _planes(a, t)
        tip = np.clip((t - 0.71) * 24, 0, 1)
        scale = 1 - (1 - tip) * plane - tip * 1.9 * _planes(a + 0.16, t)
        scale -= 0.013 * rho * np.sin(3 * a - 6 * t) ** 2 * np.sin(2 * a) ** 2
    else:
        sides = 0.5 + 0.5 * np.cos(3 * a + 0.14 + 0.25 * np.sin(6 * t))
        scale = (
            1
            - (0.038 * sides + 0.007 * np.cos(8 * a + phase + 3 * t) ** 2)
            * rho
            * np.sin(2 * a) ** 2
        )
        if spec.shape == "hard_shell":
            d = _eyes(a, t, rho)
            z = z - 0.0031 * np.exp(-d * 1.42) * np.clip(rho * 10, 0, 1)
            scale -= 0.013 * np.sin(27 * a + 13 * t) ** 2 * rho * np.sin(2 * a) ** 2
        else:
            scale -= 0.013 * np.sin(7 * a + 4 * t) ** 2 * np.sin(2 * a) ** 2
    return np.column_stack((x * scale, y * scale, z))


def skin(spec, phase, coords, fields, maps):
    t, rho, a, _ = coords
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    brush = noise(284, 27)
    fiber = noise(492, 18)
    face = noise(108, 108, planar=True)
    if spec.shape == "hard_shell":
        seams = np.exp(-143 * (1 - np.cos(3 * a + 0.32 + 0.3 * np.sin(6 * t)))) * np.clip(
            rho * 4, 0, 1
        )
        husk = 0.28 + 0.19 * cloud + 0.21 * speck + 0.18 * brush
        mix(husk, (156, 98, 59))
        mix(0.16 * noise(32, 6) + 0.25 * seams, (73, 42, 27))
        mix(np.maximum(0, 0.67 * fiber + 0.28 * pore - 0.74), (207, 164, 118))
        shade += 0.073 * brush + 0.085 * fiber + 0.083 * grain + 0.12 * pore
        relief += 0.41 * brush + 0.38 * fiber + 0.25 * grain + 0.3 * pore - 0.54 * seams
        d = _eyes(a, t, rho) + 0.19 * face + 0.13 * grain
        mix(0.64 * np.exp(-np.maximum(0, d) / 4.6), (174, 147, 117))
        mix(np.clip(1.7 - d * 0.62, 0, 1), (59, 41, 32))
        mix(np.exp(-np.maximum(d, 0) * 3.5), (102, 78, 57))
        relief += 0.47 * face * np.clip(3 - d, 0, 1)
        return

    tip = np.clip((t - 0.69) * 24, 0, 1)
    cut = _planes(a, t) if spec.shape == "diamond_husk" else 0
    roughness += 0.055 * pore
    shade += 0.038 * fiber + 0.012 * brush + 0.028 * face - 0.71 * cut
    relief += 0.16 * brush + 0.23 * fiber + 0.13 * grain + 0.065 * pore
    mix(0.22 * cloud + 0.09 * speck + 0.1 * grain, (189, 156, 98))
    mix(0.27 * tip, (253, 243, 218))
    mix(0.22 * np.exp(-t * 7), (192, 165, 118))
    if spec.shape == "round_husk":
        # Three seams where the pared fibre is thin. Interrupt the brown
        # line where a strip of the pale husk still covers the seam.
        theta = 3 * a + phase + 0.16 * np.sin(8 * t) + 0.023 * pore
        line = 1 - np.cos(theta)
        wide, fine = np.exp(-118 * line), np.exp(-1220 * line)
        seam = np.clip(0.37 + 0.23 * cloud + 0.22 * speck + 0.16 * fiber, 0, 1)
        abrasion = np.maximum(0, 0.23 * speck + 0.24 * cloud + 0.11 * face - 0.32)
        mix(0.24 * wide + 0.91 * fine * seam + 0.73 * abrasion, (132, 82, 39))
        relief += 0.26 * wide - 0.75 * fine + 0.17 * face
        mix(np.exp(-rho * 9) * (1 + 0.55 * face), (149, 113, 78))
    else:
        scar = np.clip((t - 0.90) * 10, 0, 1) * np.exp(-rho * 20)
        mix(scar * (4 + 0.7 * face), (116, 76, 45))


def coir(spec, part, phase):
    """Short loose strands. Keep the ends clear of the grasp and the table."""
    from .fruit_shape import profile

    radius, height = part.size
    rng = np.random.default_rng(spec.mass_g)
    count = 340
    angle = np.arange(count) * 2.4 + phase
    path = np.array(smooth(profile(spec)))
    r, z = path.T
    arclength = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    u = arclength[-1] * rng.uniform(0.09, 0.82, count)
    dr = np.interp(u, arclength, np.gradient(r, arclength))
    dz = np.interp(u, arclength, np.gradient(z, arclength))
    side = np.column_stack((np.cos(angle), np.sin(angle), np.zeros(count)))
    up = np.array([0, 0, 1])
    along = dr[:, None] * side + dz[:, None] * up
    across = np.cross(up, side)
    normal = np.cross(across, along)
    axis = np.interp(u, arclength, z) - height / 2
    anchor = np.interp(u, arclength, r)[:, None] * side + axis[:, None] * up
    anchor = bend(anchor, spec, part.size, phase) - normal * 0.0012

    def unit(v):
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    tilt = rng.normal(0, 0.68, (count, 1))
    direction = along * np.cos(tilt) + across * np.sin(tilt)
    axis = unit(
        direction * rng.choice([-1, 1], (count, 1)) + normal * rng.uniform(0.42, 1, (count, 1))
    )
    lateral = unit(np.cross(normal, axis))
    frames = np.stack((lateral, np.cross(axis, lateral), axis), axis=1)
    r = rng.uniform(0.00009, 0.00022, (count, 1))
    h = rng.uniform(0.0046, 0.013, (count, 1))
    sweep = rng.uniform(-0.12, 0.12, (count, 1)) * h
    # Use a single topology so each fibre keeps its own tapered, closed tip.
    path = (
        (0, 0),
        (1, 0.04),
        (1, 0.22),
        (0.96, 0.4),
        (0.8, 0.6),
        (0.55, 0.79),
        (0.3, 0.95),
        (0, 1),
    )
    p, f, n, uv, *_ = unwrap(tuple((x * 0.00015, z * 0.008) for x, z in path), 6)
    p, n = [np.tile(v, (count, 1)) for v in (p, n)]

    def strand(points):
        x, y, z = points.reshape(count, -1, 3).transpose((2, 0, 1))
        t = z / 0.008
        local = np.stack(
            (x * r / 0.00015 + sweep * np.sin(t * np.pi), y * r / 0.00015, t * h), axis=2
        )
        return (anchor[:, None, :] + local @ frames).reshape(-1, 3)

    deform(p, n, strand, 0.00015)
    p, n = [v.reshape(count, -1, 3) for v in (p, n)]
    inside = np.all(np.abs(p) < np.asarray(part.half), axis=(1, 2))
    grip = spec.grip_height_mm / 1000 - height / 2
    clear = np.all((abs(p[:, :, 1]) > 0.009) | (abs(p[:, :, 2] - grip) > 0.012), axis=1)
    p, n = p[inside & clear], n[inside & clear]
    f = f + np.arange(len(p))[:, None, None] * p.shape[1]
    tex = np.tile(uv, (len(p), 1))
    rgb = np.array(part.finish.rgb) * np.linspace(0.65, 1.21, 32)[:, None, None]
    return (
        np.vstack(p),
        np.vstack(f),
        np.vstack(n),
        tex,
        (np.uint8(np.tile(rgb, (1, 16, 1))), None, None),
    )
