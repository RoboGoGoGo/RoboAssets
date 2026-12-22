"""Household brushes, dispensers, pails and waste bins."""

from .housewares import board, rail, rim, shell, slab, tub, vessel
from .parts import orbit

K, W, S, WOOD = "black", "white", "steel", "maple"


def bristles(m, c, r, z, length):
    for i in range(3):
        for x, y in orbit(7 * (i + 1), r * (i + 1) / 3, 0.2 * i):
            rail(m, c, r * 0.168, (x, y, z), (1.26 * x, 1.26 * y, z + length))


def build(m, key):
    if key == "lillnaggen_squeegee":
        board(m, W, 0, 0, 15, 254, 15, 25, 4)
        board(m, "rubber", 0, 0, 2, 254, 4, 12)
        board(m, "enamel", 0, -7, 12, 254, 2, 3)
        rail(m, W, 12, (0, 0, 22), (0, 0, 189))
        slab(m, W, 190, 15, 14, 5)
    elif key == "vindsikt_broom":
        c = "44514c"
        tub(m, c, 0, 0, 0, 257, 237, 24, 4)
        board(m, WOOD, 0, 28, 108, 212, 62, 48, 9)
        for x in range(-94, 101, 11):
            board(m, "mesh", x, 28, 48, 12, 55, 79, 5)
        for y, z in [(28, 125), (103, 17)]:
            m.cylinder(WOOD, 0, y, z + 488, 12, 992)
        board(m, WOOD, 0, 65, 901, 37, 117, 25, 6)
    elif key in ("svampig_sponge", "fruktplockare_lint_brush"):
        if key == "svampig_sponge":
            board(m, "mint", 0, 0, 9, 111, 70, 18, 8)
            board(m, "fabric", 0, 0, 18, 109, 69, 5)
        else:
            slab(m, K, 16, 60, 31, 4, aspect=0.47, power=0.45)
            slab(m, "fabric", 33, 58, 9, 4, aspect=0.46, power=0.45)
    elif key == "bastis_lint_roller":
        m.cylinder("flax", -53, 0, 0, 24, 104, "x")
        for x in range(-100, 0, 11):
            m.ring("e6c33e", x, 0, 0, 24.4, 5, 23, "x")
        m.cylinder(K, 8, 0, 0, 12, 24, "x")
        rail(m, K, 12, (18, 0, 0), (110, 0, 0))
        m.ring(K, 114, 0, 0, 12, 16, 6, "y")
    elif key in ("pepprig_bucket", "pepprig_pail", "torkis_laundry_tub"):
        c, r, a, h, p = {
            "pepprig_bucket": ("9fba8b", 187, 0.65, 180, 0.29),
            "pepprig_pail": ("abc1c9", 145, 1, 252, 1),
            "torkis_laundry_tub": ("406749", 294, 0.64, 239, 0.63),
        }[key]
        spec = {"aspect": a, "power": p}
        vessel(m, c, [(r * 0.77, 0), (r * 0.82, 6), (r * 0.98, h - 18), (r, h)], gauge=6, **spec)
        if key == "torkis_laundry_tub":
            for s in [-1, 1]:
                rail(
                    m,
                    c,
                    12,
                    (s * 274, -79, 224),
                    (s * 301, -53, 278),
                    (s * 301, 53, 278),
                    (s * 274, 79, 224),
                )
        elif key == "pepprig_pail":
            slab(m, "d4dce0", 255, 148, 18, 6)
            rim(m, W, 235, 144, 5)
            rail(
                m,
                "fabric",
                7,
                (-142, 0, 211),
                (-157, -146, 100),
                (0, -181, 81),
                (157, -146, 100),
                (142, 0, 211),
            )
        else:
            slab(m, "b5c8a4", h, r, 19, **spec)
            rail(m, c, 9, (-64, 0, h), (-64, 0, 223), (64, 0, 223), (64, 0, h))
    elif key in ("pepprig_spray_bottle", "tomat_sprayer"):
        c, r, h, g = (
            (W, 39, 174, "244653")
            if key == "pepprig_spray_bottle"
            else ("79c88a", 37, 201, "53b66d")
        )
        shell(
            m,
            c,
            [(r - 4, 0), (r, 5), (r - 1, 37), (r if c == W else 19, h - 41), (17, h - 9), (16, h)],
        )
        slab(m, g, h, 19, 23, 3)
        board(m, g, 4, 0, h + 27, 89, 32, 34, 9)
        m.cylinder(g, -43, 0, h + 30, 12, 19, "x")
        rail(m, g, 5, (-15, 0, h + 22), (-28, 0, h - 9), (-42, 0, h - 23))
    elif key in ("sesamfron_mister", "tackan_dispenser"):
        mist = key == "sesamfron_mister"
        r = 41 if mist else 36
        h = 85 if mist else 119
        vessel(
            m,
            "glass",
            [(r - 6, 0), (r, 5), (r, h - 38), (r - 4 if mist else r, h - 20), (15, h - 4), (15, h)],
            flutes=20 if mist else 0,
            relief=0.014 if mist else 0,
        )
        c = "chrome" if mist else W
        m.cylinder(c, 0, 0, 68, 3, 126)
        slab(m, c, h, 17, 17)
        slab(m, c, h + 21, 10, 34)
        if mist:
            rail(m, c, 5, (-5, 0, 116), (-52, 0, 143))
            m.loop("brass", 22, 0, 113, 36, 33, 3, "y")
            slab(m, c, 138, 4, 37)
            slab(m, c, 156, 14, 5)
        else:
            board(m, W, -19, 0, 160, 68, 21, 18, 5)
    elif key in ("lillhavet_dish_drain", "stamling_dish_rack"):
        c, w, d = ("powder", 476, 171) if key == "lillhavet_dish_drain" else (W, 483, 152)
        tub(m, c, 0, 0, 0, w, d, 24, 5)
        vessel(m, c, [(46, 0), (47, 9), (49, 113)], pos=(-178, 0, 4), power=0.39)
        for x in range(-104, 222, 33):
            if key == "lillhavet_dish_drain":
                rail(m, c, 3, (x, -72, 5), (x, -68, 84), (x, 68, 84), (x, 72, 5))
            else:
                for y in [-37, 37]:
                    slab(m, c, 41, 8, 78, 3, x=x, y=y)
    elif key == "rinnig_dish_brush":
        slab(m, K, 41, 25, 15, 6)
        bristles(m, "mesh", 20, 36, -34)
        rail(m, K, 9, (0, 0, 44), (88, 0, 114), (225, 0, 176))
        m.oval(K, 222, 0, 176, 28, 32, 29)
    elif key == "rinnig_cutlery_holder":
        vessel(m, K, [(89, 0), (93, 20), (107, 106)], aspect=0.37, power=0.24)
        for x in [-34, 34]:
            board(m, K, x, 0, 47, 4, 67, 92)
    elif key == "rinnig_drying_mat":
        board(m, "flax", 0, 0, 3, 508, 419, 6)
        for y in range(-194, 201, 16):
            for x in [-124, 124]:
                board(m, "canvas", x, y, 6, 239, 9, 5)
    elif key == "medelvag_bottle_brush":
        slab(m, W, 69, 9, 138, 4)
        m.cylinder(S, 0, 0, 279, 2, 297)
        for z in range(342, 427, 7):
            for x, y in orbit(7, 20, z):
                rail(m, W, 2, (0, 0, z), (x, y, z + 7))
    elif key == "valvardad_palm_brush":
        shell(m, WOOD, [(22, 29), (25, 32), (25, 39), (21, 41), (25, 45), (24, 50), (21, 51)])
        bristles(m, "reed", 20, 31, -31)
    elif key in ("enudden_brush_holder", "ekoln_steel_brush"):
        r, h, c, g, length = (
            (47, 205, W, W, 483) if key == "enudden_brush_holder" else (44, 141, "b6a293", S, 381)
        )
        vessel(m, c, [(r - 7, 0), (r, 6), (r, h)])
        slab(m, "mesh", h * 0.399, r * 0.67, h * 0.75, 17)
        slab(m, g, length * 0.56, 8, length * 0.88, 4)
        rim(m, c, h - 4, r - 1, 2)
    elif key == "sortera_sorting_bin":
        c = "d6d1bc"
        vessel(m, c, [(170, 0), (175, 14), (205, 417)], aspect=1.33, power=0.14, gauge=7)
        for y, d in [(-161, 226), (114, 324)]:
            board(m, c, 0, y, 425, 413, d, 32, 6)
        board(m, c, 0, -263, 441, 169, 31, 17)
    else:
        c, r, h = {
            "ekoln_pedal_bin": ("beafa5", 85, 239),
            "fniss_waste_bin": (W, 139, 279),
            "knodd_lidded_bin": ("585454", 206, 474),
        }[key]
        vessel(
            m,
            c,
            [(r * 0.78, 0), (r * 0.83, 13), (r * 0.99, h - 19), (r, h)],
            flutes=36 if key == "knodd_lidded_bin" else 0,
            relief=0.014 if key == "knodd_lidded_bin" else 0,
        )
        rim(m, c, h - 3, r, 4)
        if key == "knodd_lidded_bin":
            shell(m, c, [(208, h - 4), (209, h + 3), (191, h + 12), (71, h + 30)])
            rail(m, S, 5, (-31, 0, 499), (-31, 0, 533), (31, 0, 533), (31, 0, 499))
            for s in (-1, 1):
                rail(m, S, 5, (s * 193, -60, 429), (s * 227, 0, 408), (s * 193, 60, 429))
        elif key == "ekoln_pedal_bin":
            slab(m, S, 249, 86, 21, 5)
            board(m, K, 0, -86, 14, 61, 62, 23, 4)
        else:
            for z in (58, 133, 208):
                rim(m, W, z, r * (0.83 + 0.16 * (z - 13) / 247), 1)
