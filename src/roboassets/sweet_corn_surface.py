"""Husked sweet corn. One kernel grid controls the mesh and the registered maps."""

from math import tau

import numpy as np

from .fruit_skin import pigment

# Approximate kernel lengths along a complete ear, including the clipped stalk.
_LENGTHS = {"tapered_ear": 38, "filled_ear": 35, "pearl_ear": 40}


def grid(spec, profile, coarse):
    """Keep the exact contact ring and sample the lobes on either side of it."""
    arc = np.array(profile)
    pitch = 0.0011 if coarse else 0.00059
    count = np.ceil(np.linalg.norm(np.diff(arc, axis=0), axis=1) / pitch).astype(int)
    bands = [
        np.linspace(a, b, n, endpoint=False)
        for a, b, n in zip(arc[:-1], arc[1:], count, strict=True)
    ]
    return tuple(map(tuple, np.vstack((*bands, arc[-1])))), spec.ribs * (6 if coarse else 10)


def _kernels(spec, a, t, rho, phase):
    """Gentle bend, paired rows, staggered transverse seams and crowded tips."""
    f = t - spec.grip_height_mm / spec.body_mm
    col = a * (spec.ribs / tau)
    # Keep kernel centres on both grip points. The stagger moves with the ear.
    if spec.ribs % 4:
        col += 0.5 * np.sin(a) ** 2
    col += 0.12 * np.sin(2 * a) * np.cos(5 * a - phase + 9 * t)
    col += f * (0.39 + 0.3 * np.sin(a + phase) + 0.17 * np.sin(4 * a - 12 * t))
    row = _LENGTHS[spec.shape] * f + 1.2 * f**3 + 1.1 * t**15
    # Adjacent files of kernels grow to different lengths. Drift along the
    # whole file and change the offset rapidly across its sides.
    rng = np.random.default_rng(713 * spec.ribs + spec.body_mm)
    bands = rng.uniform(-1, 1, (spec.ribs, 3))
    left = np.floor(col).astype(int)
    side = np.clip((col - left - 0.26) / 0.48, 0, 1)
    w = side * side * (3 - 2 * side)

    def advance(i):
        v = bands[i % spec.ribs]
        return (
            0.37 * v[..., 0]
            + 0.35 * np.sin(16 * t + 6 * v[..., 1])
            + 0.10 * np.cos(54 * t + 6 * v[..., 2])
        )

    drift = advance(left) * (1 - w) + advance(left + 1) * w
    row += drift * (1 - np.exp(-415 * f**2))
    row += 0.068 * np.sin(2 * a) * np.cos(3 * a - 7 * t - phase)
    row += 0.078 * np.sin(4 * a) * np.cos(37 * t + a)
    col += 0.049 * np.sin(3 * row + a) * np.sin(2 * a)
    x = np.sin(np.pi * col) ** 2
    y = np.sin(np.pi * row) ** 2
    groove = 1 - (1 - x**4) * (1 - y**5)
    dent = 0.30 * x + 0.14 * y + 0.5 * groove + 0.34 * x**4 + 0.22 * x * y
    extent = np.clip((rho - 0.06) * 3.2, 0, 1)
    # A ring of dry stem remains below the round bottom kernels.
    cut = {"tapered_ear": 0.033, "filled_ear": 0.026, "pearl_ear": 0.041}[spec.shape]
    edge = t - cut + 0.006 * np.sin(4 * a + phase) + 0.003 * np.cos(9 * a)
    ear = np.clip(0.5 + edge * 68, 0, 1) * extent
    return col, row, dent, groove, ear


def bend(points, spec, size, phase):
    r, h = size
    x, y, z = points.T
    a, t, rho = np.arctan2(y, x), z / h + 0.5, np.hypot(x, y) / r
    _, _, dent, _, ear = _kernels(spec, a, t, rho, phase)
    scale = 1 - 0.00103 / r * dent * ear
    scale -= 0.036 * (1 - ear) * rho * np.sin(4 * a + phase) ** 2
    bow = (t - spec.grip_height_mm / spec.body_mm) ** 2
    offset = 0.28 * r * (1 - rho) * bow
    return np.column_stack(
        (x * scale + offset * np.cos(phase), y * scale + offset * np.sin(phase), z)
    )


def skin(spec, phase, coords, fields, maps):
    t, rho, a, _ = coords
    _, _, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    col, row, dent, groove, ear = _kernels(spec, a, t, rho, phase)
    rng = np.random.default_rng(spec.mass_g)
    cells = rng.random((spec.ribs, 64, 2))
    white, warm = cells[
        np.rint(col).astype(int) % spec.ribs, np.rint(row).astype(int) % 64
    ].transpose(2, 0, 1)
    if spec.color == "bicolor":
        mix(white < 0.32, (242, 231, 199))
    mix(0.16 * warm, (255, 234, 178))
    mix(0.15 * (1 - warm), (240, 164, 61) if spec.color != "white" else (211, 193, 151))
    mix(0.32 * t**8, (242, 224, 167))
    veins = noise(117, 8) + 0.7 * grain
    mix(1 - ear, (234, 217, 157))
    mix((1 - ear) * (t < 0.2), (174, 169, 101))
    mix((1 - ear) * np.clip(1.5 - 40 * t, 0, 1), (213, 197, 148))
    mix((1 - ear) * 0.37 * veins, (129, 105, 55))
    shade *= 1 - ear * (0.12 * dent + 0.11 * groove)
    shade += (1 - ear) * (0.055 * veins + 0.037 * pore)
    relief += (1 - ear) * 0.24 * veins - ear * (0.73 * dent + 0.36 * groove)
    roughness -= 0.20 * ear
