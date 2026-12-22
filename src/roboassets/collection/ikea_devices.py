"""IKEA lighting, audio and smart-home assemblies in millimetres."""

from math import cos, pi, sin, sqrt

from .housewares import rail, rim, slab
from .parts import orbit


def _capsule(m, mat, x, z, radius, length, h):
    gap = length / 2 - radius
    outline = [
        (x + radius * cos(a), s * gap + radius * sin(a))
        for s in (1, -1)
        for a in (pi * (i / 32 + (s < 0)) for i in range(33))
    ]
    m.plate(mat, outline, z, h, edge=min(h / 3, 1))


def _remote(m, x, c, wheel):
    _capsule(m, c, x, 10, 25.5, 76, 20)
    _capsule(m, "bbbcb8", x, 19.9, 24.6, 74, 0.8)
    _capsule(m, c, x, 21, 24, 73, 2.2)
    if wheel:
        m.cylinder("aaa9a1", x, 12, 22, 22.7, 1.5)
        slab(m, "f8f5ee" if c == "d0bca8" else c, 23.5, 22.2, 3.1, 1, x, 12)
        for i in range(-1, 2):
            m.cylinder("474848", x + 5 * i, -16, 22.1, 0.72, 0.35)
    else:
        for y, r in [(-21, 3.9), (21, 7.3)]:
            m.oval(c, x, y, 22, 2 * r, 2 * r, 2.5)
        m.cylinder("555653", x, 0, 22.1, 0.65, 0.35)


def _display(m, digits, pitch, *, front=False):
    segments = {"0": "abcdef", "1": "bc", "2": "abged", "5": "afgcd", "7": "abc", ":": ""}
    for i, char in enumerate(digits):
        x = (i - (len(digits) - 1) / 2) * 6
        dots = set()
        for s in segments[char]:
            if s in "agd":
                dots.update((x + j, 4 - 4 * "agd".index(s)) for j in (-1, 0, 1))
            else:
                dots.update(
                    (x + (2 if s in "bc" else -2), j * (1 if s in "bf" else -1)) for j in (1, 2, 3)
                )
        if char == ":":
            dots.update([(x, 2), (x, -2)])
        for u, v in sorted(dots):
            if front:
                m.cylinder("ffffff", u * pitch, -19, 19 + v * pitch, pitch * 0.4, 0.55, "y", 12)
            else:
                m.cylinder("ffffff", u * pitch, v * pitch, 19, pitch * 0.4, 0.55, sides=12)


def build(m, kind, c):
    cyl = m.cylinder
    if kind in ("dual", "wheel", "dual_set", "wheel_set"):
        if kind.endswith("_set"):
            for i, tint in enumerate(("d0bca8", "b94e3c", "427665")):
                _remote(m, (i - 1) * 51, tint, kind == "wheel_set")
        else:
            _remote(m, 0, c, kind == "wheel")
    elif kind == "leak":
        _capsule(m, c, 0, 10, 25.5, 76, 20)
        _capsule(m, "dcdbd5", 0, 20, 25, 75, 1)
        _capsule(m, c, 0, 22.5, 25.5, 76, 5)
        cyl("484844", 0, 18, 25, 0.9, 0.4)
        for count, r in [(1, 0), (7, 2.7), (14, 5.2)]:
            for x, y in orbit(count, r):
                cyl("737370", x, y - 14, 25, 0.58, 0.4, sides=12)
    elif kind == "thermometer":
        slab(m, c, 8, 32, 16)
        slab(m, "d2d0c9", 16, 31.8, 0.7)
        slab(m, "dedcd7", 17.5, 32, 3)
        _display(m, "70", 2.3)
        m.ring("ffffff", 16, 9, 19, 2, 0.4, 1.1)
    elif kind == "air_monitor":
        m.box(c, 0, 0, 19, 89, 37, 38, 17)
        m.box("dedbd3", 0, -18, 19, 80, 2, 32, 0.8)
        _display(m, "5:12", 1.65, front=True)
        for x in (-21, 0, 21):
            slab(m, c, 38, 4, 1, 0.4, x)
    elif kind == "contact_pair":
        _capsule(m, c, -5, 7, 8, 76, 14)
        _capsule(m, c, 7.5, 5, 4.5, 75, 10)
        cyl("4e5050", -5, 29, 14, 0.8, 0.4)
        cyl("d8d7d1", -5, 17, 14, 3.5, 1)
        m.box("d3d3ce", -5, -22, 14, 15, 0.6, 0.3)
    elif kind in ("charger_tray", "tealight"):
        if kind == "charger_tray":
            _capsule(m, c, 0, 6, 25.5, 203, 12)
            _capsule(m, "dbdad6", 0, 12, 24.1, 200, 1)
            _capsule(m, c, 0, 13, 23.7, 199, 2)
            # Each light sits in a separate dock on the charging rail.
            centers = [-72, -24, 24, 72]
        else:
            centers = [-60, -20, 20, 60]
        for y in centers:
            z = 0
            if kind == "charger_tray":
                cyl("d2d0c7", 0, y, 14, 22, 1)
                z = 14.2
            slab(m, c, z + 10, 20, 20, 1, 0, y)
            cyl("f8f6ef", 0, y, z + 20, 18, 0.7)
            m.turn(
                "opal", 0, y, z + 20, [(0, 0), (2.4, 0), (2.7, 4), (1.4, 10), (0.4, 13), (0, 13)]
            )
    elif kind == "drum_light":
        cyl(c, 0, 0, 30, 126, 60, sides=96)
        cyl("opal", 0, 0, 0, 121, 6, sides=96)
        for z in (5, 55):
            rim(m, c, z, 125, 1.7)
    elif kind == "flush":
        m.turn(
            c,
            0,
            0,
            0,
            [
                (0, 0),
                (14, 0),
                (58, 3),
                (101, 11),
                (123, 21),
                (127, 27),
                (127, 31),
                (119, 36),
                (115, 38),
                (112, 60),
                (107, 64),
                (0, 64),
            ],
        )
        cyl("bebfbd", 0, 0, 64, 101, 2)
        cyl(c, 0, 0, 70, 98, 12)
    elif kind == "woven_lamp":
        slab(m, "reed", 8, 86, 16)
        cyl("ceramic", 0, 0, 34, 33, 40)
        m.oval("opal", 0, 0, 108, 110, 110, 145)
        for h in (16, 238):
            rim(m, "reed", h, 86, 4)
        for x, y in orbit(38, 97):
            rail(
                m,
                c,
                5,
                (x * 0.8, y * 0.8, 6),
                (x, y, 18),
                (x, y, 236),
                (x * 0.8, y * 0.8, 248),
                (x * 0.72, y * 0.72, 243),
            )
    elif kind in ("sound_stand", "sound_stripe", "sound_wall"):
        z = 100 if kind == "sound_wall" else 138
        cyl(c, 0, 0, z, 97, 30, "y", 96)
        fabric = {"sound_wall": "mesh", "sound_stripe": "sage", "sound_stand": "cotton"}[kind]
        cyl(fabric, 0, -15, z, 95, 2, "y", 96)
        if kind != "sound_wall":
            slab(m, c, 5, 65, 10)
            cyl(c, 0, 0, 27, 6, 43)
        if kind == "sound_stripe":
            for i in range(-3, 4):
                t = i * 25
                half = sqrt(94**2 - t * t)
                for offset, mat in [(-2, "2f3732"), (1, "flax"), (4, "c7947d")]:
                    a = t + offset
                    rail(
                        m,
                        mat,
                        1.6,
                        ((a - half) * 0.707, -16, z + (a + half) * 0.707),
                        ((a + half) * 0.707, -16, z + (a - half) * 0.707),
                    )
        m.box("steel", -36, -16, z + 79, 6, 2, 9)
    elif kind == "scale":
        m.box("black", 0, 0, 8, 197, 152, 16, 7)
        m.box(c, 0, 0, 16, 196, 151, 4, 1.9)
        rim(m, "888888", 18, 58, 0.6, 20)
        m.box("screen", -69, 0, 18, 17, 58, 0.6)
        for y in (-57, 57):
            m.ring("999999", -70, y, 18, 8, 0.6, 7)
    elif kind == "extractor":
        m.box(c, 0, 0, 65, 762, 473, 100, 10)
        m.box(c, 0, 65, 130, 740, 330, 70, 6)
        for x in (-173, 173):
            m.box("iron", x, 0, 9, 323, 297, 14, 5)
            for i in range(14):
                m.box("steel", x, i * 19 - 124, 3, 317, 5, 6)
        for i in range(5):
            m.box("black", 214 + i * 21, -236, 64, 16, 6, 12)
    elif kind == "led_driver":
        m.box(c, 0, 0, 10, 240, 54, 20, 3)
        for x in (-98, 98):
            m.box("d3d2ce", x, 0, 20, 1, 50, 0.6)
        for i in range(6):
            m.box("575955", 116, (i - 2.5) * 7, 10, 9, 5, 7)
    else:
        raise ValueError(kind)
