"""Hand tools, kitchen implements and their grip surfaces. Dimensions in mm."""

from math import cos, pi, sin

from .. import construction as c
from ..construction import Block as B
from .parts import grip, label, lathe, rounded, shaped, tube


def flashlight(w, d, barrel, coat, ribs):
    head = min(w * 0.30, d * 1.15)
    z = (d - barrel) / 2
    yield from grip(c.rod(coat, "x", w - head, barrel, x=-head / 2, z=z))
    for i in range(ribs):
        yield c.rod(c.iron, "x", 1.1, barrel + 0.5, x=-w / 2 + 2 + 2 * i, z=z - 0.25)
    yield lathe(
        coat,
        d,
        head,
        ((0, 0), (0, barrel / d), (0.32, 0.96), (0.4, 1), (0.96, 1), (1, 0.97), (1, 0)),
        x=(w - head) / 2,
        axis="x",
    )
    yield c.rod(c.glass, "x", 1, d * 0.82, x=w / 2 - 0.5, z=0.09 * d)
    yield c.rod(c.steel, "x", 1.4, d * 0.28, x=w / 2 - 0.7, z=0.36 * d)
    if w > 180:
        yield c.rod(c.rubber, "z", 4, barrel * 0.38, x=w / 2 - head - 12, z=z + barrel - 2)


def mallet(w, d, h, wood):
    yield from grip(c.rod(wood, "x", w - h / 2, h * 0.44, x=-h / 4, z=h * 0.28))
    yield c.rod(c.rubber, "y", d, h, x=(w - h) / 2)
    for side in (-1, 1):
        yield c.rod(c.rubber, "y", 4, h * 1.04, x=(w - h) / 2, y=side * (d / 2 - 2), z=-0.02 * h)
    yield c.rod(c.iron, "z", 3, h * 0.34, x=(w - h) / 2, z=h - 2)


def chisel(width, length, dia, coat):
    h = 0.45 * length
    yield from grip(c.rod(coat, "y", h, dia, y=h / 2), "x")
    yield c.rod(c.steel, "y", 6, dia * 0.94, y=3, z=0.03 * dia)
    yield c.rod(c.iron, "y", 10, dia * 0.72, y=h + 4, z=0.14 * dia)
    yield shaped(
        c.steel,
        width,
        length - h - 9,
        6,
        ((0, 0.72, 1, 0.15), (0.14, 1, 1, 0.12), (0.94, 1, 1, 0.08), (1, 1, 0.09, 0.04, 0, -0.455)),
        y=(length + h + 9) / 2,
        z=dia / 2 - 3,
        axis="y",
    )


def brush(w, d, h, coat):
    yield from grip(
        shaped(
            coat,
            32,
            d * 0.52,
            h * 0.86,
            (
                (0, 0.63, 0.7, 0.4),
                (0.07, 0.84, 0.93, 0.4),
                (0.47, 1, 1, 0.38),
                (0.82, 0.73, 0.9, 0.4),
                (1, 1, 1, 0.35),
            ),
            y=d * 0.26,
            z=h * 0.07,
            axis="y",
        ),
        "x",
    )
    yield shaped(coat, w, 0.1 * d, h, ((0, 0.37, 0.78, 0.2), (1, 1, 1, 0.15)), y=0.56 * d, axis="y")
    yield rounded(c.steel, w, 0.16 * d, h, y=0.68 * d)
    yield from c.row(2, d * 0.084, B(c.iron, w, 1, h * 1.03, y=0.68 * d, z=-h * 0.015), "y")
    count = round(w / 5)
    yield from c.row(
        count, w / count, B(c.linen, w / count, 0.244 * d, 0.9 * h, y=0.878 * d, z=h * 0.05)
    )


def driver(w, shaft, dia, coat, size):
    handle = w - shaft
    yield from grip(c.rod(coat, "x", handle * 0.82, dia, x=handle * 0.49))
    for x in (0.055, 0.94):
        yield c.rod(c.yellow, "x", handle * 0.12, dia * 0.92, x=x * handle, z=dia * 0.04)
    bit = 3.2 + 1.6 * size
    yield c.rod(c.steel, "x", shaft - 5, bit, x=handle + (shaft - 5) / 2, z=(dia - bit) / 2)
    for a, b in ((bit, 1.5), (1.5, bit)):
        yield B(c.iron, 5.5, a, b, x=w - 2.75, z=(dia - b) / 2)


def lock(w, d, h, coat, opening, rise, bar):
    yield from grip(rounded(coat, w, d, h, corner=0.26))
    yield c.rod(c.iron, "z", 1, w * 0.47)
    yield B(c.brass, w * 0.28, 1.4, 1.2, z=-0.2)
    radius = (opening + bar) / 2
    base = h + rise - opening / 2
    yield from c.row(2, 2 * radius, c.rod(c.steel, "z", base - h + 1, bar, z=h - 1))

    # Overlap adjacent segments just enough to close the curved shackle.
    def point(i):
        angle = i * pi / 12
        return (radius * cos(angle), 0, base + radius * sin(angle))

    for i in range(12):
        yield tube(c.steel, point(i - 0.08), point(i + 1.08), bar)


def tape_roll(d, h, bore, coat):
    outer = bore + (4 if coat == c.blue else 3)
    core = outer / d
    yield from grip(
        lathe(
            coat,
            d,
            h,
            ((0, core), (0, 0.99), (0.04, 1), (0.96, 1), (1, 0.99), (1, core), (0, core)),
        ),
        "x",
    )
    inner = bore / outer
    yield lathe(c.linen, outer, h, ((0, inner), (0, 1), (1, 1), (1, inner), (0, inner)))


def measure(w, d, h, coat, feet):
    yield from grip(rounded(coat, w, d, h, corner=0.31), "x")
    yield rounded(c.rubber, w, d + 1, 7, z=-1)
    yield c.rod(c.iron, "y", 2, 0.76 * h, y=-d / 2, z=0.12 * h)
    yield B(c.yellow, w * 0.54, 1, h * 0.24, y=-d / 2 - 1, z=h * 0.38, name="rating")
    yield label("rating", f"{feet} ft", face="front", style="paper")
    yield rounded(c.rubber, w * 0.33, d * 0.6, 6, x=w * 0.18, z=h - 1)
    yield B(c.steel, 4, 0.68 * d, 12, x=w / 2 - 1, z=2)


def knife(w, d, h, coat):
    yield from grip(
        shaped(
            coat,
            w,
            d,
            h,
            (
                (0, 0.34, 0.5, 0.26),
                (0.08, 0.93, 0.85, 0.3),
                (0.37, 1, 1, 0.4),
                (0.74, 0.93, 1, 0.33),
                (1, 0.43, 0.28, 0.17),
            ),
            axis="x",
        )
    )
    yield rounded(c.iron, 50, 7, 2, x=24, z=h - 1)
    yield rounded(c.rubber, 13, 10, 4, x=7, z=h)
    yield from c.row(5, 7, B(c.steel, 2, 19, 2, x=-22, z=h - 1.5))


def fork(w, d, h, coat):
    yield from grip(c.rod(coat, "y", d * 0.52, 30, y=d * 0.26), "x")
    yield c.rod(c.steel, "y", d * 0.24, 10, y=d * 0.63, z=10)
    yield c.rod(c.steel, "x", w, 10, y=d * 0.74, z=10)
    for x in (-w / 2 + 5, 0, w / 2 - 5):
        yield tube(c.steel, (x, d * 0.74, 15), (x, d - 6, 15), 9)
        yield tube(c.steel, (x, d - 6, 15), (x, d - 6, h), 8)


def honey(w, d, coat):
    yield from grip(c.rod(coat, "x", w - 2, 10, x=-1, z=(d - 10) / 2))
    for i, diameter in enumerate((18, 24, d, d, 24, 18)):
        yield c.rod(coat, "x", 4, diameter, x=w / 2 - 37 + 7 * i, z=(d - diameter) / 2)


def wheel(w, d, h, coat):
    length = d - w - 15
    yield from grip(c.rod(coat, "y", length, h, y=length / 2), "x")
    yield rounded(c.steel, 58, 8, h, y=length)
    yield B(c.steel, 15, w / 2 + 20, 6, y=length + w / 4 + 9, z=h / 2 + 1)
    yield c.rod(c.steel, "z", 3, w, y=d - w / 2, z=h / 2 - 2)
    yield c.rod(c.iron, "z", 15, 16, y=d - w / 2, z=h / 2 - 6)


def tenderizer(w, d, h, coat):
    yield from grip(c.rod(c.rubber, "x", 130, h, x=65))
    yield c.rod(coat, "x", w - 138, 18, x=(w + 120) / 2, z=h / 2 - 9)
    yield B(coat, 40, d - 4, h, x=w - 20)
    for z in (2, 10, 18):
        yield from c.row(5, 7, B(coat, 5, 5, 5, x=w - 20, y=d / 2 - 0.5, z=z))


def peeler(w, d, h, coat):
    yield from grip(c.rod(coat, "y", d * 0.62, h, y=0.31 * d), "x")
    for sign in (-1, 1):
        x = sign * (w / 2 - 6)
        yield tube(coat, (0, d * 0.59, h / 2), (x, d - 19, h / 2), 12)
        yield c.rod(coat, "y", 23, 12, x=x, y=d - 11.5, z=h / 2 - 6)
    yield from c.row(2, 6, B(c.steel, w - 9, 4, 2, y=d - 11, z=h / 2 - 1), "y")


def spatula(w, d, h, coat):
    yield from grip(rounded(coat, h * 1.18, d * 0.69, h, y=0.345 * d, corner=0.46), "x")
    yield shaped(
        c.white if coat == c.red else coat,
        w,
        0.34 * d,
        0.65 * h,
        ((0, 0.42, 1, 0.4), (0.13, 0.94, 0.91, 0.3), (0.88, 1, 0.62, 0.27), (1, 0.82, 0.22, 0.18)),
        y=0.83 * d,
        z=0.175 * h,
        axis="y",
    )


def scraper(w, d, h, coat):
    yield from grip(c.rod(coat, "x", w, h, y=h / 2), "z")
    yield B(c.steel, w, d - h + 2, 1.5, y=(d + h - 2) / 2, z=h / 2 - 0.75)
