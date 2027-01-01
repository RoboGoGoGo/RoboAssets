"""Whole ginger with lateral fingers, ring scars, dry scales and clipped ends."""

import numpy as np

from .fruit_skin import pigment, smooth, spots
from .surface_maps import deform, unwrap


def rings(t, a, phase, count):
    sweep = 0.47 * np.sin(3 * a + phase + t * 8) + 0.27 * np.sin(a - 6 * t)
    stretch=1.4*np.sin(t*count*1.7+phase)+0.72*np.sin(11*t-2*a)
    wave = np.cos(t * 2 * np.pi * count + 1.34*sweep + phase + stretch)
    return np.exp((wave - 1) * 23), np.sin(6 * a + phase + 4 * t)


def bend(points, spec, size, phase):
    x, y, z = points.T
    radius, length = size
    a = np.arctan2(y, x)
    t = z / length + 0.5
    rho = np.hypot(x, y) / radius
    count = 3 if spec.key == "ginger_knuckle" else 6
    crease, ribs = rings(t, a, phase, count)
    uneven = np.sin(3 * a - 12 * t + phase)
    # Keep the flat junctions and the two opposing grasp sites on the
    # central section. The outer diagonals swell between ring scars.
    scale = 1 + (0.024 * ribs + 0.027 * uneven - 0.038 * crease) * np.sin(2 * a) ** 2 * rho
    bottom = x*scale
    if spec.loft.branches:
        bottom = np.where(x>0, np.minimum(np.hypot(x,y), bottom/np.cos(np.pi/8)),bottom)
    return np.column_stack((bottom, y * scale * (1 + 0.19 * np.cos(a) ** 2 * rho), z))


def finger(branch, spec, part, phase, coarse):
    """Carry the skin into the main rhizome, beyond the contact junction."""
    rows = ((-8, 6, 0, 0), (-4, 12.2, 0, 0), (0, 12, 0, 0), *branch.rows[1:])
    seq = rows if coarse else smooth(rows)
    path = ((0, -0.008), *((r / 1000, s / 1000) for s, r, _, _ in seq), (0, branch.length / 1000))
    xyz, faces, normals, uv, distance, profile = unwrap(path, 32 if coarse else 72)
    pos, _, dx, dz = np.asarray(seq).T

    def shape(points):
        x, y, z = points.T * 1000
        a = np.arctan2(y, x)
        t = (z + 8) / (branch.length + 8)
        crease, ribs = rings(t, a, phase, 3)
        thick = 1 - 0.043 * crease + 0.046 * ribs + 0.039 * np.cos(a * 3 + phase + 6 * t)
        result = np.column_stack(
            (
                branch.x_mm + np.interp(z, pos, dx) + thick * x,
                branch.sign * (spec.diameter_mm / 2 + z),
                branch.z_mm + np.interp(z, pos, dz) - branch.sign * thick * y * branch.aspect,
            )
        )
        return result / 1000 - part.center

    deform(xyz, normals, shape, 0.01)
    return xyz, faces, normals, uv, distance, profile


def _paint(spec, phase, uv, fields, maps, branch):
    t, rho, a, _ = uv
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    count = 3 if branch or spec.key == "ginger_knuckle" else 6
    crease, ribs = rings(t, a, phase, count)
    wrinkle, _ = rings(t, a, phase, count * 4 + 1)
    crack = noise(13, 94 if branch else 205)
    faint = noise(72, 11)
    scuff = np.clip(speck + 0.47 * cloud + 0.31 * grain - 1.08, 0, 1)
    torn = np.clip(cloud + 0.36 * speck + 0.36 * pore - 0.97, 0, 1)
    node, halo = spots(spec, rho, 94 if branch else 206, 0.65, margin=15)
    if spec.key == "young_ginger":
        mix(0.31 + 0.17 * cloud + 0.1 * faint, (252, 236, 202))
        mix(0.1 + 0.07 * speck + 0.07 * crack, (198, 166, 82))
        bud = np.clip((t - 0.67) * 2.48 + 0.16 * ribs + 0.12 * cloud + 0.08 * faint, 0, 1)
        mix(bud, (205, 94, 102))
        mix(t**12 + 0.19 * scuff, (173, 61, 77))
        dark = (150, 112, 53)
        gap = 0.3
    else:
        mix(0.25 + 0.18 * speck + 0.21 * cloud, (213, 177, 126))
        mix(0.12 + 0.13 * crack + 0.1 * faint, (143, 100, 55))
        mix(0.2 * wrinkle + 0.55 * torn, (231, 196, 145))
        dark = (104, 68, 35)
        gap = 0.59
    fade = np.clip(0.52 + 0.44*speck + 0.3*cloud,0,1)
    mix(gap * crease * (0.46 + 0.71 * cloud + 0.28 * pore), dark)
    eye = np.maximum(0,0.79*speck + 0.33*crack + 0.31*cloud-1.41)
    mix(0.58*eye+0.31*wrinkle*fade,dark)
    relief -= 0.29*eye
    # Papery scars sit on the high side of individual swellings.
    scale = np.clip(0.81*faint + 0.52*speck - 1.14,0,1)
    mix(0.46*scale,(251,219,163))
    mix(np.clip(0.27 * scuff + 0.28 * halo + 0.41 * node + 0.19 * crack - 0.04, 0, 1), dark)
    lip = np.clip(1.58 - 1.62 * rho + 0.16 * faint, 0, 1)
    # The parent was separated from a larger root. Only its cut face
    # exposes the yellow fibres. Side shoots end in a dry scale.
    if not branch:
        end = np.clip(1.04 - 104 * t + 0.07 * speck, 0, 1)
        mix(end, (148, 94, 44))
        mix(end * np.clip((0.82 - rho) * 5 + 0.08 * faint, 0, 1), (247, 197, 79))
        roughness -= 0.18 * end
    tip = np.clip((t - 0.89) * 10 + 0.16 * speck, 0, 1) * lip
    if spec.key == "young_ginger":
        mix(tip * (0.6 + 0.15 * grain), (151, 53, 65))
    else:
        mix(tip, (115, 74, 37))
        mix(tip * np.clip(0.95 - 1.74 * rho + 0.37 * grain, 0, 1), (209, 171, 106))
    shade += 0.029 * cloud + 0.023 * crack + 0.026 * grain - 0.092 * crease*fade
    shade += 0.084 * tip * grain - 0.048 * wrinkle * fade
    relief += 0.12 * grain + 0.17 * crack + 0.09 * faint
    relief += -0.28 * crease - 0.15 * wrinkle*fade + 0.18 * torn + 0.28 * halo - 0.57 * node
    roughness += 0.06 * cloud + 0.11 * scuff + 0.29 * tip


def skin(spec, phase, uv, fields, maps):
    _paint(spec, phase, uv, fields, maps, False)


def bud(spec, phase, uv, fields, maps):
    _paint(spec, phase, uv, fields, maps, True)
