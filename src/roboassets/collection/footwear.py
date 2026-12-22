"""Shoe profiles with a padded opening, outsole, tread and crossed lacing."""

import numpy as np

from .forms import _strip


def _outline():
    t = np.arange(72) * np.pi / 36
    x, y = np.cos(t), np.sin(t)
    # Narrow heel, medial waist and asymmetric forefoot.
    half = np.interp(x, [-1, -0.74, -0.31, 0.18, 0.54, 0.87, 1], [44, 48, 43, 53, 57, 52, 39])
    width = half * np.sign(y) * np.abs(y) ** 0.61
    spring = 15 * np.maximum(0, (x - 0.5) * 2) ** 2 + 6 * np.maximum(0, -3 * (x + 0.69)) ** 2
    return x, y, width, spring


def _sole(offset, h, scale):
    x, y, width, spring = _outline()
    rings = []
    for s, z in [(0.92, 0), (0.985, 0.06), (1, 0.26), (1, 0.79), (0.988, 0.96), (0.96, 1)]:
        rings.append(
            np.c_[145 * scale * s * x, width * scale * s + 3 * y * y, offset + z * h + spring]
        )
    return _strip(rings, ends=True)


def _sections(base, height):
    x, y, width, spring = _outline()
    ankle = base + height - 11 * np.sin(np.pi * x) - 7 * y * y
    rings = [
        np.c_[139 * x, width * 0.94 + 2 * y * y, base + spring - 6],
        np.c_[141 * x, width * 0.97 + 2 * y * y, base + spring + 5],
        np.c_[136 * x - 2, width * 0.97, base + spring * 0.62 + 19 - 5 * x],
        np.c_[121 * x - 13, width * 0.93, base + 34 - 11 * x + 8 * x * x],
        np.c_[100 * x - 30, width * 0.88, base + 51 - 16 * x],
        np.c_[79 * x - 49, 44 * y, base + 63 - 8 * x],
        np.c_[58 * x - 68, 44 * y, ankle * 0.79 + (base + 58) * 0.21],
        np.c_[52 * x - 77, 41 * y, ankle - 3],
        np.c_[46 * x - 77, 37 * y, ankle + 2],
        np.c_[41 * x - 77, 31 * y, ankle - 1],
        np.c_[39 * x - 77, 29 * y, ankle - 10],
        np.c_[37 * x - 77, 27 * y, 0 * x + base + 33],
        np.c_[31 * x - 77, 24 * y, 0 * x + base + 11],
    ]
    return np.array(rings)


def _upper(base, height):
    return _strip(_sections(base, height), ends=True)


def _tongue(stops):
    # Crown each row of the tongue beneath the two rows of eyelets.
    rings = []
    for x, z, nx, nz in stops:
        rings.append(
            [
                (x + h * nx, y, z + h * nz)
                for y, h in [
                    (-24, -6),
                    (-24, 1),
                    (-18, 3),
                    (0, 5),
                    (18, 3),
                    (24, 1),
                    (24, -6),
                    (0, -9),
                ]
            ]
        )
    return _strip(rings, ends=True)


def shoe(m, style):
    skate = style == "skate"
    boot = style == "boot"
    upper, sole, trim, lace, height = {
        "runner": ("navy", "white", "467da8", "d2dde0", 76),
        "boot": ("leather", "362920", "hide", "cb953a", 118),
        "skate": ("white", "bf9064", "c9dadd", "92cecd", 161),
    }[style]
    base = 93 if skate else 34
    if not skate:
        for i in range(-5, 6):
            x = 23 * i
            for side in (-1, 1):
                m.box("rubber", x, 20 * side, 4 + 0.00000006 * x**4, 15, 30, 8, 2)
    m.sculpt("rubber", _sole, base - 27, 8, 1)
    m.sculpt(sole, _sole, base - 21, 21, 1.01)
    m.sculpt(trim, _sole, base - 4, 6, 0.98)
    m.sculpt(upper, _upper, base, height)
    m.cylinder("hide", -76, 0, base + 14, 23, 4)
    m.tube(
        trim,
        6,
        *[
            (-77 + 47 * x, 35 * y, base + height - 11 * np.sin(np.pi * x) - 7 * y * y)
            for x, y in zip(*_outline()[:2], strict=True)
        ],
        closed=True,
    )
    sections = _sections(base, height)
    for side in (-1, 1):

        def seam(indices, sign=side):
            return [sections[row, index * sign] for row, index in indices]

        m.hose(
            trim,
            2.6,
            *seam([(7, 30), (6, 28), (5, 26), (4, 24), (3, 22), (2, 20), (2, 17)]),
            steps=1,
        )
        m.hose(trim, 1.6, *seam([(1, 12), (2, 11), (3, 9), (3, 7), (4, 4), (4, 0)]), steps=1)
    # Sample the actual upper at each eyelet instead of assuming a fixed ramp.
    profile = []
    for ring in sections[3:9]:
        quarter = ring[:19]
        j = np.argmax(quarter[:, 1] >= 20)
        p, q = quarter[j - 1 : j + 1]
        profile.append((p + (q - p) * (20 - p[1]) / (q[1] - p[1]))[[0, 2]])
    profile = np.array(profile)
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(profile, axis=0), axis=1))]
    t = np.linspace(51, distance[-1] - 3, 10 if skate else 8 if boot else 7)
    xs, zs = [np.interp(t, distance, v) for v in profile.T]
    dx, dz = np.gradient(xs), np.gradient(zs)
    length = np.hypot(dx, dz)
    stops = np.column_stack([xs, zs, dz / length, -dx / length])
    m.sculpt("hide" if boot else trim, _tongue, stops)
    for a, b in zip(stops, stops[1:], strict=False):
        x, z, nx, nz = a
        for side in (-1, 1):
            eye = (x + nx * 3, side * 20, z + nz * 3)
            m.ring(
                "brass" if boot else "chrome", *eye, 4.1, 3, 2.2, "x" if nx > 0.7 else "z", sides=20
            )
            xx, zz, nnx, nnz = b
            lip = 9 + side * 1.6
            m.hose(
                lace,
                1.85,
                eye,
                (x + nx * lip, side * 12, z + nz * lip),
                (xx + nnx * lip, -side * 12, zz + nnz * lip),
                (xx + nnx * 3, -side * 20, zz + nnz * 3),
                steps=2,
                sides=9,
            )
    m.hose(
        trim,
        4,
        (-123, 0, base + height - 14),
        (-146, 0, base + height + 21),
        (-123, 0, base + height + 8),
        (-116, 0, base + height - 7),
    )
