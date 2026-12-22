"""Hand utensils, hot drink service and lidded pans."""

from .housewares import board, rail, rim, shell, slab, vessel
from .parts import orbit

S, K, G, WOOD = "steel", "black", "glass", "walnut"


def build(m, key):
    spatulas = {
        "knorrhane_turner": ("e8d7c1", K, 330, 45),
        "koncis_steel_turner": ("powder", S, 279, 34),
        "huldhet_walnut_turner": (WOOD, WOOD, 330, 37),
        "finmat_spatula": (S, S, 330, 38),
    }
    if key in spatulas:
        c, g, length, r = spatulas[key]
        m.plate(
            c,
            [(-r, 0), (r, 0), (r - 1, 59), (11, 110), (-11, 110), (-r + 1, 59)],
            0,
            4,
            edge=1.7,
            side=True,
        )
        rail(
            m,
            g,
            6,
            (0, 0, 99),
            (0, 16 if key == "koncis_steel_turner" else 0, 164),
            (0, 0, length - 9),
        )
        if key == "knorrhane_turner":
            for x in (-8, 8):
                board(m, K, x, 0, 284, 5, 9, 86)
            board(m, K, 0, 0, 326, 20, 8, 8)
        elif key == "finmat_spatula":
            for x in range(-24, 25, 8):
                board(m, "iron", x, -2, 37, 3, 1, 54)
            slab(m, "chrome", 259, 10, 141, 5)
        else:
            m.ring(g, 0, 0, length - 9, 10, 9, 4, "y")
    elif key in ("knorrhane_spoon", "knorrhane_cooking_spoon", "ikea_365_hjalte_soup_ladle"):
        c, r, h, a, length = {
            "knorrhane_spoon": ("343336", 39, 23, 1.46, 311),
            "knorrhane_cooking_spoon": ("e89e75", 30, 17, 1.68, 330),
            "ikea_365_hjalte_soup_ladle": (S, 46, 39, 1, 330),
        }[key]
        vessel(
            m,
            c,
            [(r * 0.24, 0), (r * 0.62, h * 0.23), (r * 0.86, h * 0.58), (r, h)],
            base=3,
            gauge=2,
            aspect=a,
        )
        rail(
            m, c, 6, (0, a * r - 6, h - 5), (0, a * r + 18, h + 9), (0, length - r * a - 12, h + 52)
        )
        rail(
            m,
            K if c == S else "673b33",
            9,
            (0, length - r * a - 101, h + 33),
            (0, length - r * a, h + 55),
        )
    elif key in ("vardagen_tongs", "tillampad_grill_tongs"):
        length = 305 if key == "vardagen_tongs" else 178
        rail(m, S, 5, (-27, 0, 49), (-7, 0, length), (7, 0, length), (27, 0, 49))
        for s in (-1, 1):
            if key == "vardagen_tongs":
                rail(m, "maple", 8, (s * 18, 0, 155), (s * 11, 0, 252))
            m.oval("rubber" if key == "tillampad_grill_tongs" else S, s * 26, 0, 34, 10, 31, 68)
        if key == "tillampad_grill_tongs":
            board(m, S, 0, 0, 91, 41, 6, 11)
    elif key == "prickig_microwave_lid":
        shell(
            m,
            G,
            [
                (127, 0),
                (109, 93),
                (98, 100),
                (62, 101),
                (54, 96),
                (54, 93),
                (97, 97),
                (106, 91),
                (124, 0),
            ],
            closed=True,
        )
        slab(m, G, 95, 56, 3)
        for x, y in orbit(10, 39):
            m.cylinder("steel", x, y, 96, 4, 1.7)
    elif key == "lamplig_pot_stand":
        for y in range(-120, 121, 40):
            rail(m, S, 4, (-254, y, 18), (254, y, 18))
        for x in [-213, 213]:
            rail(m, S, 5, (x, -139, 10), (x, 139, 10))
            for y in [-116, 116]:
                slab(m, "rubber", 5, 7, 10, x=x, y=y)
    elif key == "heat_trivet":
        slab(m, "cork", 6, 139, 12)
        rim(m, "wood", 8, 138, 1.6)
    elif key in ("klockren_disc_lid", "klockren_glass_lid"):
        c = G if key == "klockren_glass_lid" else "aba6a0"
        slab(m, c, 8, 130 if c == G else 105, 5)
        if c == G:
            for r in [124, 131, 137]:
                rim(m, "rubber", 7, r, 4)
            slab(m, S, 14, 22, 8)
            slab(m, K, 24, 30, 14, 6)
        else:
            rail(m, c, 5, (-26, 0, 9), (-26, 0, 25), (26, 0, 25), (26, 0, 9))
    elif key == "havstulpan_pizza_cutter":
        m.cylinder(S, 0, 0, 0, 48, 2, "y", 96)
        m.cylinder("chrome", 0, 0, 0, 7, 13, "y")
        rail(m, S, 4, (0, -4, 0), (-20, -4, 61))
        rail(m, "maple", 12, (-20, -4, 52), (-26, -4, 111), (8, -4, 166))
        rail(m, S, 3, (-49, -4, 36), (-19, -4, 63), (9, -4, 48))
    elif key == "ikea_365_knife_block":
        slab(m, "acacia", 10, 63, 20, 4)
        m.ring("blackmetal", 0, 0, 126, 58, 229, 54)
        slab(m, "mesh", 129, 55, 221)
        for x in range(-36, 37, 12):
            board(m, "rubber", x, 0, 239, 2, 2 * (2750 - x * x) ** 0.5, 3)
    elif key in ("riklig_tea_pot", "upphetta_coffee_press"):
        tea = key == "riklig_tea_pot"
        r, h = (79, 111) if tea else (51, 189)
        vessel(m, G, [(r - 13, 0), (r - 2, 10), (r, 24), (r - 4, h - 12), (r, h)])
        rail(
            m,
            G if tea else K,
            8,
            (r - 6, 0, h - 13),
            (r + 54, 0, h - 13),
            (r + 51, 0, 42),
            (r - 6, 0, 26),
        )
        slab(m, K, h + 3, r + 1, 9, 4)
        if tea:
            slab(m, "mesh", 75, 29, 84)
            slab(m, "rubber", 120, 55, 6)
            rail(m, G, 11, (-r + 8, 0, 86), (-r - 19, 0, 109))
        else:
            slab(m, K, 7, r + 4, 13)
            m.cylinder(S, 0, 0, 117, 4, 211)
            slab(m, S, 44, 46, 8)
            slab(m, K, 219, 18, 19, 7)
            rim(m, S, 168, r, 3)
    elif key == "vattentat_kettle":
        shell(m, S, [(72, 0), (97, 8), (97, 52), (91, 80), (69, 109), (44, 116)])
        slab(m, "chrome", 117, 49, 7)
        m.oval(K, 0, 0, 132, 28, 28, 31)
        rail(m, K, 12, (-74, 0, 89), (-68, 0, 179), (0, 0, 215), (81, 0, 184), (82, 0, 75))
        shell(m, S, [(28, 0), (21, 53), (19, 69)], axis=(-0.76, 0, 0.65), pos=(-76, 0, 62))
        rail(m, K, 11, (-121, 0, 104), (-136, 0, 117))
    else:
        c, r, h, b = {
            "grilla_grill_pan": ("powder", 130, 51, 114),
            "middagsmat_wok": (S, 165, 102, 69),
            "vardagen_lidded_wok": (S, 139, 89, 75),
            "klippfisk_saute_pan": ("447373", 139, 89, 104),
            "ikea_365_saucepan": (S, 89, 102, 83),
            "klippfisk_saucepan": ("273849", 95, 102, 81),
        }[key]
        vessel(
            m,
            c,
            [(b, 0), (b + 5, 5), ((r + b) * 0.5, h * 0.3), (r - 6, h * 0.8), (r, h)],
            gauge=4,
            power=0.21 if key == "grilla_grill_pan" else 1,
        )
        if key == "grilla_grill_pan":
            for x in range(-100, 101, 12):
                rail(m, c, 2, (x, -101, 7), (x, 101, 7))
        else:
            rim(m, S if c == S else K, h - 1, r - 1, 2)
        grip = {
            "grilla_grill_pan": "maple",
            "middagsmat_wok": K,
            "vardagen_lidded_wok": WOOD,
            "klippfisk_saute_pan": WOOD,
            "klippfisk_saucepan": WOOD,
        }.get(key, S)
        rail(m, S, 8, (r - 19, 0, h - 18), (r + 47, 0, h))
        rail(
            m,
            grip,
            13,
            (r + 35, 0, h - 3),
            (r + (95 if key == "grilla_grill_pan" else 189), 0, h + 32),
        )
        if key in ("klippfisk_saute_pan", "klippfisk_saucepan"):
            rail(
                m,
                K,
                6,
                (-r + 16, 39, h - 15),
                (-r - 38, 35, h),
                (-r - 38, -35, h),
                (-r + 16, -39, h - 15),
            )
            rail(m, WOOD, 12, (-r - 34, 34, h), (-r - 34, -34, h))
        if key not in ("grilla_grill_pan", "middagsmat_wok"):
            shell(
                m,
                G,
                [
                    (r - 1, h),
                    (r * 0.86, h + 9),
                    (r * 0.4, h + 20),
                    (10, h + 22),
                    (9, h + 18),
                    (r * 0.4, h + 16),
                    (r * 0.86, h + 5),
                    (r - 5, h - 2),
                ],
                closed=True,
            )
            if key == "ikea_365_saucepan":
                rail(m, S, 6, (-37, 0, h + 17), (-37, 0, h + 48), (37, 0, h + 48), (37, 0, h + 17))
            else:
                slab(m, K, h + 27, 13, 21)
                slab(m, grip, h + 46, 18, 24, 5)
