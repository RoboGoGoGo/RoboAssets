"""Loose household products in resting poses. Measurements in mm."""

from dataclasses import replace

from .. import construction as c
from ..construction import Block as B
from ..model import Marking
from . import books, paperboard
from .parts import grip, label, lathe, paper, rounded, screen, shaped, slate


def bin(w, d, h, coat, ribs):
    yield from grip(
        shaped(
            coat,
            w - 8,
            d - 8,
            h - 9,
            ((0, 0.86, 0.85, 0.08), (0.05, 0.88, 0.87, 0.09), (1, 1, 1, 0.07)),
        )
    )
    yield rounded(coat, w, d, 10, z=h - 10, corner=0.08)
    yield from c.rim(coat, w - 18, d - 18, 4, 6, z=h - 2)
    if ribs:
        yield from c.row(ribs, (w - 80) / ribs, B(coat, 10, d - 50, 5, z=h - 2))
    if ribs == 5:
        yield from c.row(2, w - 5, B(c.rubber, 9, 88, 22, z=h - 20))


def notebook(w, d, h, coat, n):
    for part in books.stationery(w, d, h, coat, n, "lab_notebook"):
        if isinstance(part, Marking):
            part = replace(part, text=f"{n} SUBJECT")
        yield part


def phone(w, d, h, coat, model):
    # Rest face down. The cameras are diagonal on the 15 and in line on the 16.
    yield from grip(rounded(coat, w, d, h, corner=0.17 if model != 1 else 0.07), "x")
    yield rounded(screen, w - 1.5, d - 1.5, 0.5, z=-0.3, corner=0.16 if model != 1 else 0.07)
    x = w / 2 - 16
    y = d / 2 - 17
    if model != 1:
        yield rounded(coat, 31 if model == 15 else 17, 32, 2, x=x, y=y - 4, z=h - 0.25, corner=0.43)
        yield c.rod(paper, "z", 1.9, 5, x=x - 12, y=y + 6, z=h - 0.1)
    for i in range(1 if model == 1 else 2):
        dx = (i - 0.5) * 13 if model == 15 else 0
        for mat, diam, thickness in ((c.iron, 14, 3), (screen, 11, 3.3), (c.glass, 6, 3.5)):
            yield c.rod(mat, "z", thickness, x=x + dx, y=y + 4 - i * 16, diameter=diam, z=h - 0.15)
    yield B(c.iron, 11, 1, 3, y=-d / 2, z=h / 2 - 1.5)


def tracker(d, h, coat):
    yield from grip(
        lathe(
            coat,
            d,
            h - 1,
            ((0, 0), (0, 0.49), (0.2, 0.86), (0.38, 1), (0.68, 1), (1, 0.84), (1, 0)),
        ),
        "x",
    )
    yield c.rod(c.steel, "z", 1.3, d * 0.81, z=h - 1.3)


def ssd(w, d, h, coat):
    yield from grip(rounded(coat, w, d, h, corner=0.1))
    for sign in (-1, 1):
        yield B(c.iron, 1, d - 6, h - 1, x=sign * (w / 2 - 0.5), z=0.5)
    yield B(c.rubber, 1, 10, 3, x=w / 2 - 0.45, z=2.5)
    yield B(c.white, 1, 1, 1, x=w / 2 - 0.45, y=-11, z=3.5)
    yield label("grip", "1 TB", size=(0.24, 0.13))


def flash_drive(w, d, h, coat):
    yield from grip(rounded(coat, w - 14, d, h, x=-7, corner=0.14))
    yield from c.row(2, 14, B(c.blue, 12, 5, h - 2, x=w / 2 - 8, z=1), "y")
    yield rounded(c.blue, 5, 19, h - 2, x=w / 2 - 2.5, z=1)
    yield B(c.iron, 1, 14, 6, x=-w / 2 + 0.4, z=h / 2 - 3)
    yield label("grip", "64 GB", size=(0.53, 0.4))


def remote(w, d, h, coat):
    yield from grip(rounded(coat, w, d, h - 3, corner=0.445, lip=0.24), "x")
    yield c.rod(c.red, "z", 3, 8, y=56, z=h - 3)
    for x, y in ((0, 18), (-10, 28), (10, 28), (0, 38)):
        yield rounded(c.purple, 10, 10, 3, x, y, h - 3)
    yield c.rod(c.purple, "z", 3, 13, y=28, z=h - 3)
    for y in (2, -11, -24):
        yield from c.row(3, 12, rounded(slate, 10, 8, 2, y=y, z=h - 3))
    for y in (-40, -53):
        yield from c.row(2, 18, rounded(c.white, 15, 10, 2, y=y, z=h - 3, corner=0.3))


def stick(w, d, h, coat):
    yield from grip(rounded(coat, w, d, h - 42, z=9, corner=0.47))
    yield rounded(coat, w - 2, d - 2, 10, corner=0.47)
    yield c.rod(c.white, "y", d, 9, z=1)
    yield rounded(slate, w - 1, d - 1, 3, z=h - 34, corner=0.46)
    yield rounded(coat, w, d, 32, z=h - 32, corner=0.47, lip=0.15)
    yield label(
        "grip",
        "SPORT" if coat == c.red else "FRESH",
        face="front",
        style="badge",
        size=(0.46, 0.26),
    )


def floss(w, d, h, coat):
    yield from grip(rounded(coat, w, d, h * 0.71, corner=0.4, lip=0.16))
    yield rounded(slate, w - 2, d - 2, 3, z=h * 0.71 - 1, corner=0.4)
    yield rounded(coat, w, d, h * 0.29 - 1, z=h * 0.71 + 1, corner=0.4, lip=0.18)
    yield label("grip", "MINT", face="front", style="badge", size=(0.52, 0.36))


def balm(d, h, coat):
    yield from grip(c.rod(coat, "z", h - 23, d - 0.5, z=7), "x")
    yield c.rod(coat, "z", 7, d)
    yield c.rod(coat, "z", 16, d, z=h - 16)
    yield c.rod(c.white, "z", 1.7, d, z=h - 18)
    for i in range(3):
        yield c.rod(c.iron, "z", 0.36, d, z=1 + 1.8 * i)


def sponge(d, h, coat):
    yield c.rod(coat, "z", 1, 0.6 * d, z=-0.2)
    yield from grip(
        lathe(
            coat,
            d,
            h,
            (
                (0, 0),
                (0, 0.6),
                (0.08, 0.81),
                (0.2, 0.95),
                (0.34, 1),
                (0.5, 0.95),
                (0.68, 0.77),
                (0.88, 0.41),
                (0.99, 0.1),
                (1, 0),
            ),
        ),
        "x",
    )


def stapler(w, d, h, coat):
    yield rounded(coat, w, d, 7, corner=0.31)
    yield B(c.steel, 18, 20, 2, x=21, z=7)
    yield c.rod(c.iron, "y", d - 2, 24, x=-23, z=4)
    yield B(c.steel, w - 7, d - 9, 10, z=16)
    yield from grip(rounded(coat, w, d, h - 25, z=25, corner=0.38, lip=0.18))


def eraser(w, d, h, coat):
    yield rounded(coat, w, d, h, corner=0.07)
    yield from grip(B(c.blue, w - 16, d + 0.4, h + 0.4, x=4, z=-0.2))
    yield label("grip", "PLASTIC", size=(0.75, 0.38))


def sharpener(w, d, h, coat):
    yield from grip(
        shaped(coat, w, d, h, ((0, 1, 1, 0.12), (1, 1, 0.62, 0.13, 0, -0.19)), axis="x")
    )
    yield c.rod(c.iron, "x", 1, 8, x=-w / 2 + 0.4, z=2)
    yield B(c.steel, 21, 6, 1.5, y=2, z=h - 1)
    yield c.rod(c.iron, "z", 1, 4, y=2, z=h)


def glue(d, h, coat):
    yield from grip(c.rod(coat, "z", h - 25, d - 1, z=9), "x")
    yield c.rod(c.orange, "z", 9, d)
    yield c.rod(c.orange, "z", 16, d, z=h - 16)
    yield c.rod(c.purple, "z", 7, d, z=16)
    yield c.rod(c.blue, "z", 5, d, z=52)


def yo_yo(d, h, coat):
    side = h / 2 - 2
    contour = ((0, 0), (0, 0.43), (0.15, 0.75), (0.4, 0.93), (0.5, 1), (0.94, 1), (1, 0.96), (1, 0))
    yield from grip(lathe(coat, d, side, contour), "x")
    yield c.rod(c.steel, "z", 6, 8, z=side - 1)
    yield lathe(coat, d, side, tuple((1 - z, r) for z, r in reversed(contour)), z=h - side)
    yield c.rod(c.yellow, "z", 1, 20, z=h - 0.8)


def harmonica(w, d, h, coat):
    yield from grip(B(c.rubber, w, d, 7, z=h / 2 - 3.5), "x")
    for z in (0, h / 2 + 3):
        yield rounded(coat, w - 1, d - 2, h / 2 - 3, z=z, corner=0.13, lip=0.21)
    yield from c.row(10, 9, B(slate, 6, 1, 5, y=-d / 2, z=h / 2 - 2.5))
    yield from c.row(2, 92, c.rod(c.iron, "z", 1, 3, z=h - 0.5))
    yield label("body_2", "20", size=(0.27, 0.45), style="paper")


def puck(d, h, coat):
    yield from grip(c.rod(coat, "z", h, d), "x")
    for z in (0, h - 0.8):
        yield c.rod(c.iron, "z", 0.8, d - 6, z=z)


def deck(w, d, h, coat):
    tin = h > 25
    yield from grip(rounded(coat, w, d, h - 2, corner=0.1 if tin else 0.04), "x")
    yield rounded(c.steel if tin else paper, w, d, 2, z=h - 2, name="lid")
    yield label("lid", "CARD GAME" if tin else "PLAYING\nCARDS", size=(0.75, 0.47), style="badge")


def box(w, d, h, coat, n, title):
    yield from paperboard.pantry_boxes(w, d, h, replace(paper, finish=coat.finish), n, title)


def can(d, h, n, coat, title):
    yield from grip(c.rod(coat, "z", h - 4, d - 2, z=2), "x")
    for z in (0, h - 2):
        yield c.rod(c.steel, "z", 2, d, z=z)
    for i in range(n):
        yield c.rod(c.steel, "z", 1.5, d, z=6 + 3 * i)
    yield B(paper, d * 0.55, 3, h * 0.37, y=1.9 - d / 2, z=h * 0.38, name="wrap")
    yield label("wrap", title, face="front", style="paper")


def crisp(d, h, n, coat, title):
    yield from grip(c.rod(coat, "z", h - 9, d - 2, z=2), "x")
    yield c.rod(c.steel, "z", 2, d)
    yield c.rod(c.white, "z", 7, d, z=h - 7)
    for i in range(n):
        yield c.rod(c.yellow, "z", 2, d, z=11 + 5 * i)
    yield B(paper, 42, 3, 48, y=1.9 - d / 2, z=h * 0.44, name="wrap")
    yield label("wrap", title, face="front", style="badge")


def cell(d, h, button, coat):
    yield from grip(c.rod(coat, "z", h - 3, d, z=1), "x")
    yield c.rod(c.steel, "z", 1, d - 0.4)
    yield c.rod(c.iron, "z", 1, d, z=h - 2)
    yield c.rod(c.steel, "z", 1, button, z=h - 1)
    yield c.rod(c.yellow, "z", 2, d, z=h - 5)


def coin(d, h, coat):
    yield from grip(c.rod(coat, "z", h - 0.5, d, z=0.5), "x")
    yield c.rod(c.iron, "z", 0.25, d - 1, z=0.25)
    yield c.rod(coat, "z", 0.25, d - 2)
