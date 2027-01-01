"""Small features above or around the grip. All coordinates below are in metres."""

from math import tau

import numpy as np

from .fruit_shape import profile
from .surface_maps import deform, unwrap


def _stem(radius, height, center, angle, reach, ribs):
    # A torn, flared stalk with a short exposed core. Shared by cut petioles,
    # woody squash peduncles and the narrow end of a fig.
    outline = (
        (0, 0),
        (0.91, 0),
        (1, 0.07),
        (0.86, 0.19),
        (0.65, 0.38),
        (0.61, 0.74),
        (0.66, 0.93),
        (0.57, 1),
        (0.38, 0.96),
        (0, 0.95),
    )
    p, f, n, uv, _, _ = unwrap(outline, 24)
    axis = np.array([np.cos(angle), np.sin(angle)])

    def bend(q):
        x, y, t = q.T
        theta = np.arctan2(y, x)
        flutes = np.sin(ribs * theta + t * 0.87)
        width = radius * (1 - 0.11 * (1 + flutes))
        xy = q[:, :2] * width[:, None] + np.outer(reach * (0.7 * t + 0.3 * t**2), axis)
        z = t * height * (1 - 0.044 * x**2 * (1 + flutes))
        return np.column_stack((xy, z)) + center

    deform(p, n, bend, 1)
    return p, f, n, uv


def _vein(count, a, angle):
    return np.cos(count * a + angle + 0.24 * np.sin(3 * a + angle) + 0.17 * np.sin(7 * a - angle))


def _leaf_cap(spec, size, angle):
    # A single thin, folded cap. The lower surface meets the curved shoulder
    # while the outer edge lifts into a different number of lobes per fruit.
    shape = profile(spec)
    r, z = np.asarray(shape[shape.index(max(shape)) :][::-1]).T
    wide = spec.food in ("eggplant", "persimmon")
    count = {"eggplant": 6, "persimmon": 4}.get(spec.food, 5)
    template = (
        (0, 0),
        (0.18, 0.02),
        (0.38, 0.05),
        (0.6, 0.12),
        (0.80, 0.16),
        (0.96, 0.24),
        (1, 0.42),
        (0.96, 0.56),
        (0.78, 0.69),
        (0.60, 0.78),
        (0.42, 0.88),
        (0.27, 0.97),
        (0, 1),
    )
    p, f, n, uv, _, _ = unwrap(template, 96 if wide else 50)

    def bend(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        rho = np.hypot(x, y)
        spoke = _vein(count, a, angle)
        lobe = (0.5 + 0.5 * spoke) ** (1.7 if spec.food == "eggplant" else 0.8)
        width = size * (0.96 + 0.035 * np.cos(a + angle))
        width *= 0.52 + 0.48 * lobe
        if wide:
            width *= 0.92 + 0.05 * np.sin(5 * a + angle) + 0.025 * np.cos(11 * a)
        actual = rho * width
        shoulder = np.interp(actual, r, z)
        if wide:
            curl = (
                min(0.0045, spec.crown_mm * 0.00072) * (0.7 + 0.28 * np.cos(a * 5 + angle)) * rho**3
            )
            seam = (0.00086 * np.exp(29 * (spoke - 1)) - 0.0005) * rho
            seam += 0.00064 * np.sin(13 * a + 6 * rho + angle) * rho**2
            height = 0.0032 * (t - 0.32) + curl + seam
        else:
            height = 0.0012 * (t - 0.6) + 0.0004 * rho**2
        return np.column_stack((x * width, y * width, shoulder + height))

    deform(p, n, bend, 1)
    return p, f, n, uv


def _flower(spec, size, angle):
    """Hollow, pointed remains of the flower at the blossom end of a pomegranate."""
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    shape = (
        (0, -0.34),
        (0.94, -0.34),
        (0.79, -0.13),
        (0.60, 0.04),
        (0.57, 0.23),
        (0.69, 0.54),
        (0.86, 0.92),
        (0.88, 1),
        (0.79, 0.98),
        (0.72, 0.9),
        (0.57, 0.54),
        (0.44, 0.21),
        (0.28, 0.1),
        (0, 0.08),
    )
    p, f, n, uv, _, _ = unwrap(shape, 96)

    def lobes(a):
        ridge = np.cos(spec.ribs * a + 0.31 * np.sin(3 * a) + angle)
        return ((ridge + 1) * 0.5) ** 2.4

    # The tallest sampled tooth defines the declared height, independent of phase.
    top = p[p[:, 2] == 1]
    peak = lobes(np.arctan2(top[:, 1], top[:, 0])).max()

    def bend(q):
        x, y, t = q.T
        tooth = lobes(np.arctan2(y, x)) / peak
        width = size * (1 - 0.14 * (1 - tooth) * t**2)
        z = h + tip * (t - 0.63 * np.maximum(0, t) ** 1.5 * (1 - tooth))
        return np.column_stack((x * width, y * width, z))

    deform(p, n, bend, 1)
    return p, f, n, uv


def _stubs(spec, radius, h, tip, phase):
    # A cluster of severed leaf stalks. Kohlrabi has additional stumps
    # running down the swollen stem, just above the maximum diameter.
    garden = spec.food == "kohlrabi"
    r = radius * (0.093 if garden else 0.109)
    for i in range(8 if garden else 6):
        a = phase + i * 2.4
        distance = 0.0 if i == 0 else radius * (0.184 + 0.046 * np.cos(a * 3))
        start = (np.cos(a) * distance, np.sin(a) * distance, h * 0.887)
        end = h + tip * (1 if not i else 0.65 + 0.29 * np.sin(7.8 * i))
        yield _stem(r, end - start[2], start, a, radius * (0.036 if not i else 0.146), 5)
    if garden:
        for i in range(7):
            a = phase + i * 2.4
            distance = radius * (0.54 + 0.085 * np.sin(a * 1.6))
            start = (np.cos(a) * distance, np.sin(a) * distance, h * 0.61)
            yield _stem(
                radius * 0.108,
                h * (0.28 + 0.043 * np.cos(2 * a)),
                start,
                a,
                radius * (0.35 + 0.09 * np.sin(2 * a)),
                4,
            )


def crown(spec, part, angle):
    radius = spec.diameter_mm / 2000
    size, _ = part.size
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    pieces = []
    if spec.food == "pomegranate":
        pieces.append(_flower(spec, size, angle))
    elif spec.food in ("beetroot", "radish", "kohlrabi"):
        pieces.extend(_stubs(spec, radius, h, tip, angle))
    else:
        if spec.food not in ("fig", "butternut_squash"):
            pieces.append(_leaf_cap(spec, size, angle))
        widths = {"eggplant": 0.176, "persimmon": 0.124, "butternut_squash": 0.197, "fig": 0.163}
        stalk = radius * widths.get(spec.food, 0.077)
        base = profile(spec)[-1][1] - 0.0015
        reach = min(size - stalk, 0.37 * tip)
        pieces.append(_stem(stalk, h + tip - base, (0, 0, base), angle, reach, 6))
    points, triangles, normals, coords = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(x) for x in points[:-1]])
    faces = np.vstack([f + i for f, i in zip(triangles, offsets, strict=True)])
    v, u = np.mgrid[0:64, 0:96]
    ridges = 0.063 * np.sin(21 * u * tau / 96 + 0.3 * v) + 0.066 * np.sin(
        9 * u * tau / 96 + 0.04 * v
    )
    rgb = (0.96 + ridges - 0.23 * v / 64)[..., None] * np.asarray(part.finish.rgb)
    if spec.food == "pomegranate":
        rgb[:19] *= 0.52
        rgb[19:24] *= [0.94, 1.4, 1.06]
    else:
        rgb[:4] = (199, 180, 106) if spec.food != "eggplant" else (169, 181, 96)
    if spec.food in ("persimmon", "eggplant"):
        # Keep the pale torn stalk separate from the blade of each sepal.
        count = 4 if spec.food == "persimmon" else 6
        a = (u + 0.5) * tau / 96
        midrib = _vein(count, a, angle)
        edge = np.exp(-0.5 * ((v - 33) / 3) ** 2)
        minor = np.exp(9 * (np.cos(1.33 * v - 6 * midrib) - 1))
        veins = 0.31 * np.exp(34 * (midrib - 1)) + 0.12 * minor
        leaf = (0.88 + veins + 0.11 * midrib + 0.7 * ridges)[..., None] * part.finish.rgb
        leaf += edge[..., None] * np.array([32, 14, 6])
        rgb = np.vstack((leaf, rgb))
        coords[0][:, 1] = 0.51 + 0.48 * coords[0][:, 1]
        coords[1][:, 1] = 0.01 + 0.48 * coords[1][:, 1]
    return (
        np.vstack(points) - part.center,
        faces,
        np.vstack(normals),
        np.vstack(coords),
        (np.uint8(np.clip(rgb, 0, 255)), None, None),
    )
