"""Storage, bed frames and work stations."""

from .housewares import rail, tub
from .parts import orbit


def build(m, k, c):
    b = m.box
    cyl = m.cylinder
    steel = "steel"
    if k in ("mesh", "wall_wire", "wall_pair", "wire_run"):
        bins = 5 if k == "wire_run" else 1
        for level in range(bins):
            h = level * 215
            for i in range(22):
                x = i * 27 - 283.5
                if k == "mesh":
                    rail(m, c, 2, (x, -134, 165), (x, 134, 165))
                else:
                    rail(
                        m,
                        c,
                        3,
                        (x, -96, h + 163),
                        (x, -65, h + 6),
                        (x, 69, h + 6),
                        (x, 69, h + 275),
                    )
            if k == "mesh":
                for x in (-257, 257):
                    for y in (-110, 110):
                        rail(m, c, 4, (x, y, 164), (x * 1.1, y, 4))
                    cyl(c, x * 1.1, 0, 4, 4, 225, "y")
                for i in range(9):
                    cyl(c, 0, -132 + i * 33, 162, 3, 571, "x")
            else:
                for i in range(10):
                    cyl(c, 0, 68, h + 69 + i * 21, 3, 570, "x")
                for i in range(5):
                    cyl(c, 0, -79 - i * 4, h + 61 + i * 25, 3, 570, "x")
        if k == "wire_run":
            for x in (-281, 281):
                cyl(c, x, 68, 567, 4, 1027)
        if k == "wall_pair":
            for i in range(10):
                cyl(c, 0, 72, 271 + i * 30, 3, 570, "x")
            for i in range(22):
                cyl(c, i * 27 - 283.5, 71, 407, 3, 304)
    elif k in (
        "mobile_shelf",
        "slatted",
        "split_rack",
        "shoe",
        "clothes",
        "hall",
        "ivar",
        "wall_loop",
        "upright",
        "wardrobe",
        "open_wall",
        "oak_shelf",
        "paired",
        "rails",
        "media",
        "four",
        "eight",
        "lab",
        "wire_tower",
    ):
        w = 624
        d = 345
        h = {
            "mobile_shelf": 1940,
            "shoe": 508,
            "slatted": 1100,
            "split_rack": 1100,
            "ivar": 1210,
            "wall_loop": 740,
            "media": 342,
            "four": 650,
            "eight": 650,
            "lab": 1470,
        }.get(k, 1910)
        count = 2 if k in ("hall", "split_rack", "paired", "eight", "rails") else 1
        for i in range(count):
            x = w * i
            z = h // 2 if i and k in ("hall", "split_rack") else h
            n = {
                "mobile_shelf": 5,
                "slatted": 5,
                "split_rack": 5 if not i else 3,
                "ivar": 4,
                "hall": 3,
                "clothes": 3,
                "shoe": 3,
                "wall_loop": 3,
                "open_wall": 3,
                "media": 2,
                "four": 3,
                "eight": 3,
                "wire_tower": 3,
            }.get(k, 6)
            for side in (-1, 1):
                a = x + side * (w / 2 - 9)
                if k == "wall_loop":
                    m.loop(c, a, 0, z / 2, 154, z - 18, 7, "x")
                elif k in (
                    "media",
                    "four",
                    "eight",
                    "wardrobe",
                    "paired",
                    "rails",
                    "upright",
                    "oak_shelf",
                ):
                    b(c, a, 0, z / 2, 19, d, z, 2)
                else:
                    for y in [-154, 154] if k != "mobile_shelf" else [130]:
                        b(c, a, y, z / 2, 25, 23, z, 5)
                if k == "mobile_shelf":
                    b(c, a, 0, 46, 27, 455, 28)
                    for y in (-206, 206):
                        cyl("rubber", a, y, 19, 31, 19, "x")
            for j in range(n):
                pos = 10 + (z - 20) * j / (n - 1)
                if k in ("hall", "clothes") and not i and j == 1:
                    pos = 341
                if k == "wall_loop":
                    pos = 125 + j * 245
                if k in ("slatted", "split_rack"):
                    for bar in range(8):
                        b(c, x, bar * 44 - 154, pos, w, 34, 19)
                    for a in (-299, 299):
                        b(c, x + a, 0, pos, 23, 345, 22)
                else:
                    b(c, x, 0, pos, w, 176 if k == "wall_loop" else d, 20)
                if k == "mobile_shelf":
                    b(c, x, -158, pos + 46, w, 14, 78)
            if k in ("four", "eight"):
                b(c, x, 0, z / 2, 16, d, z)
            if k == "ivar":
                tub(m, c, 0, 0, 18, 574, 291, 263, 13)
                for j in range(3):
                    b(c, 0, -149, 54 + j * 83, 565, 12, 71)
            if k in (
                "hall",
                "clothes",
                "paired",
                "rails",
                "wardrobe",
                "open_wall",
                "wire_tower",
                "upright",
                "oak_shelf",
            ):
                cyl(steel, x, 148, z - 116, 13, w, "x")
            if k == "media":
                b(steel, x, 170, z - 47, w, 18, 44)
            if k == "wall_loop":
                cyl(c, x, 0, z / 2, 9, w, "x")
        if k in ("upright", "paired", "rails", "oak_shelf", "wardrobe"):
            cyl(steel, -603, 0, h - 101, 15, 619, "x")
    elif k in ("shelf", "peg_shelf"):
        b(c, 0, 0, 169, 1190, 296, 25)
        for x in (-475, 475):
            b(c, x, 136, 85, 28, 23, 165)
            rail(m, c, 10, (x, 127, 22), (x, -118, 159))
        if k == "peg_shelf":
            cyl(steel, 0, 81, 55, 9, 984, "x")
            for x in (-475, 475):
                b(c, x, 105, 56, 21, 71, 23)
            for x in range(-378, 410, 126):
                cyl(steel, x, 81, 31, 4, 49)
    elif k in (
        "trundle",
        "day",
        "day_storage",
        "twin",
        "junior",
        "guard",
        "bed",
        "pull_bed",
        "low_bed",
    ):
        for x in (-956, 956):
            h = 735 if k not in ("pull_bed", "low_bed") else 310
            if x > 0 and k in ("guard", "bed", "junior"):
                h = 450
            b(c, x, 0, h / 2, 29, 985, h, 9)
        for y in (-451, 451):
            b(c, 0, y, 303, 1900, 41, 127)
        if k in ("day", "day_storage", "trundle", "twin"):
            b(c, 0, 471, 512, 1894, 31, 439)
        for i in range(22):
            b("maple", i * 86 - 903, 0, 331, 64, 896, 25)
        if k in ("day", "day_storage", "twin", "pull_bed"):
            m.add("fabric", (0, 0, 405), (1894, 900, 146), "cushion", 2, 0.4)
        if k in ("guard", "bed"):
            b(c, -397, -457, 496, 961, 27, 164)
            for x in (-780, -43):
                b(steel, x, -456, 408, 36, 42, 182)
        if k in ("trundle", "day_storage", "twin", "low_bed", "pull_bed"):
            n = 2 if k in ("day_storage", "low_bed", "pull_bed") else 1
            for i in range(n):
                x = 0 if n == 1 else -464 + i * 928
                b(c, x, -461, 137, 1852 / n - 5, 29, 229)
                b(c, x, -2, 83, 1852 / n - 9, 916, 32)
                if k in ("low_bed", "pull_bed"):
                    b("oak", x, -470, 178, 145, 23, 24)
    elif k in ("study_three", "study_four", "loft"):
        for x in (-936, 936):
            for y in (-465, 465):
                b(c, x, y, 881, 45, 44, 1760)
            for h in (1452, 1704):
                b(c, x, 0, h, 41, 966, 55)
        for y in (-465, 465):
            b(c, 0, y, 1610, 1907, 36, 316, 5)
        for i in range(20):
            b("maple", i * 95 - 903, 0, 1470, 62, 950, 23)
        for x in (611, 921):
            b(c, x, -491, 904, 32, 45, 1803)
        for h in range(173, 1710, 264):
            cyl(c, 767, -494, h, 17, 317, "x")
        b(c, -228, 161, 712, 1486, 646, 32)
        if k != "loft":
            for x in (-918, -399, 458):
                b(c, x, 114, 357, 29, 608, 708)
            num = 3 if k == "study_three" else 4
            for i in range(num):
                b(c, -659, -191, (i + 0.5) * 676 / num + 14, 496, 21, 676 / num - 6, 4)
            for x in (472, 924):
                b(c, x, 0, 705, 22, 939, 1408)
            for z in range(63, 1399, 320):
                b(c, 696, 0, z, 454, 920, 22)
    elif k in ("canopy", "parasol"):
        for sign in (-1, 1):
            for i in range(10):
                y = sign * i * 44
                b(c, 0, y, 264 - 10 * i, 1270 - i * 89, 54, 17, 5)
                b(c, sign * i * 55, 0, 264 - 10 * i, 64, 815 - i * 54, 17, 5)
        if k == "parasol":
            cyl("white", 0, 0, -231, 14, 988)
            for x, y in orbit(4, 107):
                b("powder", x, y, -709, 203, 203, 46, 21)
    elif k in ("outdoor", "outdoor_sink", "triple_sink", "gaming", "desk", "gaming_pair"):
        units = {"triple_sink": 3, "outdoor": 2}.get(k, 1)
        for i in range(units):
            x = i * 790
            for side in (-1, 1):
                for a in (-1, 1):
                    b(c, x + a * 371, side * 245, 420, 46, 44, 840)
                b(c, x + side * 371, 0, 143, 41, 537, 53)
            if k in ("desk", "gaming", "gaming_pair"):
                b("maple" if k == "desk" else c, 0, 0, 847, 825, 586, 38)
                if k != "desk":
                    b("enamel", 0, -290, 838, 819, 8, 11)
                    for x in (-371, 371):
                        rail(m, c, 10, (x, -245, 127), (x, 245, 813))
                if k == "gaming":
                    for x in (-570, -371, 371):
                        b(c, x, 251, 826, 18, 21, 1652)
                        if x != 371:
                            b(c, x, -245, 826, 18, 21, 1652)
                    for z in (128, 584, 984, 1544):
                        b(c, -472, 0, z, 213, 524, 21, 4)
                    for x in (-179, 179):
                        b("powder", x, 242, 1315, 376, 24, 623, 4)
                        for j in range(14):
                            b(c, x + j * 25 - 161, 228, 1315, 6, 9, 617)
            else:
                for j in range(9):
                    b(c, x, j * 62 - 248, 174, 791, 49, 23)
                b(c, x, 0, 842, 790, 569, 39)
                for a in (-371, 371):
                    b(c, x + a, 251, 1088, 42, 41, 603)
                for j in range(4):
                    b(c, x, 237, 952 + j * 125, 790, 31, 61)
                if i == 0 and k != "outdoor":
                    tub(m, steel, x, -7, 856, 459, 354, 36, 9)
                    rail(m, steel, 14, (x, 208, 843), (x, 204, 1104), (x, 29, 1104), (x, 29, 1027))
    elif k == "corner_unit":
        for side in (-1, 1):
            b(c, side * 773, 440, 1010, 24, 556, 2020)
            b(c, 491, side * 717, 1010, 587, 24, 2020)
        b(c, 0, 703, 1010, 1542, 18, 2019)
        b(c, 762, 0, 1010, 14, 1420, 2019)
        for z in (24, 498, 1110, 1690, 2001):
            b(c, -277, 428, z, 1022, 542, 24)
            b(c, 495, -4, z, 557, 1413, 24)
        for x in (-302, 407):
            for j in range(2):
                b(c, x, 165 if x < 0 else -706, 139 + 222 * j, 554, 68, 226)
    else:
        from . import smallwares

        smallwares.build(m, k, c)
