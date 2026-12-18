"""Paper handling, desktop tools and classroom aids."""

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
from .parts import grip, label, lathe, paper, rounded, shaped, slate, target

_COLORS = (red, orange, yellow, green, blue, purple)


def ring_binders(w, d, h, coat, n):
    yield rounded(coat, w, d, 0.067 * h, corner=0.023)
    yield B(paper, 0.817 * w, 0.932 * d, 0.852 * h, x=0.064 * w, z=0.067 * h)
    yield from row(
        2, 0.204 * h, B(coat, 0.836 * w, 0.936 * d, 0.029 * h, x=0.067 * w, z=0.301 * h), "z"
    )
    yield rounded(coat, w, d, 0.04 * h, z=0.919 * h, corner=0.023, name="cover")
    yield from grip(B(coat, 0.058 * w, d, 0.852 * h, x=-0.471 * w, z=0.067 * h))
    ring = lathe(
        steel,
        0.669 * h,
        0.094 * h,
        (
            (0, 0.906),
            (0.134, 0.967),
            (0.411, 1),
            (0.869, 0.98),
            (1, 0.906),
            (1, 0.829),
            (0.5, 0.769),
            (0, 0.829),
            (0, 0.906),
        ),
        x=-0.375 * w,
        z=0.184 * h,
        axis="y",
    )
    yield from row(n, 0.795 * d / n, ring, "y")
    # The posts fasten the mechanism to the cover, in register with each ring.
    yield from row(n, 0.795 * d / n, rod(steel, "z", 0.041 * h, 6, x=-0.376 * w, z=0.959 * h), "y")
    yield B(slate, 0.012 * w, 0.984 * d, 0.015 * h, x=-0.308 * w, z=0.959 * h)
    title = {2: "ARCHIVE", 3: "REPORTS", 4: "FOLIO", 5: "NOTES", 6: "JOURNAL", 7: "PLANNER"}[n]
    yield B(slate, 0.546 * w, 0.18 * d, 0.017 * h, x=0.059 * w, y=0.183 * d, z=0.959 * h)
    yield B(
        paper, 0.513 * w, 0.151 * d, 0.015 * h, x=0.059 * w, y=0.183 * d, z=0.976 * h, name="title"
    )
    yield label("title", title, style="paper")
    for i in range(n):
        yield B(
            _COLORS[i % len(_COLORS)],
            0.048 * w,
            0.774 * d / n,
            0.046 * h,
            x=0.476 * w,
            y=((i + 0.5) / n - 0.5) * 0.885 * d,
            z=(0.124 + 0.666 * i / n) * h,
        )


def clipboards(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.359 * h, corner=0.071))
    yield B(paper, 0.861 * w, 0.862 * d, 0.169 * h, z=0.359 * h, name="form")
    headings = {3: "SKETCH", 5: "SCORE", 6: "DISPATCH", 7: "SURVEY", 8: "INTAKE", 9: "STOCK"}
    yield label("form", headings[n], size=(0.387, 0.091), offset=(-0.199, 0.256), style="paper")
    yield from row(
        n, 0.527 * d / n, B(slate, 0.67 * w, 1, 0.016 * h, y=-0.086 * d, z=0.528 * h), "y"
    )
    yield from row(
        n,
        0.527 * d / n,
        B(steel, 0.033 * w, 0.019 * d, 0.027 * h, x=-0.346 * w, y=-0.063 * d, z=0.528 * h),
        "y",
    )
    yield B(steel, 0.496 * w, 0.091 * d, 0.113 * h, y=0.372 * d, z=0.528 * h)
    yield from row(
        2, 0.395 * w, B(steel, 0.047 * w, 0.059 * d, 0.206 * h, y=0.389 * d, z=0.641 * h)
    )
    yield rod(steel, "x", 0.469 * w, 0.33 * h, y=0.389 * d, z=0.67 * h)
    yield from target(
        rounded(steel, 0.337 * w, 0.055 * d, 0.103 * h, y=0.339 * d, z=0.639 * h), "clip"
    )


def file_sorters(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.076 * h, corner=0.047))
    yield B(coat, w, 6, 0.924 * h, y=d / 2 - 3, z=0.076 * h)
    # Each divider rises from a low front access lip into the back of the sorter.
    divider = shaped(
        coat,
        5,
        d - 6,
        0.896 * h,
        (
            (0, 1, 0.152, 0.247, 0, -0.424),
            (0.096, 1, 0.224, 0.295, 0, -0.388),
            (0.622, 1, 0.926, 0.279, 0, -0.037),
            (0.76, 1, 1, 0.298),
            (1, 1, 1, 0.251),
        ),
        y=-3,
        z=0.076 * h,
        axis="y",
    )
    yield from row(n + 1, (w - 5) / n, divider)
    pitch = (w - 5) / n
    yield from row(n, pitch, B(coat, pitch - 5, 5, 0.115 * h, y=2.5 - d / 2, z=0.076 * h))
    yield from row(n, pitch, B(paper, 0.616 * pitch, 1.1, 0.056 * h, y=0.55 - d / 2, z=0.109 * h))


def desktop_punches(w, d, h, coat, n):
    yield from grip(rounded(rubber, w, d, 0.167 * h, corner=0.143))
    yield rounded(coat, 0.961 * w, 0.96 * d, 0.159 * h, z=0.167 * h, corner=0.12)
    yield B(steel, 0.794 * w, 0.311 * d, 0.091 * h, y=0.011 * d, z=0.326 * h)
    yield from row(2, 0.71 * w, B(coat, 0.081 * w, 0.314 * d, 0.406 * h, y=0.267 * d, z=0.326 * h))
    yield rod(steel, "x", 0.894 * w, 0.143 * h, y=0.308 * d, z=0.544 * h)
    yield from row(
        n, 0.734 * w / n, rod(steel, "z", 0.376 * h, 0.334 * w / n, y=-0.018 * d, z=0.513 * h)
    )
    lid = shaped(
        coat,
        0.922 * w,
        0.862 * d,
        0.48 * h,
        (
            (0, 0.884, 0.231, 0.44, 0, 0.323),
            (0.078, 0.952, 0.377, 0.427, 0, 0.311),
            (0.267, 1, 0.387, 0.426, 0, 0.291),
            (0.867, 0.907, 0.456, 0.439, 0, -0.17),
            (1, 0.79, 0.358, 0.375, 0, -0.321),
        ),
        z=0.52 * h,
        axis="y",
    )
    yield from target(lid, "press", (0, -0.621, 0.937))
    yield from row(2, 0.781 * w, rod(steel, "x", 0.041 * w, 0.23 * h, y=0.282 * d, z=0.494 * h))


def tape_dispensers(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.269 * h, corner=0.181), "x")
    y = 0.174 * d
    cheek = shaped(
        coat,
        0.114 * w,
        0.584 * d,
        0.458 * h,
        (
            (0, 1, 1, 0.272),
            (0.613, 1, 0.847, 0.239),
            (0.939, 0.934, 0.441, 0.357),
            (1, 0.961, 0.235, 0.344),
        ),
        y=y,
        z=0.248 * h,
    )
    yield from row(2, 0.871 * w, cheek)
    roll = ((0, 0.625), (0, 0.969), (0.026, 1), (0.974, 1), (1, 0.969), (1, 0.625), (0, 0.625))
    yield lathe(paper, 0.725 * h, 0.559 * w, roll, y=y, z=0.275 * h, axis="x")
    yield rod(slate, "x", 0.816 * w, 0.474 * h, y=y, z=0.4005 * h)
    yield rod(steel, "x", w, 0.195 * h, y=y, z=0.54 * h)
    yield shaped(
        coat,
        0.915 * w,
        0.177 * d,
        0.47 * h,
        ((0, 1, 1, 0.132), (1, 0.881, 0.41, 0.236, 0, -0.24)),
        y=-0.4115 * d,
        z=0.26 * h,
    )
    yield B(steel, 0.83 * w, 0.046 * d, 0.041 * h, y=-0.462 * d, z=0.73 * h)
    tooth = shaped(
        steel,
        0.707 * w / n,
        0.029 * d,
        0.059 * h,
        ((0, 1, 1, 0.138), (1, 0.142, 0.37, 0.162)),
        y=-0.462 * d,
        z=0.771 * h,
    )
    yield from row(n, 0.797 * w / n, tooth)
    strip = shaped(
        paper,
        0.529 * w,
        0.523 * d,
        0.214 * h,
        ((0, 1, 0.046, 0.153, 0, -0.477), (1, 1, 0.046, 0.153, 0, 0.477)),
        y=-0.19 * d,
        z=0.77 * h,
        axis="y",
    )
    yield strip


def stamp_pads(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.385 * h, corner=0.122))
    yield from rim(coat, w - 4, d - 4, 0.339 * h, 4, z=0.385 * h)
    for j in range(n):
        ink = _COLORS[j % 6] if n > 1 else slate
        pitch = (w - 12) / n
        yield rounded(
            ink,
            pitch - 1,
            d - 12,
            0.615 * h,
            x=(j - (n - 1) / 2) * pitch,
            z=0.385 * h,
            corner=0.117,
        )
    yield B(coat, 0.174 * w, 4, 0.214 * h, y=2 - d / 2, z=0.385 * h)


def drafting_templates(w, d, h, coat, n):
    yield from grip(B(coat, w, 0.27 * d, h, y=-0.365 * d), "x")
    yield B(coat, w, 0.13 * d, h, y=0.435 * d)
    yield from row(n + 1, (w - 7) / n, B(coat, 7, 0.60 * d, h, y=0.07 * d))
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * (w - 7)
        if i % 3:
            yield B(
                coat, (w - 7) / n - 7, 0.089 * d * (i % 3), h, x=x, y=(-0.23 + 0.0445 * (i % 3)) * d
            )
        yield B(slate, 1.5, 0.089 * d, 0.062 * h, x=x, y=-0.439 * d, z=0.938 * h)


def counting_frames(w, d, h, coat, n):
    yield from grip(rounded(coat, w, 0.088 * d, h, y=-0.456 * d, corner=0.121))
    yield rounded(coat, w, 0.088 * d, h, y=0.456 * d, corner=0.121)
    yield from row(2, 0.94 * w, B(coat, 0.06 * w, 0.824 * d, h))
    # Each rail holds ten beads. Move a different number across the center.
    for j in range(n):
        y = 0.8 * d * ((j + 0.5) / n - 0.5)
        dia = min(0.866 * h, 0.659 * d / n)
        yield rod(steel, "x", 0.88 * w, 3, y=y, z=h / 2 - 1.5)
        for i in range(10):
            x = (-0.397 + i * 0.068 + (0.181 if i > j else 0)) * w
            bead = _COLORS[j % 6] if i < 5 else white
            yield lathe(
                bead,
                dia,
                0.061 * w,
                (
                    (0, 0),
                    (0, 0.471),
                    (0.134, 0.812),
                    (0.34, 0.969),
                    (0.5, 1),
                    (0.66, 0.969),
                    (0.866, 0.812),
                    (1, 0.471),
                    (1, 0),
                ),
                x=x,
                y=y,
                z=(h - dia) / 2,
                axis="x",
            )


def page_flags(w, d, h, coat, n):
    yield from grip(rounded(coat, w, d, 0.235 * h, corner=0.098))
    pitch = 0.93 * w / n
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        yield B(paper, pitch - 1, 0.77 * d, 0.673 * h, x=x, y=0.041 * d, z=0.235 * h)
        yield B(_COLORS[i % 6], pitch - 1, 0.329 * d, 0.092 * h, x=x, y=0.2615 * d, z=0.908 * h)
        yield B(slate, 0.519 * pitch, 0.024 * d, 0.015 * h, x=x, y=-0.191 * d, z=0.908 * h)


def pencil_cups(w, d, h, coat, n):
    yield rounded(wood, w, d, 0.049 * h, corner=0.091)
    yield from row(2, w - 5, B(coat, 5, d, 0.531 * h, z=0.049 * h))
    yield from grip(B(coat, w - 10, 5, 0.531 * h, y=2.5 - d / 2, z=0.049 * h))
    yield B(coat, w - 10, 5, 0.531 * h, y=d / 2 - 2.5, z=0.049 * h)
    yield from rim(slate, w, d, 0.026 * h, 6, z=0.58 * h)
    pitch = (w - 14) / ((n + 1) // 2)
    for i in range(n):
        x = pitch * ((i // 2) - (((n + 1) // 2) - 1) / 2)
        y = (0.14 if i % 2 else -0.145) * d
        top = h * (1 - 0.041 * (i * 3 % 5))
        color = _COLORS[i % 6]
        if n == 5:
            yield rod(slate, "z", top - 0.25 * h, 12, x, y, 0.049 * h)
            yield rod(color, "z", 0.201 * h, 13, x, y, top - 0.201 * h)
            yield B(color, 3, 6, 0.138 * h, x, y - 7, top - 0.154 * h)
        else:
            dia = 11 if n in (6, 7) else 8
            yield rod(color, "z", top - 0.159 * h, dia, x, y, 0.049 * h)
            yield lathe(
                color if n in (6, 7) else wood,
                dia,
                0.083 * h,
                ((0, 0), (0, 1), (1, 0.247), (1, 0)),
                x,
                y,
                top - 0.11 * h,
            )
            yield lathe(
                color,
                0.247 * dia,
                0.027 * h,
                ((0, 0), (0, 1), (0.89, 0.287), (1, 0.169), (1, 0)),
                x,
                y,
                top - 0.027 * h,
            )
