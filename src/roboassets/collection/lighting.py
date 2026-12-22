"""Free-standing and task lights in fixed poses, with shades and fittings."""

from math import cos, pi, sin

from .housewares import board, rail, rim, shell, slab, spokes
from .parts import orbit


def build(m, key):
    metal, gold, opal, dark, white = "chrome", "brass", "opal", "powder", "white"

    def base(mat, r, h):
        slab(m, "rubber", 1, r * 0.89, 2)
        slab(m, mat, h / 2 + 2, r, h, min(h * 0.38, 5))

    def shade(mat, a, b, z, h, folds=0, aspect=1):
        shell(
            m,
            mat,
            [(a, z), (a, z + 3), (b, z + h - 2), (b, z + h), (b - 2, z + h), (a - 2, z)],
            flutes=folds,
            relief=0.019 if folds else 0,
            closed=True,
            aspect=aspect,
        )
        if aspect == 1:
            rim(m, mat, z, a, 1.6)
            rim(m, mat, z + h, b, 1.5)
            spokes(m, metal, 3, a, z + 17, z, 0.02)
        m.oval(opal, 0, 0, z + 0.43 * h, min(89, a), min(89, a), 0.71 * h)
        m.cylinder(dark, 0, 0, z + 17, 16, 47)

    if key in ("fado_globe", "dejsa_opal_lamp", "tokabo_mushroom", "ps_portable_lamp"):
        mat, r, h, w, cap = {
            "fado_globe": (white, 69, 14, 127, 229),
            "dejsa_opal_lamp": ("ebd9ce", 61, 153, 116, 279),
            "tokabo_mushroom": ("ceramic", 38, 49, 63, 152),
            "ps_portable_lamp": ("128462", 44, 112, 60, 222),
        }[key]
        base("4b94ab" if key == "ps_portable_lamp" else mat, r + 2, 9)
        if h > 14:
            slab(m, mat, h / 2 + 4, r, h, 7)
        if key == "dejsa_opal_lamp":
            shell(
                m,
                opal,
                [
                    (65, 139),
                    (87, 143),
                    (103, 154),
                    (112, 171),
                    (116, 192),
                    (114, 220),
                    (106, 244),
                    (95, 260),
                    (76, 272),
                    (56, 277),
                    (35, 279),
                    (35, 274),
                    (53, 269),
                    (27, 265),
                ],
            )
        elif key == "tokabo_mushroom":
            shell(
                m,
                opal,
                [
                    (38, 43),
                    (53, 49),
                    (60, 57),
                    (63, 73),
                    (62, 98),
                    (56, 118),
                    (44, 134),
                    (27, 146),
                    (8, 152),
                ],
            )
        else:
            m.oval(
                "blush" if key == "ps_portable_lamp" else opal,
                0,
                0,
                (h + cap) / 2,
                2 * w,
                2 * w,
                cap - h,
            )
            m.cylinder(white, 0, 0, h + 1, r * 0.66, 10)
    elif key in (
        "arstid_pleated_lamp",
        "storsegel_tripod_lamp",
        "halgatt_ceramic_lamp",
        "spetsboj_tube_lamp",
        "stockholm_textile_lamp",
        "tvarfot_bedside_lamp",
        "lauters_floor_lamp",
    ):
        if key == "arstid_pleated_lamp":
            base(gold, 76, 11)
            shell(
                m,
                gold,
                [(73, 11), (70, 20), (52, 30), (35, 36), (17, 53), (12, 77), (8, 85), (7, 422)],
            )
            shade("cotton", 114, 66, 335, 224, 48)
            rail(m, gold, 1.1, (-21, -6, 380), (-21, -6, 237))
            m.oval(gold, -21, -6, 233, 8, 8, 16)
        elif key in ("storsegel_tripod_lamp", "lauters_floor_lamp"):
            tall = key == "lauters_floor_lamp"
            h, r, z = (1499, 300, 1170) if tall else (305, 89, 171)
            for x, y in orbit(3, r * 0.95, pi / 2):
                m.tube("ash", [16, 13], (x, y, 0), (x * 0.24, y * 0.24, z + 35), sides=12)
                if tall:
                    rail(m, metal, 4, (x * 0.48, y * 0.48, 800), (0, 0, 817))
            m.cylinder("ash", 0, 0, z + 10, r * 0.39, 21)
            shade("flax" if tall else "cotton", r, r * 0.97, z, h - z)
        else:
            coat, r, z, a, h, cloth = {
                "halgatt_ceramic_lamp": ("espresso", 68, 250, 160, 232, "flax"),
                "spetsboj_tube_lamp": ("dd562b", 38, 77, 63, 152, "dd562b"),
                "stockholm_textile_lamp": ("c48820", 115, 158, 165, 198, "d5a02c"),
                "tvarfot_bedside_lamp": (dark, 38, 103, 78, 126, "cotton"),
            }[key]
            if key == "tvarfot_bedside_lamp":
                m.oval(dark, 0, 0, 54, 135, 135, 105)
            else:
                slab(m, coat, z / 2, r, z, 5)
            m.cylinder(coat, 0, 0, z, 24, 44)
            m.cylinder(
                gold if key == "halgatt_ceramic_lamp" else coat,
                0,
                -67 if key == "tvarfot_bedside_lamp" else -r,
                51,
                9,
                9,
                "y",
            )
            shade(cloth, a, a, z, h)
    elif key == "akterspring_fluted_lamp":
        base("gold", 79, 16)
        m.cylinder(gold, 0, 0, 151, 8, 276)
        shell(
            m,
            opal,
            [
                (149, 269),
                (150, 294),
                (146, 324),
                (137, 350),
                (120, 367),
                (90, 377),
                (36, 381),
                (25, 379),
                (32, 367),
                (92, 364),
                (127, 341),
                (141, 302),
                (142, 269),
            ],
            flutes=16,
            relief=0.018,
            aspect=0.68,
            closed=True,
        )
        spokes(m, gold, 2, 146, 283, 273)
        m.oval(opal, 0, 0, 303, 100, 100, 98)
    elif key in ("hogvind_glass_lamp", "evedal_marble_lamp"):
        large = key == "evedal_marble_lamp"
        if large:
            base("stone", 139, 20)
            m.cylinder("ash", 0, 0, 201, 17, 362)
            m.cylinder(gold, 0, 0, 53, 24, 67)
        else:
            slab(m, "steel", 43, 55, 86, 3)
        z, r, h = (286, 163, 222) if large else (78, 113, 176)
        shell(
            m,
            "smoke",
            [
                (r * f, z + u * h)
                for f, u in [
                    (0.61, 0),
                    (0.85, 0.08),
                    (0.97, 0.25),
                    (1, 0.52),
                    (0.96, 0.73),
                    (0.87, 0.92),
                    (0.68, 0.98),
                    (0.46, 1),
                    (0.45, 0.96),
                    (0.81, 0.89),
                    (0.92, 0.72),
                    (0.95, 0.45),
                    (0.89, 0.21),
                    (0.58, 0.03),
                ]
            ],
            closed=True,
        )
        slab(m, metal, z + 3, r * 0.65, 10, 2)
        slab(m, opal, z + h * 0.46, r * 0.61, h * 0.88, 32)
        rim(m, metal, z + h, r * 0.46, 3)
    elif key == "grono_box_lamp":
        base(white, 41, 9)
        shell(m, opal, [(50, 8), (51, 14), (51, 229), (47, 229), (47, 16)], power=0.14)
    elif key == "simrishamn_globe_tree":
        base(metal, 152, 24)
        for i, (x, y) in enumerate(orbit(3, 118)):
            z = 1493 - 187 * i
            rail(m, metal, 8, (0, 0, 21), (0, 0, 204), (x, y, 241), (x, y, z - 52))
            m.cylinder(metal, x, y, z - 77, 21, 33)
            m.oval(opal, x, y, z, 164, 164, 164)
    elif key == "varptross_bamboo_lamp":
        base("ash", 101, 21)
        shade("flax", 92, 92, 22, 1146)
        m.cylinder(metal, 0, 0, 91, 12, 110)
        for x, y in orbit(32, 99):
            rail(m, "ash", 3, (x, y, 19), (x, y, 1168))
        for z in (30, 384, 771, 1160):
            rim(m, "ash", z, 99, 5)
    else:
        task(m, key)


def task(m, key):
    k, s, w = "powder", "chrome", "white"

    def head(mat, point, axis, r, h):
        direction = [a / sum(b * b for b in axis) ** 0.5 for a in axis]
        shell(
            m,
            mat,
            [
                (r * 0.31, 0),
                (r * 0.43, 6),
                (r * 0.46, h * 0.29),
                (r * 0.7, h * 0.44),
                (r, h - 4),
                (r, h),
                (r - 3, h),
                (r - 4, h - 5),
                (0.62 * r, h * 0.45),
                (0.35 * r, h * 0.34),
            ],
            pos=point,
            axis=axis,
        )
        rail(
            m,
            "chrome",
            r * 0.18,
            point,
            tuple(x + u * h * 0.52 for x, u in zip(point, direction, strict=True)),
        )
        m.oval("opal", *(x + u * h * 0.7 for x, u in zip(point, direction, strict=True)), r, r, r)

    if key == "tertial_spring_lamp":
        board(m, k, 0, 0, 33, 53, 48, 66, 6)
        m.cylinder(s, 0, 0, -22, 6, 51)
        board(m, k, 0, 0, -45, 72, 12, 13)
        for y in (-11, 11):
            for dx in (-16, 16):
                rail(m, k, 5, (dx, y, 56), (202 + dx, y, 421))
                rail(m, k, 5, (202 + dx, y, 421), (-136 + dx, y, 595))
        for x, z in [(0, 57), (202, 421), (-136, 595)]:
            m.cylinder(k, x, 0, z, 22, 36, "y")
            m.cylinder(s, x, 0, z, 7, 43, "y")
        for side in (-1, 1):
            m.tube(
                s,
                1.6,
                *[
                    (
                        13 + t * 77 + 6 * cos(t * 36 * pi),
                        side * 20 + 6 * sin(t * 36 * pi),
                        56 + 140 * t,
                    )
                    for t in [i / 220 for i in range(221)]
                ],
                sides=6,
            )
        head(k, (-136, 0, 595), (-0.35, 0, -1), 89, 163)
        return
    if key == "lanespelare_ring_light":
        slab(m, k, 9, 101, 18)
        m.cylinder(k, 0, 0, 237, 7, 460)
        m.loop(k, 0, 0, 578, 230, 230, 19, "y", n=80)
        m.loop("opal", 0, -11, 578, 230, 230, 14, "y", n=80)
        rail(m, k, 6, (0, -58, 12), (0, -58, 235), (0, -103, 286))
        board(m, k, 0, -108, 292, 103, 19, 51)
        return
    if key == "brunbage_organizer_lamp":
        c = "608d90"
        shell(m, c, [(62, 0), (61, 93), (56, 93), (56, 6)], power=0.36)
        rail(m, c, 6, (53, 0, 4), (53, 0, 299), (6, 0, 299), (-139, 0, 299))
        slab(m, c, 298, 62, 14, 4, -140)
        slab(m, "opal", 291, 53, 4, 1, -140)
        return
    mat, r, h = {
        "rodflik_arch_lamp": ("8ba39c", 76, 432),
        "navlinge_flex_lamp": (k, 63, 508),
        "nymane_charging_lamp": (w, 101, 660),
        "svallet_work_lamp": (k, 76, 356),
        "ranarp_reading_lamp": (k, 139, 1524),
    }[key]
    slab(m, mat, 10, r, 20, 6)
    if key == "nymane_charging_lamp":
        rail(m, w, 9, (41, 0, 17), (41, 0, 530))
        rail(m, w, 9, (41, 0, 530), (-289, 0, 595))
        m.cylinder(s, 41, 0, 530, 21, 29, "y")
        rim(m, "bcbdbc", 21, 46, 1, -18)
        rail(m, w, 45, (-283, 0, 558), (-296, 0, 632))
    elif key == "svallet_work_lamp":
        m.plate(
            k,
            [(-45, 9), (72, 9), (60, 258), (37, 275), (11, 254), (32, 88), (8, 39)],
            0,
            48,
            edge=8,
            side=True,
        )
        shell(m, w, [(47, 0), (51, 119), (48, 119), (44, 4)], pos=(57, 0, 315), axis=(-0.6, 0, -1))
    elif key == "ranarp_reading_lamp":
        rail(m, k, 9, (0, 0, 10), (0, 0, 1442))
        rail(m, k, 8, (186, 0, 1307), (-373, 0, 1500))
        for x, z in [(0, 1371), (-365, 1497)]:
            m.cylinder("brass", x, 0, z, 22, 31, "y")
        head(k, (-373, 0, 1500), (-0.52, 0, -1), 108, 154)
    else:
        rail(m, mat, 7, (38, 0, 11), (38, 0, h - 94), (18, 0, h), (-63, 0, h), (-122, 0, h - 53))
        if key == "rodflik_arch_lamp":
            head(mat, (-122, 0, h - 53), (-0.54, 0, -1), 76, 120)
        else:
            rail(m, k, 24, (-122, 0, h - 53), (-182, 0, h - 132))
            rail(m, "opal", 21, (-181, 0, h - 131), (-184, 0, h - 135))
