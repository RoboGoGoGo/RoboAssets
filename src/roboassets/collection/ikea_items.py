"""Product-specific seating, housewares and garden furniture."""

from math import pi

import numpy as np

from .forms import _strip
from .housewares import corners, rail, rim, shell, slab, vessel
from .parts import orbit


def _crossback(m, kind, c):
    stool = kind == "stool"
    seat = 629 if kind == "bar" else 451
    back = 921 if kind == "bar" else 911
    m.box(c, 0, 0, seat - 12, 400, 355, 24, 7)
    for s in (-1, 1):
        for y in (-145, 145):
            m.box(c, s * 172, y, (seat - 24) / 2, 33, 33, seat - 24, 3)
        m.box(c, s * 172, 0, seat - 48, 22, 294, 56)
        m.box(c, 0, s * 145, seat - 48, 348, 26, 55)
        if stool:
            for d in (-1, 1):
                rail(m, c, 12, (s * 172, -148, 222 - d * 135), (s * 172, 148, 222 + d * 135))
        else:
            m.box(c, s * 172, 145, (back + seat) / 2, 33, 33, back - seat + 3)
            rail(m, c, 11, (s * 172, 145, seat + 33), (-s * 172, 145, back - 70))
    if not stool:
        m.box(c, 0, 145, back - 32, 393, 39, 64, 4)
        m.box(c, 0, 145, seat + 32, 350, 25, 23)
    if kind == "bar":
        for s in (-1, 1):
            m.box(c, s * 172, 0, 210, 22, 300, 30)
        m.box("steel", 0, -145, 210, 353, 23, 30)


def _swivel(m, kind, c):
    frame = "white"
    for x, y in orbit(5, 303, pi / 2):
        m.cylinder("b7b6b0", x, y, 28, 28, 48, "x")
        m.cylinder(frame, x, y, 28, 22, 50, "x")
        m.cylinder(frame, x, y, 64, 12, 35)
        rail(m, frame, 16, (0, 0, 129), (x * 0.8, y * 0.8, 94), (x, y, 76))
    m.cylinder(frame, 0, 0, 196, 35, 207)
    m.cylinder("chrome", 0, 0, 329, 22, 128)
    slab(m, frame, 384, 101, 47, 12)
    slab(m, c, 435, 248, 72, 31, aspect=0.91, power=0.63)
    if kind == "split":
        slab(m, frame, 411, 247, 39, 19, aspect=0.88, power=0.58)
        for s in (-1, 1):
            rail(m, frame, 16, (s * 80, 135, 407), (s * 128, 210, 475), (s * 145, 218, 647))
        shell(
            m,
            c,
            [(45, 0), (156, 21), (200, 52), (212, 92), (208, 112), (134, 133), (48, 139)],
            pos=(0, 280, 799),
            axis=(0, -1, 0.06),
            aspect=1.33,
            power=0.8,
        )
    elif kind == "mesh":
        m.box("fabric", 0, 202, 773, 435, 41, 640, 19)
        for s in (-1, 1):
            rail(m, frame, 14, (s * 202, 200, 440), (s * 202, 200, 1084))
        m.box(c, 0, 189, 1060, 432, 79, 156, 38)
        m.oval(c, 0, 171, 593, 391, 95, 128)
    else:
        shell(
            m,
            c,
            [(88, 0), (202, 12), (238, 37), (235, 76), (202, 99), (90, 105)],
            pos=(0, 237, 675),
            axis=(0, -1, 0.11),
            aspect=1.13,
            power=0.59,
        )
        m.box(c, 0, 134, 690, 4, 6, 346)
    if kind != "armless":
        for s in (-1, 1):
            if kind == "split":
                rail(m, frame, 20, (s * 145, 0, 411), (s * 262, 0, 431), (s * 274, 0, 615))
                m.box(frame, s * 274, 0, 617, 85, 221, 29, 14)
            else:
                rail(
                    m,
                    frame,
                    11,
                    (s * 180, -49, 421),
                    (s * 260, -114, 466),
                    (s * 260, -114, 657),
                    (s * 260, 168, 675),
                    (s * 190, 185, 661),
                )


def _blade():
    # The spoon end widens and cups around a heel, tapering into a hooked shaft.
    rings = []
    for z, w, d in [
        (0, 13, 3),
        (6, 23, 5),
        (22, 26, 6),
        (110, 24, 7),
        (275, 17, 5),
        (503, 12, 4),
        (568, 11, 3),
    ]:
        a = np.linspace(-1, 1, 24)
        rings.append(
            [(t * w, t * t * d + offset, z) for offset, ts in [(-2, a), (2, a[::-1])] for t in ts]
        )
    return _strip(rings, ends=True)


def build(m, kind, c):
    box = m.box
    cyl = m.cylinder
    if kind in ("stool", "bar", "chair"):
        _crossback(m, kind, c)
    elif kind in ("split", "mesh", "armless", "conference"):
        _swivel(m, kind, c)
    elif kind == "triangular":
        for h in (12, 429):
            m.plate(c, [(-165, -144), (165, -144), (0, 145)], h, 24, edge=5)
        for x in (-1, 1):
            m.plate(c, [(x * 165, -144), (0, 145), (0, 111), (x * 130, -144)][::-x], 220, 400)
        box(c, 0, -135, 220, 282, 19, 409, 5)
    elif kind in ("platform", "panel_bed"):
        solid = kind == "panel_bed"
        for x, y in corners(1520, 2000):
            box(c, x, y, 136, 36, 36, 272)
        for s in (-1, 1):
            box(c, s * 761, 0, 333 if solid else 235, 34, 2040, 150 if solid else 70)
            if solid:
                h = 660 if s == 1 else 410
                box(c, 0, s * 1022, h / 2, 1591, 36, h, 4)
            else:
                box(c, 0, s * 1012, 235, 1555, 36, 70)
        for i in range(17):
            box("maple", 0, 113 * (i - 8), 338 if solid else 228, 1499, 79, 12)
    elif kind == "shelf_stand":
        for s in (-1, 1):
            for y in (-144, 144):
                rail(m, c, 21, (s * 204, y, 17), (s * 107, y, 1145))
        for z, w in [(152, 424), (583, 344), (1001, 265)]:
            for j in range(5):
                box(c, 0, 59 * (j - 2), z, w, 55, 24)
            for s in (-1, 1):
                box(c, s * (w / 2 - 22), 0, z - 27, 36, 309, 31)
    elif kind == "trellis":
        for x, y in corners(674, 254):
            box(c, x, y, 749 if y > 0 else 295, 24, 24, 1498 if y > 0 else 590)
        for z in (90, 480):
            box(c, 0, 0, z, 682, 273, 26)
        for s in (-1, 1):
            box(c, 0, s * 137, 600, 694, 20, 267)
            box(c, s * 337, 0, 600, 21, 272, 267)
        for i in range(7):
            box(c, 0, 128, 765 + 115 * i, 677, 8, 8)
        for j in range(-2, 3):
            box(c, j * 114, 128, 1097, 8, 8, 739)
    elif kind in ("plant_wheels", "plant_disc"):
        tall = kind == "plant_wheels"
        z = 68 if tall else 29
        slab(m, c, z, 155, 9)
        m.ring(c, 0, 0, z + 14, 155, 30, 151)
        if not tall:
            rim(m, c, z + 4, 72, 2)
        for x, y in orbit(4, 128, pi / 4):
            cyl("steel", x, y, z * 0.68, 6, z * 0.63)
            cyl("rubber", x, y, z * 0.3, z * 0.3, 16, "x")
            cyl("steel", x, y, z * 0.3, z * 0.19, 18, "x")
    elif kind == "wood_leg":
        cyl(c, 0, 0, 47, 14.5, 94)
        m.plate("steel", [(-34, -34), (54, -34), (-34, 54)], 95, 4)
        for x, y in [(-25, -25), (31, -25), (-25, 31)]:
            cyl("iron", x, y, 97, 2.4, 0.8)
    elif kind == "square_leg":
        box(c, 0, 0, 48, 44, 44, 96)
        cyl("steel", 0, 0, 103, 4, 17)
    elif kind == "shoehorn":
        m.sculpt(c, _blade)
        for x in (-6, 0, 6):
            rail(m, c, 4, (x, 1, 562), (x, 1, 602), (x, 35, 610), (x, 69, 589), (x, 69, 559))
    elif kind == "slicer":
        slab(m, c, 5, 51, 10, aspect=0.97)
        for j in range(-4, 5):
            y = j * 9
            inset = 20 - abs(j) * 4
            points = [
                (-49, 7),
                (48, 7),
                (48, 13),
                (31, 22),
                (19, 30),
                (11, 35),
                (0, 36),
                (-11, 35),
                (-19, 30),
                (-31, 22),
                (-49, 14),
            ]
            m.plate(c, [(x, z - (inset if abs(x) < 20 else 0)) for x, z in points], y, 6, side=True)
            rail(m, "steel", 0.64, (-51, y + 4, 16), (65, y + 4, 16))
        for x in (-51, 65):
            cyl("steel", x, 0, 16, 2.3, 87, "y")
        for y in (-42, 42):
            rail(m, "steel", 2, (-51, y, 16), (65, y, 16))
        box(c, -47, 0, 12, 12, 80, 11)
    elif kind == "jar":
        shell(
            m,
            c,
            [
                (42, 0),
                (51, 3),
                (54, 10),
                (54, 69),
                (51, 78),
                (44, 86),
                (42, 92),
                (47, 96),
                (47, 99),
                (40, 101),
                (34, 101),
                (34, 88),
            ],
        )
        rim(m, "33231e", 98, 46, 2)
        slab(m, "clay_brown", 105, 41, 11, 4)
    elif kind == "holder":
        vessel(
            m, c, [(56, 0), (63, 6), (63, 114), (53, 125), (53, 132), (65, 140), (65, 149)], gauge=6
        )
    elif kind == "pourer":
        shell(
            m,
            c,
            [(25, 0), (30, 5), (30, 133), (27, 142), (19, 148), (20, 154), (25, 156), (25, 160)],
        )
        rim(m, "clay_brown", 158, 25, 2)
        cyl("steel", 0, 0, 161, 19, 6)
        cyl("steel", 0, 0, 177, 4, 29)
        cyl("steel", -6, 0, 190, 4, 17, "x")
        cyl("black", -14.5, 0, 190, 2.6, 1, "x")
    elif kind == "shakers":
        for j in (-1, 1):
            shell(
                m,
                c,
                [(24, 0), (27, 5), (27, 76), (23, 85), (19, 92), (22, 97), (21, 101), (12, 102)],
                pos=(j * 27, 0, 0),
            )
            for x, y in orbit(5 + j, 6):
                cyl("292220", j * 27 + x, y, 102, 1, 0.55)
    elif kind == "pot":
        vessel(m, c, [(98, 0), (110, 8), (114, 102)], gauge=4)
        for z, r in [(104, 111), (117, 95), (125, 78), (131, 57)]:
            slab(m, c, z, r, 14, 4)
        for side in (-1, 1):
            rail(
                m,
                c,
                8,
                (side * 110, -31, 92),
                (side * 149, -34, 96),
                (side * 149, 34, 96),
                (side * 110, 31, 92),
            )
        cyl("steel", 0, 0, 141, 12, 17)
        slab(m, "steel", 152, 28, 12, 4)
    elif kind == "steamer":
        for z in (0, 54):
            vessel(m, c, [(109, z), (114, z + 5), (114, z + 57)], base=z + 5)
            for h in (9, 48):
                rim(m, "reed", z + h, 113, 1.5)
        slab(m, c, 124, 114, 30)
        for i in range(-6, 7):
            box("reed", i * 15, 0, 139, 10, 2 * (108**2 - (i * 15) ** 2) ** 0.5, 3)
        rail(m, "reed", 4, (-26, 0, 137), (-17, 0, 151), (17, 0, 151), (26, 0, 137))
    else:
        raise ValueError(kind)
