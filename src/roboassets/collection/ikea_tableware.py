"""Spun, pressed and blown profiles for the IKEA assortment."""

from .housewares import rail, rim, shell, slab, vessel
from .parts import orbit

# Radius samples from the foot to the rim. Product-specific fluting and twist.
GLASSES = {
    "straight": (32, 33, 33, 33, 0, 0),
    "pressed": (25, 31, 36, 39, 18, 0),
    "round_bowl": (23, 41, 41, 33, 0, 0),
    "godis": (25, 28, 33, 37, 0, 0),
    "hammered": (27, 32, 33, 33, 18, 0.008),
    "double_wall": (24, 35, 38, 39, 0, 0),
    "stackable": (25, 28, 31, 37, 0, 0),
    "dygrip": (24, 39, 41, 34, 0, 0),
    "spiral": (29, 31, 34, 38, 36, 0.009),
    "conical": (26, 28, 32, 37, 0, 0),
    "porcelain": (22, 27, 32, 34, 0, 0),
    "ribbed_mug": (28, 34, 39, 42, 28, 0),
    "spot_mug": (32, 41, 41, 41, 0, 0),
    "wide_mug": (35, 45, 46, 46, 0, 0),
    "twin_handle": (29, 38, 39, 39, 0, 0),
    "kalas": (22, 25, 30, 34, 42, 0),
}
STEMS = {
    "burgundy": (43, 57, 43, 104),
    "svalka": (32, 44, 35, 99),
    "flute": (17, 28, 23, 116),
    "goblet": (30, 39, 39, 74),
    "cut_wine": (28, 43, 42, 101),
    "bordeaux": (35, 49, 39, 126),
}
STEEL = "steel"


def build(m, k, c):
    cyl = m.cylinder
    box = m.box
    if k in GLASSES:
        a, b, d, r, flutes, twist = GLASSES[k]
        profile = [(a - 2, 0), (a, 2), (a + 1, 8), (b, 28), (d, 60), (r, 98)]
        if k == "stackable":
            profile[3:4] = [(27, 31), (32, 33)]
        vessel(
            m,
            c,
            profile,
            flutes=flutes,
            twist=twist,
            relief=0.026,
            gauge=2 if k != "double_wall" else 6,
            base=7,
        )
        if k in ("spot_mug", "wide_mug", "ribbed_mug", "twin_handle"):
            for sign in (-1, 1) if k == "twin_handle" else (1,):
                rail(
                    m,
                    c,
                    9 if k == "twin_handle" else 5,
                    (sign * (r - 3), 0, 79),
                    (sign * (r + 31), 0, 86),
                    (sign * (r + 37), 0, 36),
                    (sign * (r - 3), 0, 28),
                )
            if k in ("spot_mug", "wide_mug"):
                for j in range(5):
                    for x, y in orbit(12, r - 0.6, j * 0.2):
                        m.oval("umber", x, y, 28 + 15 * j, 3.6, 3.6, 3.6)
        if k == "porcelain":
            for z in (11, 28, 49, 69, 92):
                rim(m, "navy", z, 22 + z * 0.125, 1.7)
    elif k in STEMS:
        a, b, d, h = STEMS[k]
        slab(m, c, 3, 36, 6, 2)
        cyl(c, 0, 0, 53, 3, 102)
        vessel(
            m,
            c,
            [(5, 99), (a, 112), (b, 99 + h * 0.4), (b - 1, 99 + h * 0.71), (d, 99 + h)],
            base=104,
            gauge=1.5,
            flutes=14 if k == "cut_wine" else 0,
            relief=0.019,
        )
    elif k in ("funnel", "filter", "piping"):
        shell(m, c, [(9, 0), (10, 35), (61, 105), (58, 105), (7, 36), (6, 0)], closed=True)
        rim(m, c, 105, 60, 2)
        if k != "piping":
            if k == "filter":
                slab(m, c, 31, 68, 4)
            rail(m, c, 3, (56, 0, 104), (91, 0, 99), (83, 0, 60))
        else:
            cyl(STEEL, 0, 0, 12, 9, 22)
    elif k in ("stockpot", "sandpot", "pan", "steel_pan", "nonstick", "helper"):
        tall = k in ("stockpot", "sandpot")
        h = 146 if tall else 51
        vessel(m, c, [(99, 0), (105, 4), (110, h * 0.46), (117, h)], gauge=3)
        if k in ("nonstick", "helper", "stockpot"):
            vessel(m, "iron", [(97, 6), (102, 9), (108, h * 0.5), (115, h - 1)], base=11, gauge=2)
        rim(m, STEEL, h, 116, 2)
        if tall:
            trim = "maple" if k == "sandpot" else STEEL
            for s in (-1, 1):
                rail(
                    m,
                    trim,
                    7,
                    (s * 110, -35, 117),
                    (s * 161, -39, 138),
                    (s * 161, 39, 138),
                    (s * 110, 35, 117),
                )
            slab(m, "glass", h + 3, 115, 6)
            rail(m, trim, 7, (-32, 0, h + 4), (-33, 0, h + 34), (33, 0, h + 34), (32, 0, h + 4))
        else:
            rail(m, STEEL, 10, (107, 0, 31), (143, 0, 53), (280, 0, 72))
            box("rubber" if k in ("nonstick", "helper") else STEEL, 215, 0, 65, 145, 33, 16, 7)
            for y in (-9, 9):
                cyl(STEEL, 107, y, 32, 5, 24, "x")
            if k == "helper":
                rail(m, STEEL, 7, (-109, -27, 29), (-151, -26, 45), (-151, 26, 45), (-109, 27, 29))
    elif k in (
        "dish",
        "roaster",
        "platter",
        "tray",
        "scallop",
        "plate",
        "basket",
        "bake_cup",
        "bowl",
        "mix",
        "pourbowl",
        "bamboo",
        "salad",
        "shallow",
        "mould",
        "coaster",
    ):
        square = k in ("dish", "roaster", "platter", "tray", "basket")
        low = k in ("platter", "plate", "tray", "shallow", "coaster")
        h = 18 if low else 49 if square or k == "scallop" else 109
        a = 111 if low else 89 if square else 54
        vessel(
            m,
            c,
            [(a, 0), (a + 7, 4), (112, h * 0.56), (119, h)],
            power=0.28 if square else 1,
            aspect=0.66 if square else 1,
            flutes=48 if k in ("bake_cup", "scallop") else 0,
            relief=0.025,
        )
        if k in ("mix", "pourbowl", "bowl"):
            rim(m, c, h, 120, 5)
        if k == "pourbowl":
            box(c, 123, 0, h, 36, 63, 9, 4)
            box(c, -123, 0, h, 36, 52, 9, 4)
        if k == "mix":
            slab(m, "cork", 3, 59, 6)
        if k == "basket":
            for s in (-1, 1):
                rail(
                    m,
                    c,
                    3,
                    (s * 112, -25, h - 4),
                    (s * 152, -31, h + 4),
                    (s * 152, 31, h + 4),
                    (s * 112, 25, h - 4),
                )
    elif k in ("vase", "planter", "tealight", "glass_tube", "bulb_vase", "reed_pot", "sugar"):
        if k == "bulb_vase":
            vessel(
                m,
                c,
                [
                    (36, 0),
                    (42, 6),
                    (41, 61),
                    (32, 73),
                    (17, 81),
                    (18, 88),
                    (36, 94),
                    (41, 108),
                    (41, 138),
                ],
            )
        else:
            h = 203 if k == "glass_tube" else 64 if k == "tealight" else 108
            vessel(m, c, [(45, 0), (52, 4), (53, 12), (53, h)], gauge=5 if k == "planter" else 2)
            if k == "sugar":
                slab(m, "maple", h, 55, 10)
                cyl("white", 0, 0, 57, 6, 103)
                rail(m, c, 6, (49, 0, 84), (94, 0, 84), (94, 0, 16), (49, 0, 16))
    elif k in ("holder", "brown_stem", "led", "lights"):
        if k in ("led", "lights"):
            if k == "lights":
                box("white", 0, 0, 4, 319, 121, 8, 4)
            for i in range(10 if k == "lights" else 1):
                h = 34 if k == "lights" else 90
                x = (i % 5 - 2) * 61 if k == "lights" else 0
                y = (i // 5 - 0.5) * 56 if k == "lights" else 0
                cyl(c, x, y, h / 2 + 6, 24, h)
                m.oval("opal", x, y, h + 11, 11, 11, 21)
        else:
            slab(m, c, 5, 56, 10, 4)
            cyl(c, 0, 0, 89, 6, 170)
            vessel(m, c, [(7, 163), (16, 174), (17, 202)], base=171)
    elif k in ("trap", "trap_pair", "recessed", "sink", "round_sink"):
        two = k == "trap_pair"
        for x in [-258, 258] if two else [0]:
            if k not in ("trap", "trap_pair"):
                vessel(
                    m,
                    c,
                    [(161, 212), (203, 235), (248, 318)],
                    aspect=0.81,
                    power=0.31 if k != "round_sink" else 0.54,
                    gauge=12,
                    base=228,
                )
                box(c, 0, 194, 293, 497, 87, 52, 10)
                if k == "recessed":
                    box(c, 0, 0, 284, 493, 394, 26, 11)
                if k == "round_sink":
                    cyl(STEEL, 0, 181, 365, 23, 113)
                    box(STEEL, 0, 130, 411, 36, 128, 20, 7)
            cyl(STEEL, x, 0, 224, 36, 17)
            cyl("white", x, 0, 188, 21, 71)
            rail(m, "white", 19, (x, 0, 165), (x, 168, 165), (0, 168, 165)) if two else rail(
                m, "white", 19, (x, 0, 165), (x, 168, 165)
            )
        rail(m, "white", 20, (0, 163, 165), (0, 164, 18), (0, 67, 18), (0, 67, 74))
        cyl("white", 0, 66, 75, 26, 18)
    else:
        from . import ikea_shelving

        ikea_shelving.build(m, k, c)
