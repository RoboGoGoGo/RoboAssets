"""Cooking, food preparation and carrying tools."""

from ..construction import Block as B
from ..construction import brass, iron, rim, rod, row, rubber, steel, wood
from .parts import grip, lathe, oval, rounded, shaped, target, tube


def sauce_pans(w, d, h, coat, n):
    length = d - w
    y = length / 2
    yield rod(steel, "z", 0.051 * h, 0.811 * w, y=y)
    yield lathe(
        coat,
        w,
        0.684 * h,
        (
            (0, 0),
            (0, 0.79),
            (0.04, 0.861),
            (0.113, 0.917),
            (0.232, 0.956),
            (0.91, 0.973),
            (0.972, 1),
            (1, 1),
            (1, 0),
        ),
        y=y,
        z=0.051 * h,
    )
    yield rod(steel, "z", 0.031 * h, w, y=y, z=0.735 * h)
    yield lathe(
        coat,
        0.973 * w,
        0.107 * h,
        ((0, 0), (0, 1), (0.224, 0.967), (0.708, 0.638), (0.98, 0.208), (1, 0)),
        y=y,
        z=0.766 * h,
    )
    yield from target(
        lathe(
            rubber,
            0.214 * w,
            0.127 * h,
            ((0, 0), (0, 0.462), (0.41, 0.5), (0.6, 0.935), (0.79, 1), (0.969, 0.889), (1, 0)),
            y=y,
            z=0.873 * h,
        ),
        "lift",
    )
    yield rod(steel, "z", 0.047 * h, 0.058 * w, x=0.286 * w, y=y, z=0.809 * h)
    yield rod(iron, "z", 0.006 * h, 0.029 * w, x=0.286 * w, y=y, z=0.856 * h)
    yield B(steel, 0.175 * w, 0.299 * length, 0.138 * h, y=0.913 * length - d / 2, z=0.518 * h)
    for side in (-1, 1):
        x = side * 0.052 * w
        mount = 0.876 * length - d / 2
        yield rod(steel, "z", 0.029 * h, 0.048 * w, x=x, y=mount, z=0.649 * h)
        yield B(iron, 0.031 * w, 0.006 * w, 0.005 * h, x=x, y=mount, z=0.675 * h)
    handle = shaped(
        rubber,
        0.193 * w,
        0.817 * length,
        0.251 * h,
        (
            (0, 0.61, 0.487, 0.401, 0, 0.23),
            (0.033, 0.935, 0.701, 0.379, 0, 0.149),
            (0.114, 1, 0.86, 0.351, 0, 0.07),
            (0.722, 0.821, 0.768, 0.371, 0, -0.069),
            (0.95, 0.887, 0.919, 0.353),
            (1, 0.959, 1, 0.321),
        ),
        y=0.4085 * length - d / 2,
        z=0.478 * h,
        axis="y",
    )
    yield from grip(handle, "x")
    # Follow the pitched handgrip so the ribs remain seated even at the heel.
    for i in range(n):
        t = 0.18 + 0.509 * (i + 0.5) / n
        rise = 0.5 + 0.07 - 0.139 * (t - 0.114) / 0.608 + 0.383
        yield B(
            coat,
            0.131 * w,
            2,
            0.024 * h,
            y=0.817 * length * t - d / 2,
            z=(0.465 + 0.251 * rise) * h,
        )


def griddle_plates(w, d, h, coat, n):
    yield rounded(coat, 0.773 * w, d, 0.433 * h, corner=0.117)
    yield rounded(iron, 0.759 * w, 0.982 * d, 0.162 * h, z=0.433 * h, corner=0.111)
    yield from row(2, 0.711 * w, B(coat, 0.031 * w, 0.872 * d, 0.405 * h, z=0.595 * h))
    yield from row(2, 0.932 * d, B(coat, 0.692 * w, 0.032 * d, 0.405 * h, z=0.595 * h), "y")
    yield from row(
        n, 0.658 * w / n, rounded(iron, 5, 0.813 * d, 0.172 * h, z=0.595 * h, corner=0.472)
    )
    for sign in (-1, 1):
        yield from row(
            2, 0.369 * d, B(coat, 0.099 * w, 11, 0.341 * h, sign * 0.425 * w, z=0.207 * h), "y"
        )
        bar = rod(coat, "y", 0.427 * d, 0.05 * w, x=0.475 * w * sign, z=0.177 * h)
        if sign == 1:
            yield from grip(bar, "x")
        else:
            yield bar


def box_graters(w, d, h, coat, n):
    yield from rim(rubber, w, d, 0.058 * h, 6)
    yield shaped(
        steel, 0.953 * w, 0.87 * d, 0.702 * h, ((0, 1, 1, 0.072), (1, 0.766, 1, 0.092)), z=0.058 * h
    )
    for j in range(n):
        level = (j + 0.5) / n
        width = (0.874 - 0.186 * level) * w
        z = h * (0.106 + 0.616 * level)
        pitch = width / 3
        yield from row(
            3, pitch, oval(iron, 0.681 * pitch, 0.051 * d, 0.295 * h / n, y=-0.438 * d, z=z)
        )
        yield from row(
            3, pitch, rod(steel, "x", 0.661 * pitch, 0.034 * d, y=-0.455 * d, z=z - 0.006 * h)
        )
    yield rounded(coat, 0.803 * w, 0.921 * d, 0.062 * h, z=0.76 * h)
    yield from row(2, 0.599 * w, B(coat, 0.073 * w, 0.211 * d, 0.132 * h, z=0.822 * h))
    yield from grip(rod(rubber, "x", 0.671 * w, 0.074 * h, z=0.926 * h))


def straining_baskets(w, d, h, coat, n):
    # Two wire directions and handles folded over the lip.
    wire = 0.022 * w
    yield from row(n, 0.63 * w / n, rod(steel, "y", 0.826 * d, wire))
    yield from row(6, 0.783 * d / 6, rod(steel, "x", 0.688 * w, wire, z=wire), "y")
    for sign in (-1, 1):
        for i in range(n):
            x = 0.633 * w * ((i + 0.5) / n - 0.5)
            yield tube(
                steel, (x, sign * 0.401 * d, wire / 2), (x, sign * 0.479 * d, 0.946 * h), wire
            )
        for j in range(5):
            y = (j - 2) * 0.155 * d
            yield tube(
                steel, (sign * 0.333 * w, y, wire * 1.5), (sign * 0.38 * w, y, 0.947 * h), wire
            )
        yield from row(
            2, 0.352 * d, rod(coat, "x", 0.118 * w, 0.063 * h, x=sign * 0.438 * w, z=0.896 * h), "y"
        )
        handle = B(coat, 0.031 * w, 0.412 * d, 0.089 * h, x=0.4845 * w * sign, z=0.875 * h)
        if sign == 1:
            yield from grip(handle, "x")
        else:
            yield handle
    yield from rim(coat, 0.788 * w, d, 0.096 * h, 0.032 * w, z=0.904 * h)


def carving_forks(w, d, h, coat, n):
    handle = shaped(
        wood,
        0.567 * w,
        0.416 * d,
        h,
        (
            (0, 0.688, 0.733, 0.351),
            (0.041, 1, 1, 0.375),
            (0.63, 0.777, 0.832, 0.379),
            (0.911, 0.865, 0.91, 0.393),
            (1, 0.782, 0.851, 0.337),
        ),
        y=-0.292 * d,
        axis="y",
    )
    yield from grip(handle, "x")
    yield from row(
        2, 0.199 * d, rod(brass, "z", 0.18 * h, 0.115 * w, y=-0.285 * d, z=0.799 * h), "y"
    )
    yield rod(coat, "y", 0.047 * d, 0.92 * h, y=-0.064 * d, z=0.04 * h)
    yield B(steel, 0.241 * w, 0.205 * d, 0.347 * h, y=0.061 * d, z=0.3265 * h)
    yield shaped(
        steel,
        w,
        0.096 * d,
        0.347 * h,
        ((0, 0.24, 1, 0.231), (0.673, 0.938, 1, 0.365), (1, 1, 0.894, 0.267)),
        y=0.211 * d,
        z=0.3265 * h,
        axis="y",
    )
    tine = shaped(
        steel,
        0.491 * w / n,
        0.246 * d,
        0.407 * h,
        (
            (0, 1, 0.749, 0.236, 0, -0.062),
            (0.7, 0.627, 0.613, 0.306),
            (0.991, 0.102, 0.137, 0.391, 0, 0.363),
            (1, 0.051, 0.069, 0.371, 0, 0.374),
        ),
        y=0.377 * d,
        z=0.295 * h,
        axis="y",
    )
    tines = row(n, 0.983 * w / n, tine)
    yield from target(tines[0], "pierce", (0, 1, 0.748))
    yield from tines[1:]


def pasta_cutters(w, d, h, coat, n):
    axis_y = (d - h) / 2
    yield rod(steel, "x", w, 0.151 * h, y=axis_y, z=0.4245 * h)
    wheel = lathe(
        steel,
        h,
        0.043 * w,
        (
            (0, 0),
            (0, 0.28),
            (0.278, 0.284),
            (0.391, 0.924),
            (0.51, 1),
            (0.631, 0.924),
            (0.726, 0.284),
            (1, 0.28),
            (1, 0),
        ),
        y=axis_y,
        axis="x",
    )
    yield from row(n, 0.837 * w / n, wheel)
    for x in (-0.45 * w, 0.45 * w):
        yield B(steel, 0.043 * w, axis_y, 0.176 * h, x=x, y=axis_y / 2, z=0.412 * h)
        yield rod(coat, "x", 0.085 * w, 0.249 * h, x=x, y=axis_y, z=0.3755 * h)
    yield B(steel, 0.943 * w, 0.053 * d, 0.183 * h, z=0.4085 * h)
    yield from grip(
        lathe(
            wood,
            0.596 * h,
            0.479 * d,
            (
                (0, 0),
                (0, 0.684),
                (0.051, 0.972),
                (0.138, 1),
                (0.696, 0.769),
                (0.908, 0.924),
                (1, 0.858),
                (1, 0),
            ),
            y=-0.2605 * d,
            z=0.202 * h,
            axis="y",
        ),
        "x",
    )
    yield rod(coat, "y", 0.057 * d, 0.573 * h, y=-0.055 * d, z=0.2135 * h)


def pastry_stamps(w, d, h, coat, n):
    die = row(n, 0.892 * w / n, B(steel, 0.262 * w / n, 0.846 * d, 0.088 * h))
    yield from target(die[0], "stamp", (0, 0, -1))
    yield from die[1:]
    yield rounded(steel, w, d, 0.081 * h, z=0.088 * h, corner=0.081)
    yield rounded(coat, 0.965 * w, 0.958 * d, 0.127 * h, z=0.169 * h, corner=0.061)
    dia = min(w, d)
    yield rod(brass, "z", 0.046 * h, 0.523 * dia, z=0.296 * h)
    handle = lathe(
        wood,
        0.768 * dia,
        0.658 * h,
        (
            (0, 0),
            (0, 0.532),
            (0.079, 0.567),
            (0.18, 0.491),
            (0.37, 0.418),
            (0.518, 0.468),
            (0.637, 0.818),
            (0.714, 0.96),
            (0.82, 1),
            (0.925, 0.861),
            (0.983, 0.47),
            (1, 0),
        ),
        z=0.342 * h,
    )
    yield from grip(handle)


def ice_molds(w, d, h, coat, n):
    pitch, depth = (w - 10) / n, (d - 10) / 2
    for y in (-depth / 2, depth / 2):
        cup = shaped(
            coat,
            0.929 * pitch,
            0.927 * depth,
            0.335 * h,
            ((0, 0.831, 0.778, 0.166), (0.17, 0.939, 0.891, 0.179), (1, 1, 1, 0.188)),
            y=y,
        )
        yield from row(n, pitch, cup)
    yield B(coat, w - 9, d - 9, 0.047 * h, z=0.335 * h)
    yield from rim(coat, w - 8, d - 8, 0.496 * h, 2, z=0.382 * h)
    yield from row(n - 1, pitch, B(coat, 2, d - 12, 0.583 * h, z=0.382 * h))
    yield from row(n, pitch, B(coat, pitch - 2, 2, 0.583 * h, z=0.382 * h))
    front, back = row(2, d - 6, B(coat, w - 12, 6, 0.149 * h, z=0.851 * h), "y")
    yield from grip(front, opposite=back)
    yield from row(2, w - 6, B(coat, 6, d, 0.149 * h, z=0.851 * h))


def bottle_carriers(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.046 * h, corner=0.065)
    yield from rim(coat, w, d, 0.153 * h, 5, z=0.046 * h)
    yield from rim(coat, w, d, 0.081 * h, 6, z=0.349 * h)
    pitch = (w - 10) / n
    yield from row(n - 1, pitch, B(coat, 4, d - 10, 0.366 * h, z=0.046 * h))
    for side in (-1, 1):
        yield from row(
            n + 1, (w - 13) / n, B(coat, 13, 5, 0.164 * h, y=side * (d / 2 - 2.5), z=0.194 * h)
        )
        yield B(coat, 5, d - 10, 0.15 * h, x=side * (w / 2 - 2.5), z=0.199 * h)
    yield B(coat, w - 10, 7, 0.467 * h, z=0.046 * h)
    yield from row(
        2,
        0.592 * w,
        shaped(
            coat,
            0.116 * w,
            12,
            0.436 * h,
            (
                (0, 1, 0.792, 0.112),
                (0.523, 0.586, 0.825, 0.206),
                (0.938, 0.61, 1, 0.213),
                (1, 0.716, 1, 0.29),
            ),
            z=0.513 * h,
        ),
    )
    grip_height = 0.082 * h
    yield from grip(rod(coat, "x", 0.679 * w, grip_height, z=h - grip_height))


def pepper_mills(w, d, h, coat, n):
    dia = min(w, d)
    yield rounded(coat, w, d, 0.054 * h, corner=0.279)
    yield rod(steel, "z", 0.022 * h, 0.913 * dia, z=0.054 * h)
    waist = 0.632 - 0.029 * n
    shape = (
        (0, 0),
        (0, 0.96),
        (0.039, 1),
        (0.091, 0.947),
        (0.138, 0.781),
        (0.289, 0.702),
        (0.554, waist),
        (0.724, waist - 0.01),
        (0.881, 0.596),
        (0.94, 0.727),
        (1, 0.751),
        (1, 0),
    )
    yield from grip(lathe(coat, dia, 0.567 * h, shape, z=0.076 * h))
    yield rod(wood, "z", 0.094 * h, 0.665 * dia, z=0.643 * h)
    for i in range(n):
        yield rod(coat, "z", 0.061 * h / n, 0.784 * dia, z=(0.643 + 0.094 * i / n) * h)
    yield rod(steel, "z", 0.011 * h, 0.711 * dia, z=0.737 * h)
    yield lathe(
        coat,
        dia,
        0.212 * h,
        (
            (0, 0),
            (0, 0.683),
            (0.132, 0.847),
            (0.316, 0.961),
            (0.551, 1),
            (0.717, 0.919),
            (0.853, 0.741),
            (0.949, 0.468),
            (1, 0),
        ),
        z=0.748 * h,
    )
    yield from target(rod(steel, "z", 0.047 * h, 0.227 * dia, z=0.953 * h), "twist")
