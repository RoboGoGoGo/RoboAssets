"""Rigid wooden playsets with a passable gate and a grip across its lintel."""

from ..construction import Block as B
from ..construction import blue, red, rod, row, teal, white, wood, yellow
from .parts import amber, grip, lathe, rounded, shaped, slate, tube


def _gate(w, d, h, stock, count, y=0, *, depth=0.31):
    # Separate jambs from the curved spandrels. Their L1 contact boxes
    # leave a clear rectangular passage from front to back below the arch.
    t = depth * d
    for side in (-1, 1):
        x = side * 0.18 * w
        yield B(stock, 0.14 * w, t, 0.21 * h, x, y, 0.07 * h)
        yield B(wood, 0.15 * w, t + 2, 0.025 * h, x, y, 0.255 * h)
        # The outside edge stays vertical. The opening narrows at the crown.
        stations = [
            (z, span, 1, 0.035, side * (1 - span) / 2, 0)
            for z, span in ((0, 0.56), (0.38, 0.59), (0.7, 0.685), (0.9, 0.8), (1, 1))
        ]
        yield shaped(stock, 0.25 * w, t, 0.12 * h, stations, side * 0.125 * w, y, 0.28 * h)
    yield from grip(B(stock, 0.52 * w, t + 2, 0.1 * h, y=y, z=0.4 * h))
    yield B(wood, 0.5 * w, t + 4, 0.025 * h, y=y, z=0.5 * h)
    pitch = 0.46 * w / count
    yield from row(
        count,
        pitch,
        B(stock, 0.57 * pitch, 0.11 * d, 0.065 * h, y=y - t / 2 + 0.055 * d, z=0.525 * h),
    )


def _window(x, front, z, span, height):
    """A dark inset with a projecting sill and hood."""
    yield B(slate, span, 1.6, height, x, front - 0.55, z)
    for level in (z - 0.06 * height, z + height):
        yield B(wood, span * 1.36, 3, height * 0.075, x, front - 1, level)


def _hip(stock, x, y, z, w, d, h, ridge=0.42):
    return shaped(
        stock, w, d, h, ((0, 1, 1, 0.07), (0.1, 1, 1, 0.07), (1, ridge, 0.095, 0.18)), x, y, z
    )


def _spire(stock, x, y, z, diameter, h):
    yield rod(white, "z", 0.09 * h, diameter, x, y, z)
    yield lathe(
        stock,
        diameter,
        0.84 * h,
        ((0, 0), (0, 1), (0.08, 1), (0.22, 0.78), (0.94, 0.105), (1, 0.09), (1, 0)),
        x,
        y,
        z + 0.09 * h,
    )
    yield rod(yellow, "z", 0.07 * h, 0.14 * diameter, x, y, z + 0.93 * h)


def _harbor(w, d, h, coat):
    # A tapering harbour light with a projecting gallery and lantern panes.
    x = -0.348 * w
    for level, paint, base, top in (
        (0.07, coat, 0.254, 0.223),
        (0.29, white, 0.223, 0.192),
        (0.51, coat, 0.192, 0.161),
    ):
        yield lathe(
            paint, base * w, 0.22 * h, ((0, 0), (0, 1), (1, top / base), (1, 0)), x, 0, level * h
        )
    yield rod(slate, "z", 0.043 * h, 0.242 * w, x, 0, 0.73 * h)
    yield lathe(
        amber, 0.15 * w, 0.133 * h, ((0, 0), (0, 1), (1, 1), (1, 0)), x, 0, 0.773 * h, "lantern"
    )
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yield rod(slate, "z", 0.133 * h, 0.014 * w, x + dx * 0.073 * w, dy * 0.073 * w, 0.773 * h)
    yield lathe(
        red, 0.205 * w, 0.094 * h, ((0, 0), (0, 1), (0.18, 1), (1, 0.16), (1, 0)), x, 0, 0.906 * h
    )
    # Quay, bollards and the tiled signal house.
    x = 0.349 * w
    yield B(coat, 0.23 * w, 0.53 * d, 0.53 * h, x, 0, 0.07 * h)
    yield _hip(red, x, 0, 0.6 * h, 0.272 * w, 0.61 * d, 0.17 * h)
    for side in (-1, 1):
        yield from _window(x + side * 0.052 * w, -0.265 * d, 0.347 * h, 0.047 * w, 0.135 * h)
        yield rod(slate, "z", 0.09 * h, 0.045 * w, side * 0.285 * w, -0.394 * d, 0.07 * h)
        yield rod(slate, "z", 0.021 * h, 0.061 * w, side * 0.285 * w, -0.394 * d, 0.16 * h)
    yield from row(8, 0.041 * w, B(wood, 0.039 * w, 0.293 * d, 0.021 * h, y=-0.337 * d, z=0.07 * h))


def _sandstone(w, d, h, coat):
    # Battered corner bastions with a projecting square parapet and arrow loops.
    for side in (-1, 1):
        x = side * 0.351 * w
        yield shaped(
            coat,
            0.254 * w,
            0.66 * d,
            0.576 * h,
            ((0, 1, 1, 0.1), (0.93, 0.82, 0.82, 0.09), (1, 0.94, 0.94, 0.09)),
            x,
            0,
            0.07 * h,
        )
        yield rounded(wood, 0.26 * w, 0.67 * d, 0.043 * h, x, 0, 0.646 * h)
        for sign in (-1, 1):
            yield from row(
                3,
                0.085 * w,
                B(coat, 0.049 * w, 0.101 * d, 0.085 * h, x, sign * 0.269 * d, 0.689 * h),
            )
            yield B(coat, 0.048 * w, 0.111 * d, 0.085 * h, x + sign * 0.085 * w, 0, 0.689 * h)
            yield B(
                slate, 0.025 * w, 0.044 * d, 0.134 * h, x + sign * 0.049 * w, -0.292 * d, 0.398 * h
            )
        yield B(slate, 0.022 * w, 0.067 * d, 0.142 * h, x + side * 0.11 * w, 0, 0.387 * h)
    # The drum is set back from the row of merlons on top of the gateway.
    y = 0.065 * d
    yield B(coat, 0.32 * w, 0.424 * d, 0.156 * h, 0, y, 0.525 * h)
    for x in (-0.083 * w, 0, 0.083 * w):
        yield B(slate, 0.032 * w, 1.6, 0.067 * h, x, y - 0.212 * d - 0.6, 0.596 * h)
    yield B(wood, 0.36 * w, 0.501 * d, 0.032 * h, 0, y, 0.681 * h)
    yield rod(yellow, "z", 0.027 * h, 0.297 * w, 0, y, 0.713 * h)
    yield lathe(
        teal,
        0.3 * w,
        0.203 * h,
        (
            (0, 0),
            (0, 0.95),
            (0.11, 1),
            (0.24, 0.989),
            (0.4, 0.924),
            (0.54, 0.816),
            (0.68, 0.65),
            (0.84, 0.388),
            (0.96, 0.143),
            (1, 0.095),
            (1, 0),
        ),
        0,
        y,
        0.74 * h,
        "dome",
    )
    yield lathe(
        yellow,
        0.038 * w,
        0.057 * h,
        ((0, 0), (0, 0.68), (0.24, 1), (0.49, 0.91), (1, 0.25), (1, 0)),
        0,
        y,
        0.943 * h,
    )


def _hilltop(w, d, h, coat):
    # A high keep with a corbelled wall walk and pennant.
    x = 0.35 * w
    yield B(coat, 0.235 * w, 0.55 * d, 0.599 * h, x, 0, 0.07 * h)
    yield B(wood, 0.25 * w, 0.58 * d, 0.042 * h, x, 0, 0.151 * h)
    for sign in (-1, 1):
        yield from _window(x + sign * 0.05 * w, -0.275 * d, 0.427 * h, 0.03 * w, 0.126 * h)
        yield B(slate, 0.021 * w, 0.059 * d, 0.114 * h, x + 0.116 * w, sign * 0.127 * d, 0.421 * h)
        yield from row(
            4, 0.065 * w, B(wood, 0.032 * w, 0.051 * d, 0.066 * h, x, sign * 0.284 * d, 0.603 * h)
        )
        yield from row(
            3, 0.092 * w, B(coat, 0.057 * w, 0.109 * d, 0.082 * h, x, sign * 0.243 * d, 0.717 * h)
        )
        yield from row(
            2,
            0.148 * d,
            B(coat, 0.052 * w, 0.093 * d, 0.082 * h, x + sign * 0.097 * w, 0, 0.717 * h),
            "y",
        )
    yield rounded(wood, 0.27 * w, 0.636 * d, 0.048 * h, x, 0, 0.669 * h)
    yield rod(wood, "z", 0.283 * h, 0.022 * w, x, 0, 0.717 * h)
    yield shaped(
        yellow,
        0.186 * w,
        0.038 * d,
        0.114 * h,
        ((0, 1, 0.08, 0.3), (1, 1, 1, 0.23)),
        x - 0.093 * w,
        0,
        0.865 * h,
        "pennant",
        axis="x",
    )

    # A stepped approach to the shorter watch platform across the arch.
    x = -0.351 * w
    yield B(coat, 0.239 * w, 0.38 * d, 0.33 * h, x, 0.153 * d, 0.07 * h)
    yield B(wood, 0.256 * w, 0.412 * d, 0.036 * h, x, 0.153 * d, 0.4 * h)
    yield from row(3, 0.08 * w, B(coat, 0.047 * w, 0.096 * d, 0.078 * h, x, 0.29 * d, 0.436 * h))
    for sign in (-1, 1):
        yield B(coat, 0.041 * w, 0.25 * d, 0.052 * h, x + sign * 0.095 * w, 0.093 * d, 0.436 * h)
    for i in range(5):
        yield B(wood, 0.16 * w, 0.081 * d, 0.061 * (i + 1) * h, x, (-0.4 + 0.081 * i) * d, 0.07 * h)


def _forest(w, d, h, coat):
    # An open lookout with crossed timber braces beneath the observation deck.
    x = 0.343 * w
    for side in (-1, 1):
        y = side * 0.202 * d
        for end in (-1, 1):
            yield rod(wood, "z", 0.661 * h, 0.035 * w, x + end * 0.093 * w, y, 0.07 * h)
            yield tube(
                wood,
                (x - end * 0.093 * w, y, 0.123 * h),
                (x + end * 0.093 * w, y, 0.518 * h),
                0.029 * w,
            )
        yield B(wood, 0.253 * w, 0.058 * d, 0.036 * h, x, y, 0.615 * h)
    yield B(coat, 0.258 * w, 0.584 * d, 0.054 * h, x, 0, 0.497 * h)
    yield _hip(coat, x, 0, 0.731 * h, 0.292 * w, 0.694 * d, 0.246 * h)
    yield rod(wood, "x", 0.159 * w, 0.035 * h, x, 0, 0.965 * h)

    # A log cabin, pitched roof, chimney and pointed stockade.
    x = -0.351 * w
    for i in range(6):
        yield B(
            wood, (0.234 + 0.01 * (i % 2)) * w, 0.47 * d, 0.062 * h, x, 0, (0.07 + 0.062 * i) * h
        )
    yield _hip(coat, x, 0, 0.442 * h, 0.278 * w, 0.675 * d, 0.282 * h, 0.71)
    yield B(slate, 0.053 * w, 0.115 * d, 0.185 * h, x - 0.06 * w, 0.071 * d, 0.577 * h)
    yield from _window(x, -0.235 * d, 0.218 * h, 0.091 * w, 0.133 * h)
    yield B(wood, 0.018 * w, 2, 0.133 * h, x, -0.235 * d - 1.1, 0.218 * h)
    for i in range(7):
        yield lathe(
            wood,
            0.034 * w,
            0.119 * h,
            ((0, 0), (0, 1), (0.73, 1), (1, 0.17), (1, 0)),
            x + (i - 3) * 0.036 * w,
            -0.379 * d,
            0.07 * h,
        )


def _courtyard(w, d, h, coat):
    # The front and rear towers flank an open court. The rear bridge clears the gate.
    roof = min(0.241 * w, 0.46 * d)
    for side in (-1, 1):
        x = side * 0.356 * w
        yield B(coat, 0.102 * w, 0.158 * d, 0.418 * h, side * 0.266 * w, -0.23 * d, 0.07 * h)
        yield B(coat, 0.064 * w, 0.46 * d, 0.262 * h, x, 0, 0.07 * h)
        yield B(wood, 0.075 * w, 0.46 * d, 0.034 * h, x, 0, 0.332 * h)
        yield B(coat, 0.136 * w, 0.128 * d, 0.288 * h, side * 0.238 * w, 0.23 * d, 0.07 * h)
        for sign in (-1, 1):
            y = sign * 0.23 * d
            top = 0.635 if sign > 0 else 0.495
            yield rod(coat, "z", (top - 0.07) * h, 0.793 * roof, x, y, 0.07 * h)
            yield rod(wood, "z", 0.046 * h, 0.91 * roof, x, y, (top - 0.046) * h)
            yield B(
                slate, 0.13 * roof, 0.105 * roof, 0.12 * h, x, y - 0.389 * roof, (top - 0.226) * h
            )
            yield from _spire(red, x, y, top * h, roof, 0.365 * h)
    yield B(coat, 0.512 * w, 0.128 * d, 0.114 * h, 0, 0.23 * d, 0.332 * h)
    yield from row(5, 0.09 * w, B(coat, 0.052 * w, 0.117 * d, 0.066 * h, 0, 0.23 * d, 0.446 * h))


def _winter(w, d, h, coat):
    # A clock hall and a pair of turrets with snow-edged roofs.
    for side in (-1, 1):
        x = side * 0.35 * w
        yield lathe(
            coat,
            0.249 * w,
            0.579 * h,
            ((0, 0), (0, 1), (0.17, 1), (0.21, 0.87), (0.79, 0.87), (0.94, 1), (1, 1), (1, 0)),
            x,
            0,
            0.07 * h,
        )
        for sign in (-1, 1):
            yield B(
                blue, 0.033 * w, 0.028 * w, 0.162 * h, x + sign * 0.045 * w, -0.098 * w, 0.312 * h
            )
            yield rod(white, "z", 0.392 * h, 0.024 * w, x + sign * 0.083 * w, -0.072 * w, 0.191 * h)
        yield from _spire(blue, x, 0, 0.649 * h, 0.264 * w, 0.255 * h)
    y = 0.063 * d
    yield B(coat, 0.32 * w, 0.418 * d, 0.269 * h, 0, y, 0.525 * h)
    for side in (-1, 1):
        yield B(white, 0.028 * w, 0.064 * d, 0.257 * h, side * 0.134 * w, -0.15 * d, 0.537 * h)
    yield B(white, 0.375 * w, 0.542 * d, 0.036 * h, 0, y, 0.794 * h)
    yield _hip(blue, 0, y, 0.83 * h, 0.38 * w, 0.55 * d, 0.17 * h, 0.21)
    yield rod(yellow, "y", 0.059 * d, 0.19 * h, 0, -0.161 * d, 0.568 * h)
    yield rod(white, "y", 0.03 * d, 0.155 * h, 0, -0.196 * d, 0.5855 * h)
    for sign in (-1, 1):
        yield B(slate, 0.012 * h, 0.008 * d, 0.006 * h, sign * 0.064 * h, -0.212 * d, 0.66 * h)
        yield B(slate, 0.006 * h, 0.008 * d, 0.012 * h, 0, -0.212 * d, (0.657 + sign * 0.064) * h)
    yield tube(slate, (0, -0.212 * d, 0.663 * h), (0, -0.212 * d, 0.714 * h), 0.012 * h)
    yield tube(slate, (0, -0.212 * d, 0.663 * h), (0.034 * h, -0.212 * d, 0.637 * h), 0.012 * h)
    yield rod(yellow, "y", 0.015 * d, 0.018 * h, 0, -0.224 * d, 0.654 * h)


def toy_castles(w, d, h, coat, n, line):
    plans = {
        "forest_fort": _forest,
        "harbor_keep": _harbor,
        "hilltop_fort": _hilltop,
        "courtyard_castle": _courtyard,
        "sandstone_citadel": _sandstone,
        "winter_palace": _winter,
    }
    plan = plans[line]
    yield rounded(wood, w, d, 0.07 * h, corner=0.065)
    if plan is _courtyard:
        yield from _gate(w, d, h, coat, n, -0.23 * d, depth=0.20)
    else:
        depth = 0.56 if plan in (_sandstone, _winter) else 0.31
        yield from _gate(w, d, h, wood if plan is _forest else coat, n, depth=depth)
    yield from plan(w, d, h, coat)
