"""Electrical accessories, mounting hardware and storage fittings."""

from math import cos, pi, sin

from .housewares import corners, rail, rim, slab, tub
from .parts import orbit

steel = "steel"
dark = "blackmetal"


def build(m, k, c):
    b = m.box
    cyl = m.cylinder
    if k in (
        "cord",
        "battery_cord",
        "braid",
        "long_usb",
        "usb",
        "outdoor_cord",
        "extension",
        "supply",
    ):
        wire = 4 if k in ("extension", "outdoor_cord", "cord") else 2
        n = {"long_usb": 8, "outdoor_cord": 10, "extension": 6, "usb": 3}.get(k, 4)
        radius = 116 if wire == 4 else 53
        pts = [
            (radius * cos(t * pi / 24), radius * sin(t * pi / 24), wire * (1 + t / 23))
            for t in range(48 * n + 1)
        ]
        rail(m, c, wire, *pts)
        if k in ("braid", "long_usb", "outdoor_cord"):
            b(
                "navy" if k != "outdoor_cord" else "sage",
                -radius,
                0,
                wire * (n + 1),
                wire * 3,
                22,
                wire * (n * 2 + 3),
                3,
            )
        for j, (x, y, z) in enumerate([pts[0], pts[-1]]):
            s = 1 if j else -1
            rail(m, c, wire, (x, y, z), (x, s * 44, z), (x + 21, s * 65, z))
            if wire == 4 or k in ("battery_cord", "supply"):
                b(c, x + 21, s * 78, z, 29, 38, 23, 7)
                if k == "cord":
                    cyl(c, x + 21, s * 88, z, 17, 42, "y")
                    cyl("opal", x + 21, s * 108, z, 12, 7, "y")
                elif j:
                    for offset in (-6, 6):
                        b(steel, x + 21 + offset, 103, z, 2, 17, 7)
                else:
                    for offset in (-6, 6):
                        b(dark, x + 21 + offset, -97, z, 2, 2, 7)
            else:
                b(c, x + 21, s * 74, z, 13, 24, 7, 3)
                b(steel, x + 21, s * 89, z, 10, 9, 4)
                b(dark, x + 21, s * 93, z, 7, 2, 2)
    elif k in ("strip3", "strip5", "strip6", "adapter", "plug", "weather_plug"):
        n = int(k[-1]) if k.startswith("strip") else 3 if k == "adapter" else 1
        w = 59 * n
        b(c, 0, 0, 18, w, 94 if k == "adapter" else 49, 36, 13)
        for y in [-21, 21] if k == "adapter" else [0]:
            for i in range(n):
                x = (i - (n - 1) / 2) * 55
                cyl(c, x, y, 36, 19, 3)
                for a in (-6, 6):
                    b(dark, x + a, y + 4, 37, 2, 8, 2, 0.8)
                cyl(dark, x, y - 8, 37, 2.4, 2)
        if k.startswith("strip") or k == "weather_plug":
            rail(m, c, 5, (w / 2 - 7, 0, 16), (w / 2 + 34, 0, 16), (w / 2 + 82, 31, 15))
            b(c, w / 2 + 82, 32, 15, 34, 22, 23, 6)
            for a in (-6, 6):
                b(steel, w / 2 + 104, 32 + a, 15, 14, 2, 6)
        else:
            for a in (-6, 6):
                b(steel, a, 0, -8, 2, 19 * 0.3, 21)
    elif k in ("dial", "dome_sensor", "sensor_disk"):
        if k == "sensor_disk":
            slab(m, c, 8, 38, 16, 5)
            cyl("opal", 0, 0, 16, 33, 2)
            m.oval(c, 24, 0, 17, 9, 9, 7)
        elif k == "dial":
            slab(m, c, 11, 26, 22, 8, aspect=1.55, power=0.57)
            cyl(c, 0, 9, 22, 22, 4)
            for x in (-5, 0, 5):
                cyl(dark, x, -21, 22, 1, 2)
        else:
            slab(m, c, 12, 32, 24, 9)
            m.oval("opal", 0, 0, 23, 46, 46, 27)
            cyl(dark, 0, -26, 24, 1.7, 2)
    elif k in ("filter_table", "purifier"):
        if k == "purifier":
            cyl(c, 0, 0, 275, 267, 167, "y")
            cyl("fabric", 0, -87, 275, 253, 17, "y")
            for x in (-153, 153):
                rail(m, c, 15, (x, -86, 11), (x, 0, 116), (x, 86, 11))
        else:
            cyl(c, 0, 0, 405, 238, 138)
            slab(m, "white_oak", 490, 273, 34, 8)
            for x, y in corners(307, 307):
                rail(m, "white_oak", 21, (x * 1.17, y * 1.17, 7), (x, y, 396))
            cyl(dark, 180, 0, 506, 18, 8)
    elif k in ("cartridge", "foam_filter"):
        if k == "cartridge":
            slab(m, "mesh", 12, 99, 24)
            for r in (34, 66, 98):
                rim(m, c, 24, r, 3)
            for x, y in orbit(12, 98):
                rail(m, c, 2, (0, 0, 25), (x, y, 25))
            cyl(c, 0, 0, 25, 13, 7)
        else:
            b("mesh", 0, 0, 7, 285, 231, 12, 4)
            for y in (-115, 115):
                b(c, 0, y, 8, 291, 7, 16)
            for x in (-142, 142):
                b(c, x, 0, 8, 7, 231, 16)
            for i in range(26):
                b(c, i * 10 - 125, 0, 13, 2, 223, 3)
    elif k in ("sandbags", "cutting", "boards"):
        if k == "sandbags":
            for x, y in orbit(4, 170, pi / 4):
                b(c, x, y, 45, 229, 229, 89, 42)
                b(c, x, y, 46, 247, 247, 5, 2)
                cyl("rubber", x, y, 89, 13, 7)
        elif k == "boards":
            b(c, 0, 0, 12, 351, 95, 24, 8)
            for i, mat in enumerate(["cotton", "white", "mint"]):
                b(mat, 0, 30 - i * 30, 124 - i * 18, 341 - i * 32, 17, 222 - i * 34, 8)
        else:
            b(c, 0, 0, 7, 331, 211, 14, 7)
            b("d4d1ce", 120, 0, 14, 19, 68, 2, 1)
    elif k in ("pantry", "open_tub", "container", "bento", "wire_bin", "sugar_bin"):
        tub(m, c, 0, 0, 0, 198, 143, 142, 4)
        for y in (-71, 71):
            b(c, 0, y, 139, 204, 7, 12)
        for x in (-99, 99):
            b(c, x, 0, 139, 7, 143, 12)
        if k in ("pantry", "container", "bento"):
            b("white" if k != "bento" else "mint", 0, 0, 149, 207, 152, 11, 5)
            if k == "container":
                for x in (-103, 103):
                    b("powder", x, 0, 142, 7, 85, 24, 3)
        if k == "wire_bin":
            for y in (-72, 72):
                for x in range(-92, 93, 9):
                    b("iron", x, y, 71, 2, 2, 132)
    elif k in ("bits", "drills", "kit", "case", "cells"):
        tub(m, c, 0, 0, 0, 199, 158, 36, 6)
        b(c, 0, 79, 94, 198, 9, 149, 4)
        for y in (-41, 34):
            b("powder", 0, y, 13, 185, 18, 21)
        n = {"kit": 5, "drills": 10, "bits": 13, "case": 6, "cells": 6}[k]
        for i in range(n):
            x = (i - (n - 1) / 2) * 176 / n
            cyl(steel, x, 0, 26, 4, 118, "y", 6)
            cyl(dark if k != "cells" else "flax", x, -23, 26, min(11, 74 / n), 62, "y")
            cyl(steel, x, 51, 26, 2, 24, "y")
    elif k in ("hex", "corner_pull", "tray_rack"):
        if k == "hex":
            cyl(c, 0, 0, 2, 31, 4, "z", 6)
        else:
            cyl(steel, 0, 0, 174, 11, 348)
            for z in (15, 222):
                slab(m, c, z, 180, 12, 6, aspect=0.69, power=0.42)
                m.loop(c, 0, 0, z + 51, 320, 171, 5)
                for x in (-160, 160):
                    cyl(c, x, 0, z + 24, 6, 56)
    elif k in (
        "pull",
        "rail_handle",
        "mounting",
        "connector",
        "angle",
        "hinge",
        "fold_hook",
        "arch_leg",
        "foot",
        "framed",
    ):
        if k == "pull":
            rail(m, c, 6, (-88, 0, 3), (-88, 0, 37), (88, 0, 37), (88, 0, 3))
            for x in (-88, 88):
                cyl(c, x, 0, 5, 11, 10)
        elif k == "rail_handle":
            for z in (3, 32):
                b(c, 0, 0, z, 152, 31, 6)
            b(c, 0, 13, 17, 152, 5, 31)
        elif k == "framed":
            b(c, 0, 0, 470, 456, 140, 940)
            for x in (-208, 208):
                b(c, x, -72, 470, 41, 31, 940)
            for z in (19, 921):
                b(c, 0, -72, z, 430, 31, 38)
        elif k in ("foot", "arch_leg"):
            b(c, 0, 0, 55, 31, 31, 108, 4)
            b(c, 0, 0, 106, 63, 48, 7, 3)
            if k == "arch_leg":
                rail(m, c, 10, (0, 0, 51), (0, 0, 85), (28, 0, 101))
            else:
                b("rubber", 0, 0, 6, 28, 28, 12)
        elif k == "hinge":
            cyl(steel, 0, 0, 9, 19, 17)
            b(steel, 36, 0, 21, 84, 19, 14)
            b(steel, 71, 0, 12, 29, 51, 8)
            for y in (-18, 18):
                cyl("iron", 72, y, 17, 4, 5)
            cyl("iron", 14, 0, 22, 5, 27, "y")
        elif k == "angle":
            m.plate(c, [(0, 0), (94, 0), (0, 94)], 2, 4)
            b(c, 47, 2, 24, 93, 4, 49)
            b(c, 2, 47, 24, 4, 93, 49)
            for a in (23, 69):
                cyl("iron", a, 0, 25, 6, 2, "y")
                cyl("iron", 0, a, 25, 6, 2, "x")
        else:
            b(c, 0, 0, 23, 164, 6, 46)
            for x in (-77, 77):
                b(c, x, -16, 22, 9, 35 if k != "fold_hook" else 86, 42)
            for i in range(7):
                cyl("iron", i * 18 - 54, -3, 24, 4, 2, "y")
    elif k in ("shoehorn", "jhook", "disc_hook", "hanger", "label", "suction"):
        if k == "hanger":
            m.tube(
                c,
                3,
                (-204, 0, 6),
                (-204, 0, 222),
                (0, 0, 291),
                (204, 0, 222),
                (204, 0, 6),
                closed=True,
            )
            for z in (84, 170):
                cyl(c, 0, 0, z, 3, 407, "x")
            rail(m, c, 3, (0, 0, 291), (0, 0, 356), (47, 0, 351), (47, 0, 307))
        elif k == "shoehorn":
            m.loop(c, 0, 0, 299, 41, 44, 6, "y")
            cyl(c, 0, 0, 186, 9, 208)
            m.oval(c, 0, 0, 61, 56, 14, 121)
        elif k == "label":
            b(c, 0, 0, 30, 58, 4, 60)
            b(c, 0, -6, 5, 58, 14, 10)
        else:
            if k != "jhook":
                cyl(c, 0, 0, 88, 42, 12, "y")
            rail(m, c, 8, (0, 0, 109), (0, 0, 13), (0, -50, 13), (0, -61, 41))
            if k == "suction":
                m.oval(c, 0, -19, 93, 64, 37, 64)
    else:
        from . import accessories

        accessories.build(m, k, c)
