"""Placement surfaces, storage fixtures and freestanding equipment."""

from ..construction import Block as B
from ..construction import brass, feet, glass, iron, rim, rod, row, rubber, steel, wood
from ..model import Site
from .parts import amber, lathe, paper, rounded, shaped, slate


def _top(stock, w, d, height, t=32):
    yield rounded(stock, w, d, t, z=height - t, name="top", corner=0.039, lip=0.108)
    yield Site("place", "top", ("place",), (0, 0, 1))


def console_tables(w, d, h, coat, n):
    yield from _top(coat, w, d, h)
    for leg in feet(steel, w - 36, d - 36, h - 51, 36, z=19):
        yield leg
        yield rod(iron, "z", 19, 33, x=leg.x, y=leg.y)
        yield rod(brass, "z", 16, 37, x=leg.x, y=leg.y, z=23)
    yield from rim(coat, w - 108, d - 108, 63, 21, z=h - 95)
    yield from row(2, w - 72, B(steel, 36, d - 108, 28, z=104))
    yield from row(n, (d - 108) / n, B(wood, w - 36, 0.821 * (d - 108) / n, 19, z=132), "y")
    yield from row(2, w - 72, B(iron, 28, d - 108, 31, z=h - 86))


def nightstands(w, d, h, coat, n):
    yield from _top(coat, w, d, h, 26)
    yield from feet(wood, w - 72, d - 62, 49, 33)
    yield from row(2, w - 38, B(coat, 19, d - 18, h - 75, z=49))
    yield B(wood, w - 57, 12, h - 75, y=d / 2 - 15, z=49)
    for i in range(n):
        z = 49 + i * (h - 75) / n
        yield B(coat, w - 57, d - 30, 18, y=-6, z=z, name=f"shelf_{i}")
        yield B(wood, w - 57, 5, 16, y=6.5 - d / 2, z=z + 1)
    yield B(wood, w - 57, d - 37, 12, y=-6, z=h - 38)


def record_consoles(w, d, h, coat, n):
    yield from _top(coat, w, d, h, 31)
    for x in (-w / 2 + 69, w / 2 - 69):
        yield from row(
            2,
            d - 116,
            shaped(steel, 49, 49, 126, ((0, 0.62, 0.62, 0.19), (1, 1, 1, 0.151)), x=x),
            "y",
        )
    yield B(coat, w, d, 29, z=126)
    yield from row(n + 1, (w - 23) / n, B(coat, 23, d - 21, h - 186, y=-10.5, z=155))
    yield B(wood, w, 21, h - 186, y=d / 2 - 10.5, z=155)
    yield from row(n, (w - 23) / n, B(steel, 0.47 * (w - 23) / n, 9, 16, y=4.5 - d / 2, z=155))


def potting_benches(w, d, h, coat, n):
    deck = 0.715 * h
    yield from _top(wood, w, d, deck, 37)
    yield from feet(coat, w - 58, d - 68, deck - 37, 46)
    yield from rim(coat, w - 150, d - 160, 87, 25, z=deck - 124)
    yield from row(2, w - 104, B(coat, 46, d - 160, 41, z=105))
    yield from row(6, (d - 160) / 6, B(wood, w - 72, (d - 160) / 6 - 7, 23, z=146), "y")
    yield from row(2, w - 104, B(coat, 46, 46, h - deck, y=d / 2 - 57, z=deck))
    for i in range(n):
        z = deck + (0.017 + 0.269 * i / n) * h
        yield B(coat, w - 58, 21, 0.201 * h / n, y=d / 2 - 90.5, z=z)
        yield from row(2, w - 104, rod(steel, "y", 5, 11, y=d / 2 - 103.5, z=z + 0.077 * h / n))
    yield B(wood, w - 92, 129, 21, y=d / 2 - 136, z=h - 21)


def work_islands(w, d, h, coat, n):
    yield from _top(wood, w, d, h, 57)
    yield B(slate, w - 191, d - 209, 96)
    yield B(coat, w - 117, d - 121, 34, z=96)
    yield from row(n + 1, (w - 146) / n, B(coat, 29, d - 121, h - 187, z=130))
    yield B(coat, w - 117, 14, h - 187, z=130)
    for i in range(n):
        pitch = (w - 146) / n
        x = (i - (n - 1) / 2) * pitch
        yield B(wood, pitch - 29, (d - 137) / 2, 25, x=x, y=-(d - 109) / 4, z=0.49 * h)
        yield B(coat, pitch - 29, 24, 83, x=x, y=78 - d / 2, z=h - 140)
    for x in (-w / 2 + 25, w / 2 - 25):
        yield rod(steel, "y", d - 216, 22, x=x, z=h - 219)
        yield from row(
            2, d - 259, B(steel, 44, 23, 31, x=x - (16 if x > 0 else -16), z=h - 223), "y"
        )


def display_counters(w, d, h, coat, n):
    # Open front with slim reflective shelf edges. Doors would obstruct picking.
    yield from _top(coat, w, d, h, 25)
    yield B(iron, w - 112, d - 114, 87)
    yield B(coat, w - 33, d - 37, 0.267 * h - 87, z=87)
    yield B(coat, w, d, 32, z=0.267 * h)
    bottom = 0.267 * h + 32
    yield B(glass, w - 72, 18, h - bottom - 25, y=d / 2 - 38, z=bottom)
    for y in (33 - d / 2, d / 2 - 33):
        yield from row(n + 1, (w - 62) / n, B(steel, 21, 23, h - bottom - 25, y=y, z=bottom))
    for f in (0.46, 0.71):
        yield B(glass, w - 54, d - 92, 13, z=f * h)
        yield B(steel, w - 48, 8, 17, y=42 - d / 2, z=f * h - 2)
        yield from row(n + 1, (w - 62) / n, B(coat, 24, d - 56, 17, z=f * h - 17))
    yield from row(
        n, (w - 62) / n, B(paper, 0.41 * (w - 62) / n, 4, 21, y=2 - d / 2, z=0.267 * h + 6)
    )


def shoe_benches(w, d, h, coat, n):
    yield from _top(coat, w, d, h, 46)
    yield B(wood, w - 29, d - 38, 18, z=h - 64)
    for x in (-w / 2 + 44, w / 2 - 44):
        yield from row(2, d - 93, B(coat, 37, 42, h - 64, x=x), "y")
        for z in (94, 0.46 * h, h - 92):
            yield B(coat, 37, d - 135, 28, x=x, z=z)
            yield from row(
                2, d - 104, rod(steel, "x", 7, 11, x=x + (18 if x > 0 else -18), z=z + 8), "y"
            )
    for z in (99, 0.46 * h + 5):
        yield from row(n, (d - 136) / n, rod(steel, "x", w - 118, 18, z=z), "y")


def raised_walkways(w, d, h, coat, n):
    deck = 0.292 * h
    yield from _top(coat, w, d, deck, 67)
    pitch = (d - 94) / (n - 1)
    for x in (49 - w / 2, w / 2 - 49):
        yield from row(n, pitch, B(steel, 93, 94, 24, x=x), "y")
        yield from row(n, pitch, B(steel, 64, 64, deck - 91, x=x, z=24), "y")
        yield from row(n, pitch, B(coat, 38, 38, h - deck - 41, x=x, z=deck), "y")
        yield B(coat, 28, d, 76, x=x, z=deck)
        yield rod(steel, "y", d, 41, x=x, z=h - 41)
        yield rod(steel, "y", d, 29, x=x, z=0.651 * h)
        yield from row(n, pitch, B(amber, 43, 43, 38, x=x, z=h - 136), "y")
    for y in (-d / 2 + 43, d / 2 - 43):
        yield from row(6, (w - 181) / 6, B(amber, (w - 181) / 12, 72, 3, y=y, z=deck))


def instrument_carts(w, d, h, coat, n):
    yield from _top(coat, w, d, h, 32)
    # Each caster has a tire, two axle caps, a fork and a swivel plate.
    for x in (-w / 2 + 43, w / 2 - 43):
        for y in (-d / 2 + 63, d / 2 - 63):
            yield rod(rubber, "x", 33, 94, x, y)
            yield rod(steel, "x", 56, 49, x, y, 22.5)
            yield from row(2, 42, B(coat, 8, 44, 68, x, y, 42))
            yield B(steel, 59, 61, 12, x, y, 110)
            yield rod(steel, "z", h - 154, 27, x, y, 122)
    for i in range(n):
        z = 156 + i * (h - 218) / n
        yield rounded(coat, w - 43, d - 52, 23, z=z, corner=0.081, name=f"tray_{i}")
        yield from row(2, w - 51, B(coat, 8, d - 62, 29, z=z + 23))
        yield B(coat, w - 59, 9, 29, y=d / 2 - 32, z=z + 23)
    yield from row(2, 0.711 * w, B(steel, 22, 29, 103, y=d / 2 - 39, z=h - 133))
    yield rod(steel, "x", 0.772 * w, 23, y=d / 2 - 39, z=h - 64)


def packing_stations(w, d, h, coat, n):
    deck = 0.701 * h
    yield from _top(wood, w, d, deck, 42)
    yield from feet(coat, w - 74, d - 76, deck - 42, 59)
    yield from rim(coat, w - 192, d - 194, 78, 34, z=deck - 120)
    yield B(coat, w - 192, 43, 95, y=d / 2 - 67.5, z=0.172 * h)
    yield from row(2, w - 136, B(coat, 46, 46, h - deck, y=d / 2 - 106, z=deck))
    yield rod(steel, "x", w - 113, 37, y=d / 2 - 106, z=h - 131)
    pitch = (w - 182) / n
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        dia = 163 - 19 * (i % 3)
        yield rod(iron, "x", 0.933 * pitch, 57, x=x, y=d / 2 - 106, z=h - 141)
        yield lathe(
            paper,
            dia,
            0.846 * pitch,
            ((0, 0.28), (0, 1), (1, 1), (1, 0.28), (0, 0.28)),
            x=x,
            y=d / 2 - 106,
            z=h - 112.5 - dia / 2,
            axis="x",
        )
        if i % 2 == 0:
            yield B(paper, 0.82 * pitch, 3, 147, x=x, y=d / 2 - 106 - 0.497 * dia, z=h - 259)
    yield B(steel, w - 76, 42, 31, y=d / 2 - 94, z=deck + 61)
