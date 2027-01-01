"""Two kitchen eggplants with distinct shoulders, bent necks and folded calyces."""

from math import tau

import numpy as np

from .fruit_shape import profile
from .fruit_skin import pigment, smooth, spots
from .surface_maps import deform, unwrap


def _lean(spec, t):
    # The long neck turns above the grip. Follow its centre through
    # the calyx and the stalk so the pieces stay together.
    long = spec.key == "violet_eggplant"
    amount = 0.205 if long else -0.092
    portion = np.maximum(0, (t - 0.43) / 0.57)
    return amount * portion**2 * (1.55 - 0.55 * portion)


def bend(points, spec, size, phase):
    radius, height = size
    x, y, z = points.T
    a, r = np.arctan2(y, x), np.hypot(x, y) / radius
    t = z / height + 0.5
    free = 1 - np.exp(-9 * (1 - r) - 0.76 * np.sin(2 * a) ** 2)
    rib = 0.5 + 0.5 * np.sin(spec.ribs * a + phase + 2.4 * t + 0.65 * np.cos(3 * a))
    crease = spec.depth * rib**2 * (1 + 1.8 * (1 - t) ** 6)
    scale = 1 - free * (crease + 0.014 * (1 + np.sin(a - 4 * t)) + 0.013 * np.cos(a + t) ** 2)
    lean = _lean(spec, t) * radius
    z = z - height * 0.009 * free * t**5 * r * rib
    return np.column_stack((x * scale + lean, y * scale + 0.27 * lean, z))


def skin(spec, phase, coordinates, fields, maps):
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps
    mix = pigment(tint)
    long = spec.key == "violet_eggplant"
    bands = noise(91, 6) + 0.21 * noise(144, 9)
    blush = 0.28 + 0.17 * np.cos(a + phase - z) + 0.19 * z + 0.09 * cloud + 0.04 * bands
    tint[:] = (75, 20, 86) if long else (19, 12, 30)
    mix(blush, (143, 49, 150) if long else (50, 30, 54))
    mix((1 - z) ** 6, (114, 37, 114) if long else (39, 20, 44))
    # Thin lighter longitudinal streaks and a pale strip protected from
    # light near the stalk. Most of the surface retains a high gloss.
    mix(np.clip(bands - 0.95, 0, 1) * (0.13 if long else 0.041), (185, 116, 171))
    pale = np.clip(19 * (z - 0.904) + 0.34 * cloud + 0.19 * bands, 0, 1)
    mix(0.72 * pale, (207, 184, 186) if long else (134, 148, 78))
    fleck, rim = spots(spec, r, 210, 0.29)
    mix(0.41 * fleck, (209, 168, 106))
    tip = (v < 0.5) & (r < 0.048 + 0.007 * speck + 0.006 * grain)
    mix(tip, (111, 71, 40))
    mix((v < 0.5) & (r < 0.025), (69, 32, 33))
    roughness += 0.21 * rim + 0.24 * pale + 0.25 * tip - 0.048 * r
    relief += 0.053 * fleck + 0.021 * bands - 0.18 * tip
    shade += 0.018 * bands + 0.017 * speck


def _sepals(spec, phase):
    """Wrap separate fleshy blades around the surface from stem to shoulder."""
    radius, h = spec.diameter_mm / 2000, spec.body_mm / 1000
    contour = profile(spec)
    path = np.array(smooth(contour[contour.index(max(contour)) :][::-1]))
    ds = np.linalg.norm(np.diff(path, axis=0), axis=1)
    arc = np.cumsum(np.r_[0, ds])
    dr, dz = np.gradient(path, arc, axis=0).T
    outline = (
        (0, 0),
        (0.078, 0.041),
        (0.153, 0.112),
        (0.211, 0.21),
        (0.232, 0.312),
        (0.225, 0.42),
        (0.188, 0.53),
        (0.153, 0.61),
        (0.116, 0.68),
        (0.102, 0.74),
        (0.071, 0.81),
        (0.05, 0.87),
        (0.031, 0.93),
        (0.02, 0.97),
        (0, 1),
    )
    long = spec.key == "violet_eggplant"
    count = 5 if long else 6
    for i in range(count):
        angle = phase + tau * i / count + 0.12 * np.sin(i * 13.4)
        up = 0.5 + 0.5 * np.sin(i * 10.3 + phase)
        reach = (0.73 - 0.148 * up) * radius
        if long:
            reach -= max(0, np.cos(angle)) * 0.092 * radius
        length = np.interp(reach, path[:, 0], arc)
        p, f, n, uv, *_ = unwrap(outline, 20)

        def wrap(q, angle=angle, up=up, length=length):
            x, y, t = q.T
            s = 0.045 * radius + t * (length - 0.045 * radius)
            radial = np.interp(s, arc, path[:, 0])
            height = np.interp(s, arc, path[:, 1])
            # Inner edge buried in the shoulder, outer edge gently curled.
            rib = 0.028 * np.exp(-320 * x**2)
            lift = 0.019 + 0.077 * t**5 * up + 0.021 * np.sin(angle * 5 + 3 * t) * t
            offset = radius * (lift + 0.29 * y + rib - 0.19 * np.abs(x))
            azimuth = angle + x * radius / (radial + 0.054 * radius)
            azimuth += 0.19 * t * np.cos(5 * angle - 2.8 * t)
            radial -= offset * np.interp(s, arc, dz)
            height += offset * np.interp(s, arc, dr)
            xyz = np.column_stack(
                (np.cos(azimuth) * radial, np.sin(azimuth) * radial, height - h / 2)
            )
            return bend(xyz, spec, (radius, h), phase) + (0, 0, h / 2)

        deform(p, n, wrap, 1.0)
        uv[:, 1] = 0.02 + uv[:, 1] * 0.65
        yield p, f, n, uv


def _stalk(spec, phase):
    radius = spec.diameter_mm / 2000
    h, tip = spec.body_mm / 1000, spec.crown_mm / 1000
    p, f, n, uv, *_ = unwrap(
        (
            (0, 0),
            (1, 0),
            (1.04, 0.14),
            (0.91, 0.27),
            (0.75, 0.38),
            (0.63, 0.53),
            (0.55, 0.73),
            (0.52, 0.95),
            (0.49, 1),
            (0.36, 0.995),
            (0, 0.98),
        ),
        36,
    )
    width = radius * (0.247 if spec.key == "violet_eggplant" else 0.208)
    lean = radius * _lean(spec, 1)
    base = h - 0.004

    def curve(q):
        x, y, t = q.T
        a = np.arctan2(y, x)
        scale = width * (0.93 + 0.091 * np.cos(6 * a + t) + 0.036 * np.cos(11 * a))
        lateral = lean * (1 + 0.78 * t**2) + 0.067 * radius * t * np.cos(phase)
        z = base + t * (tip + h - base) + width * t**7 * 0.18 * x
        return np.column_stack((x * scale + lateral, y * scale + 0.27 * lean + 0.13 * tip * t, z))

    deform(p, n, curve, 1.0)
    p[:, 2] += h + tip - p[:, 2].max()
    uv[:, 1] = np.interp(uv[:, 1], (0, uv[np.argmax(p[:, 2]), 1], 1), (0.70, 0.948, 0.99))
    return p, f, n, uv


def crown(spec, part, phase):
    pieces = [*_sepals(spec, phase), _stalk(spec, phase)]
    points, faces, normals, uv = zip(*pieces, strict=True)
    offsets = np.cumsum([0] + [len(p) for p in points[:-1]])
    triangles = np.vstack([f + start for f, start in zip(faces, offsets, strict=True)])
    v, u = np.mgrid[0:192, 0:128]
    t, a = 1 - (v + 0.5) / 192, (u + 0.5) * tau / 128
    vein = np.exp(-48 * np.cos(a) ** 2) * (t < 0.69)
    fibers = 0.07 * np.sin(15 * a + 3.8 * t) + 0.042 * np.sin(39 * a - 2.7 * t)
    grain = np.random.default_rng(spec.mass_g).standard_normal(t.shape)
    tone = 0.86 + 0.15 * np.sin(5 * t) + 0.19 * vein + fibers + 0.088 * grain
    color = tone[..., None] * (92, 116, 43)
    mix = pigment(color)
    mix(0.78 * t**2 * (t < 0.69) + 0.24 * (t >= 0.69), (112, 138, 67))
    mix(t > 0.953, (198, 178, 121))
    return (
        np.vstack(points) - part.center,
        triangles,
        np.vstack(normals),
        np.vstack(uv),
        (np.uint8(np.clip(color, 0, 255)), None, None),
    )
