"""Acoustic instruments, building toys and sports accessories."""

from ..construction import Block as B
from ..construction import (
    blue,
    green,
    orange,
    purple,
    red,
    rim,
    rod,
    row,
    rubber,
    steel,
    white,
    wood,
    yellow,
)
from .parts import grip, lathe, rounded, shaped, slate, target, tube

_SPECTRUM = (red, orange, yellow, green, blue, purple)


def xylophones(w, d, h, coat, n):
    yield from grip(rounded(coat, w, 0.491 * d, 0.461 * h, corner=0.092))
    yield from row(2, 0.34 * d, B(wood, 0.96 * w, 0.065 * d, 0.16 * h, z=0.461 * h), "y")
    pitch = 0.948 * w / n
    for i in range(n):
        x = pitch * (i - (n - 1) / 2)
        bar = rounded(
            _SPECTRUM[i % 6],
            0.885 * pitch,
            d * (1 - 0.41 * i / n),
            0.302 * h,
            x=x,
            z=0.621 * h,
            corner=0.201,
        )
        if i == 0:
            yield from target(bar, "strike")
        else:
            yield bar
        yield from row(
            2, 0.34 * d, rod(white, "z", 0.077 * h, 0.249 * pitch, x=x, z=0.923 * h), "y"
        )


def thumb_pianos(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.781 * h, corner=0.162), "x")
    yield rod(wood, "z", 0.013 * h, 0.369 * w, y=-0.234 * d, z=0.781 * h)
    yield rod(slate, "z", 0.017 * h, 0.261 * w, y=-0.234 * d, z=0.794 * h)
    # The straight section of every tine runs from 0.888 to 0.918 of the height.
    yield rod(steel, "x", 0.907 * w, 0.109 * h, y=0.177 * d, z=0.781 * h)
    yield B(wood, 0.819 * w, 0.036 * d, 0.109 * h, y=0.28 * d, z=0.781 * h)
    pitch = 0.788 * w / n
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        length = 0.444 * d - 0.214 * abs(x)
        tine = shaped(
            steel,
            0.67 * pitch,
            length,
            0.103 * h,
            (
                (0, 0.719, 0.294, 0.361, 0, -0.34),
                (0.057, 1, 0.294, 0.248, 0, -0.071),
                (0.113, 1, 0.294, 0.237, 0, 0.241),
                (0.91, 1, 0.294, 0.214, 0, 0.241),
                (1, 0.934, 0.294, 0.232, 0, 0.236),
            ),
            x=x,
            y=0.37 * d - length / 2,
            z=0.827 * h,
            axis="y",
        )
        if i == n // 2:
            yield from target(tine, "pluck", (0, -1, -0.68))
        else:
            yield tine
        if i % 3 == 1:
            yield B(
                red,
                0.62 * pitch,
                0.037 * d,
                0.015 * h,
                x=x,
                y=0.179 * d - length * 0.41,
                z=0.917 * h,
            )
    yield B(coat, 0.864 * w, 0.049 * d, 0.089 * h, y=0.28 * d, z=0.911 * h)
    yield from row(2, 0.786 * w, rod(steel, "z", 0.039 * h, 5, y=0.28 * d, z=0.961 * h))


def jingle_sticks(w, d, h, coat, n):
    yield from grip(
        shaped(
            coat,
            0.478 * w,
            0.397 * d,
            h,
            (
                (0, 0.87, 0.781, 0.3),
                (0.077, 1, 1, 0.364),
                (0.77, 0.83, 0.741, 0.404),
                (1, 0.86, 0.829, 0.386),
            ),
            y=-0.3015 * d,
            axis="y",
        ),
        "x",
    )
    yield rounded(coat, 0.252 * w, 0.603 * d, 0.641 * h, y=0.1985 * d, z=0.1795 * h, corner=0.389)
    pitch = 0.57 * d / n
    for i in range(n):
        y = 0.195 * d + (i - (n - 1) / 2) * pitch
        yield rod(steel, "x", w, 0.19 * h, y=y, z=0.405 * h)
        dia = min(h, 0.89 * pitch)
        for x in (-0.324 * w, 0.324 * w):
            disks = lathe(
                steel,
                dia,
                0.102 * w,
                (
                    (0, 0),
                    (0, 0.302),
                    (0.51, 0.655),
                    (0.86, 1),
                    (1, 1),
                    (0.71, 0.549),
                    (0.39, 0.209),
                    (0.39, 0),
                ),
                x=x,
                y=y,
                z=(h - dia) / 2,
                axis="x",
            )
            yield from row(2, 0.129 * w, disks)


def toy_castles(w, d, h, coat, n):
    yield rounded(wood, w, d, 0.08 * h, corner=0.069)
    tower = 0.283 * w
    for x in (-0.351 * w, 0.351 * w):
        yield rod(coat, "z", 0.693 * h, tower, x=x, z=0.08 * h)
        yield rod(wood, "z", 0.059 * h, tower * 1.051, x=x, z=0.733 * h)
        yield lathe(
            red,
            0.298 * w,
            0.208 * h,
            ((0, 0), (0, 1), (0.088, 1), (0.982, 0.132), (1, 0)),
            x=x,
            z=0.792 * h,
        )
        yield B(slate, 0.06 * w, 3, 0.181 * h, x=x, y=1 - tower / 2, z=0.461 * h)
    yield from row(2, 0.396 * w, B(coat, 0.159 * w, 0.344 * d, 0.391 * h, z=0.08 * h))
    yield from grip(B(coat, 0.67 * w, 0.344 * d, 0.148 * h, z=0.471 * h))
    yield from row(n, 0.57 * w / n, B(coat, 0.288 * w / n, 0.327 * d, 0.118 * h, z=0.619 * h))


def brick_plates(w, d, h, coat, n):
    # The underside is hollow, with central bosses between pairs of studs.
    t = min(w / n, d / 2)
    wall = 0.144 * t
    yield from rim(coat, w, d, 0.594 * h, wall)
    yield from grip(B(coat, w, d, 0.166 * h, z=0.594 * h))
    for y in (-d / 4, d / 4):
        yield from row(n, w / n, rod(coat, "z", 0.24 * h, 0.644 * t, y=y, z=0.76 * h))
    insert = lathe(coat, 0.737 * t, 0.594 * h, ((0, 0.731), (0, 1), (1, 1), (1, 0.731), (0, 0.731)))
    yield from row(n - 1, w / n, insert)


def stacking_pyramids(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.104 * h, corner=0.298))
    diameter = min(w, d)
    step = 0.776 * h / n
    yield rod(wood, "z", 0.837 * h, 0.168 * diameter, z=0.104 * h)
    for i in range(n):
        fraction = 0.941 - 0.598 * i / n
        inner = 0.184 / fraction
        ring = lathe(
            _SPECTRUM[i % 6],
            diameter * fraction,
            step,
            (
                (0, inner),
                (0, 0.896),
                (0.113, 0.963),
                (0.334, 1),
                (0.661, 1),
                (0.891, 0.969),
                (1, 0.903),
                (1, inner),
                (0, inner),
            ),
            z=0.104 * h + i * step,
        )
        yield ring
    yield lathe(
        red,
        0.269 * diameter,
        0.118 * h,
        ((0, 0), (0, 0.627), (0.276, 0.957), (0.541, 1), (0.853, 0.721), (1, 0)),
        z=0.882 * h,
    )


def domino_tiles(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.962 * h, corner=0.105, lip=0.077), "x")
    yield B(white, 0.864 * w, 0.019 * d, 0.038 * h, z=0.962 * h)
    pips = []
    if n % 2:
        pips.append((0, 0))
    if n >= 2:
        pips.extend([(-1, 1), (1, -1)])
    if n >= 4:
        pips.extend([(-1, -1), (1, 1)])
    if n == 6:
        pips.extend([(-1, 0), (1, 0)])
    for x, y in pips:
        yield from row(
            2,
            0.5 * d,
            rod(white, "z", 0.019 * h, 0.145 * w, x=0.236 * w * x, y=0.121 * d * y, z=0.962 * h),
            "y",
        )


def skateboards(w, d, h, coat, n):
    # Raised kicktails with a rounded nose, wheel trucks and recessed hubcaps.
    deck = shaped(
        coat,
        0.953 * w,
        d,
        0.328 * h,
        (
            (0, 0.231, 0.321, 0.344, 0, 0.3395),
            (0.029, 0.741, 0.379, 0.453, 0, 0.231),
            (0.083, 0.984, 0.413, 0.461, 0, -0.046),
            (0.133, 1, 0.406, 0.477, 0, -0.297),
            (0.867, 1, 0.406, 0.477, 0, -0.297),
            (0.917, 0.984, 0.413, 0.461, 0, -0.046),
            (0.971, 0.741, 0.379, 0.453, 0, 0.231),
            (1, 0.231, 0.321, 0.344, 0, 0.3395),
        ),
        z=0.672 * h,
        axis="y",
    )
    yield from grip(deck, "x")
    yield from row(
        n, 0.708 * d / n, rounded(rubber, 0.886 * w, 0.627 * d / n, 0.028 * h, z=0.805 * h), "y"
    )
    for y in (-0.316 * d, 0.316 * d):
        yield B(steel, 0.264 * w, 0.104 * d, 0.179 * h, y=y, z=0.493 * h)
        yield rod(steel, "x", 0.457 * w, 0.322 * h, y=y, z=0.201 * h)
        yield rod(steel, "x", 0.874 * w, 0.141 * h, y=y, z=0.225 * h)
        yield from row(2, 0.807 * w, rod(white, "x", 0.176 * w, 0.583 * h, y=y))
        yield from row(2, 0.981 * w, rod(steel, "x", 0.019 * w, 0.272 * h, y=y, z=0.1555 * h))


def table_paddles(w, d, h, coat, n):
    # Use a flared throat where the laminated blade meets the handle.
    length = 0.935 * w
    y = (d - length) / 2
    outline = (
        (0, 0.282, 1, 0.211),
        (0.087, 0.544, 1, 0.249),
        (0.271, 0.882, 1, 0.252),
        (0.451, 1, 1, 0.235),
        (0.652, 0.978, 1, 0.241),
        (0.809, 0.833, 1, 0.241),
        (0.932, 0.558, 1, 0.241),
        (0.998, 0.174, 1, 0.241),
        (1, 0.051, 1, 0.164),
    )
    yield shaped(wood, w, length, 0.232 * h, outline, y=y, z=0.384 * h, axis="y")
    for stock, z in ((coat, 0.616 * h), (rubber, 0.236 * h)):
        yield shaped(stock, 0.973 * w, 0.969 * length, 0.148 * h, outline, y=y, z=z, axis="y")
    length = d - length + 0.031 * w
    handle = shaped(
        wood,
        0.219 * w,
        length,
        h,
        (
            (0, 0.918, 0.879, 0.316),
            (0.088, 1, 1, 0.327),
            (0.618, 0.791, 0.881, 0.373),
            (1, 0.927, 0.761, 0.25),
        ),
        y=(length - d) / 2,
        axis="y",
    )
    yield from grip(handle, "x")
    yield from row(
        n,
        0.673 * length / n,
        B(coat, 0.146 * w, 0.14 * length / n, 0.082 * h, y=0.48 * length - d / 2, z=0.909 * h),
        "y",
    )


def hand_grippers(w, d, h, coat, n):
    center = d / 2 - 0.224 * w
    spring = lathe(
        steel,
        0.448 * w,
        0.913 * h / n,
        (
            (0, 0.703),
            (0, 0.938),
            (0.141, 1),
            (0.859, 1),
            (1, 0.938),
            (1, 0.703),
            (0.86, 0.641),
            (0.14, 0.641),
            (0, 0.703),
        ),
        y=center,
        z=(h - 0.913 * h / n) / 2,
    )
    yield from row(n, 0.913 * h / n, spring, "z")
    for sign in (-1, 1):
        handle = shaped(
            coat,
            0.349 * w,
            0.637 * d,
            h,
            (
                (0, 0.53, 0.779, 0.326, 0.172 * sign, 0),
                (0.074, 0.681, 1, 0.422, 0.1595 * sign, 0),
                (0.692, 0.569, 0.836, 0.443, -0.059 * sign, 0),
                (1, 0.571, 0.847, 0.418, -0.187 * sign, 0),
            ),
            x=sign * 0.3255 * w,
            y=-0.1815 * d,
            axis="y",
        )
        if sign < 0:
            yield from grip(handle, "x")
        else:
            yield from target(handle, "squeeze", (1, 0, 0))
        yield tube(
            steel,
            (sign * 0.263 * w, 0.106 * d, 0.5 * h),
            (sign * 0.189 * w, center, 0.5 * h),
            0.076 * w,
        )
