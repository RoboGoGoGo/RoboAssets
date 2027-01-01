"""Visible apple shoulders, blossom end, lenticels and stalk at native scale."""

from math import tau

import numpy as np

from .surface_maps import deform, unwrap


def apple(points, spec, size, phase):
    """Five unequal lobes, leaving the nominal contact ring and supporting tips intact."""
    radius, height = size
    x, y, z = points.T
    a = np.arctan2(y, x) + phase
    t = z / height + 0.5
    rho = np.hypot(x, y) / radius
    # The front and rear extrema and both side contacts lie on the widest
    # ring. Taper away from that ring smoothly, without a crease at the axes.
    free = 1 - np.exp(-18 * (1 - rho) - 0.9 * np.sin(2 * (a - phase)) ** 2)
    angle = 5 * a + 0.37 * np.sin(2 * a + t) + 0.26 * np.cos(3 * a) - 0.5 * t
    valleys = (0.5 + 0.5 * np.cos(angle)) ** 1.35
    basal, shoulder, taper, tilt = {
        "lunch_apple": (0.049, 0.036, 0.058, 0.031),
        "gala": (0.024, 0.019, 0.012, 0.020),
        "green_apple": (0.017, 0.014, 0.006, 0.012),
        "orchard": (0.019, 0.023, 0.023, 0.018),
    }[spec.key]
    foot = np.exp(-(((rho - 0.47) / 0.31) ** 2)) * (1 - t) ** 6
    rim = t**6 * np.exp(-(((rho - 0.52) / 0.42) ** 2))
    # Keep several separate tips on the board and raise the valleys between.
    scallops = np.clip(1.3 * valleys - 0.18, 0, 1)
    lift = basal * scallops * foot * (1 - np.exp(-24 * rho**2))
    dip = rim * rho * (shoulder * valleys + tilt * (1 + np.sin(a - t)))
    z = z + height * free * (lift - dip)
    grooves = (basal * (1 - t) ** 3 + shoulder * t**3) * valleys
    cheeks = 0.011 * (1 + np.cos(a + 1.1 * t)) + 0.005 * (1 + np.sin(3 * a - t))
    scale = 1 - free * (grooves + taper * (1 - t) ** 3 + cheeks)
    return np.column_stack((x * scale, y * scale, z))


def _lenticels(spec, rho, count, radius):
    """Scatter pores by surface area with sizes in mm. Wrap across the UV cut."""
    h, w = rho.shape
    rng = np.random.default_rng(131 * spec.mass_g + ord(spec.key[0]))
    x, y, size, tone, keep = rng.random((5, count))
    x, y = x * w, y * h
    r = rho[y.astype(int), 0]
    # Meridians converge at both ends. Reduce the number of spots there.
    use = keep < r
    x, y, r = x[use, None], y[use, None], np.maximum(r[use, None], 0.42)
    spread = radius * (0.62 + 0.72 * size[use, None])
    i, j = np.mgrid[-5:6, -5:6].reshape(2, -1)
    col, row = x.astype(int) + i, y.astype(int) + j
    dx = (col + 0.5 - x) * (np.pi * spec.diameter_mm / w) * r
    dy = (row + 0.5 - y) * (np.pi * (spec.diameter_mm + spec.body_mm) / (4 * h))
    squared = (dx**2 + dy**2) / spread**2
    strength = 0.38 + 0.62 * tone[use, None]
    dot, halo = np.zeros_like(rho), np.zeros_like(rho)
    indices = np.clip(row, 0, h - 1), col % w
    np.maximum.at(dot, indices, np.exp(-squared) * strength)
    np.maximum.at(halo, indices, np.exp(-0.31 * squared) * strength)
    return dot, halo


def apple_skin(spec, phase, coordinates, fields, maps):
    """Each cultivar has its own ground color, blush, wax and cork distribution."""
    z, r, a, v = coordinates
    cloud, speck, pore, grain, noise = fields
    tint, shade, roughness, relief = maps

    def mix(weight, rgb):
        tint[:] += np.clip(weight, 0, 1)[..., None] * (np.asarray(rgb) - tint)

    light = 0.5 + 0.5 * np.cos(a + phase + 0.37 * z)
    fibres = noise(105, 5)
    fine = noise(192, 15)
    wash = noise(6, 3)
    shoulder = z**6 * (1 - 0.7 * r)
    if spec.key == "lunch_apple":
        # Red Delicious-type blush. Most of the yellow ground is hidden.
        tint[:] = (92, 11, 32)
        mix(0.15 + 0.39 * light + 0.082 * wash + 0.026 * fibres, (183, 25, 29))
        mix(0.25 * shoulder + 0.017 * fibres + 0.015 * cloud, (223, 99, 37))
        roughness *= 0.91
    elif spec.key == "gala":
        # Broken streaks converge at both sockets. Pale streaks have unequal
        # width and a fine texture within the broader red stripes.
        tint[:] = (153, 18, 20)
        stripes = 0.13 * noise(62, 5) + 0.085 * fibres + 0.070 * fine
        gold = 0.095 + 0.083 * np.cos(a + phase) + 0.080 * wash + 0.070 * cloud
        mix(0.28 + 0.17 * speck + 0.063 * grain, (211, 42, 19))
        mix(gold + stripes + 0.23 * shoulder, (255, 152, 57))
        mix(0.21 * shoulder + 0.045 * fibres * z**3, (245, 203, 93))
        shade += 0.044 * pore + 0.028 * grain
    elif spec.key == "green_apple":
        tint[:] = (128, 164, 28)
        mix(0.095 + 0.26 * light + 0.086 * cloud + 0.056 * speck, (185, 205, 57))
        mix(0.073 - 0.060 * fine + 0.060 * pore, (229, 241, 156))
        mix(0.29 * shoulder, (201, 175, 44))
        roughness *= 0.96
    else:
        tint[:] = (236, 196, 56)
        mix(0.25 * light + 0.16 * cloud + 0.055 * fine, (249, 173, 65))
        mix(0.23 * z**5 + 0.14 * (1 - light) + 0.066 * wash, (167, 180, 54))
        shade += 0.023 * speck
        roughness += 0.043 * speck

    if spec.key == "orchard":
        dots, halo = _lenticels(spec, r, 470, 0.345)
        mix(0.44 * halo, (249, 238, 147))
        mix(1.04 * dots, (81, 49, 26))
    else:
        dots, halo = _lenticels(spec, r, 1950 if spec.key == "gala" else 1260, 0.26)
        mix(0.12 * halo, (234, 181, 113) if spec.color == "red" else (188, 215, 98))
        mix(
            (0.92 if spec.key == "gala" else 0.61) * dots,
            (248, 203, 145) if spec.color == "red" else (242, 249, 198),
        )
    roughness += 0.09 * halo - 0.033 * wash
    relief += 0.08 * dots - 0.032 * halo + 0.016 * fine
    # Dry five-pointed calyx remnant underneath and cork radiating from the stalk.
    top = v > 0.5
    socket = np.where(top, 0.24, 0.12)
    russet = np.clip(1.5 - r / socket + 0.13 * cloud + 0.11 * fibres, 0, 1)
    mix(0.66 * russet, (149, 105, 50))
    # Unequal dried sepal tips have papery margins and a dark centre.
    curl = 5 * (a + phase) + 4 * r + 0.47 * np.cos(3 * a) + 0.29 * fibres
    petal = 0.058 + (0.076 + 0.03 * np.cos(a + phase)) * np.clip(np.cos(curl), 0, 1) ** 3
    edge = r / (np.where(top, 0.063, petal) * np.clip(1 + 0.12 * speck, 0.6, 1.4))
    scar = np.clip((1.04 - edge) * 12, 0, 1)
    mix(scar, (63, 38, 20))
    mix(scar * (0.26 * pore + edge**2 * 0.6), (179, 117, 49))
    relief += 0.18 * scar * (1 + 0.65 * speck) + 0.12 * russet * pore
    roughness += 0.27 * russet
    shade += (0.025 if spec.key == "gala" else 0.011) * fibres + 0.018 * fine - 0.18 * russet


def stalk(spec, part, phase):
    """Short woody stalk with an irregular cut tip and a slight bend."""
    radius, length = part.size
    r = min(radius * 0.265, 0.00163)
    profile = (
        (0, 0),
        (1.15, 0),
        (1.32, 0.035),
        (1.11, 0.13),
        (0.90, 0.27),
        (0.79, 0.43),
        (0.76, 0.58),
        (0.79, 0.72),
        (0.87, 0.84),
        (1.10, 0.93),
        (1.03, 0.98),
        (0.88, 1),
        (0, 1),
    )
    path = tuple((x * r, (t - 0.5) * length) for x, t in profile)
    xyz, faces, normals, uv, *_ = unwrap(path, 24)

    def bend(p):
        x, y, z = p.T
        t = z / length + 0.5
        a = np.arctan2(y, x)
        amount = (0.55 + 0.10 * np.sin(phase)) * np.maximum(0, t) ** 1.4
        lean = radius * (amount + 0.23 * np.sin(1.7 * np.pi * t))
        angle = phase + 0.79 * t + 0.23 * np.sin(np.pi * t)
        uneven = 1 + 0.092 * np.cos(3 * a + 3 * t) + 0.050 * np.sin(7 * a + 4 * t)
        z = z - length * t**11 * 0.026 * (1 + np.cos(a + phase)) * np.hypot(x, y) / r
        return np.column_stack(
            (x * uneven + lean * np.cos(angle), y * uneven + lean * np.sin(angle), z)
        )

    deform(xyz, normals, bend, radius)
    v, u = np.mgrid[0:96, 0:64]
    rng = np.random.default_rng(spec.mass_g)
    grain = rng.normal(size=u.shape)
    ridge = 0.14 * np.sin(17 * u * tau / 64 + v * 0.022) + 0.07 * grain
    color = (143, 110, 33) if spec.key == "gala" else (98, 66, 33)
    rgb = (1 + ridge - v * 0.002)[..., None] * color
    rgb[:6] = (0.94 + 0.14 * grain[:6])[..., None] * [154, 116, 72]
    return xyz, faces, normals, uv, (np.uint8(np.clip(rgb, 0, 255)), None, None)
