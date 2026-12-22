"""Hollow glassware, glazed cups, carafes and lidded vessels."""

from .housewares import board, rail, rim, shell, slab, vessel


def build(m, key):
    glass, blue, clay = "glass", "azure", "ceramic"
    if key in (
        "pokal_tumbler",
        "olivtrast_glass",
        "klipplax_twist_glass",
        "vitabborre_tall_cup",
        "lodrat_beer_glass",
    ):
        mat, profile, n, relief, twist = {
            "pokal_tumbler": (
                glass,
                [(28, 0), (31, 4), (35, 81), (39, 90), (43, 149), (44, 152)],
                12,
                0.023,
                0,
            ),
            "olivtrast_glass": (
                "tea",
                [(28, 0), (34, 3), (36, 9), (38, 39), (44, 42), (46, 49), (46, 76)],
                0,
                0,
                0,
            ),
            "klipplax_twist_glass": (
                glass,
                [(29, 0), (30, 5), (34, 62), (37, 97)],
                28,
                0.019,
                -0.011,
            ),
            "vitabborre_tall_cup": ("mint", [(32, 0), (35, 3), (42, 148), (42, 152)], 0, 0, 0),
            "lodrat_beer_glass": (
                glass,
                [(26, 0), (29, 3), (29, 24), (31, 51), (38, 92), (40, 131), (39, 152)],
                0,
                0,
                0,
            ),
        }[key]
        vessel(m, mat, profile, flutes=n, relief=relief, twist=twist, gauge=2.3, base=9)
        rim(m, mat, 1.5, profile[0][0], 1.7)
    elif key in (
        "dyrgrip_red_wine",
        "ankeblomster_stemware",
        "dyrgrip_flute",
        "fruktduva_coupe",
        "storsint_martini",
    ):
        h, b, r, wall = {
            "dyrgrip_red_wine": (
                203,
                86,
                43,
                [(12, 0), (31, 6), (45, 16), (51, 30), (51, 46), (46, 81), (38, 117)],
            ),
            "ankeblomster_stemware": (
                178,
                81,
                34,
                [(8, 0), (18, 6), (32, 23), (39, 51), (38, 73), (33, 97)],
            ),
            "dyrgrip_flute": (
                229,
                102,
                35,
                [(7, 0), (17, 6), (23, 17), (27, 59), (24, 110), (22, 127)],
            ),
            "fruktduva_coupe": (
                89,
                44,
                48,
                [(18, 0), (34, 2), (48, 8), (58, 15), (61, 26), (60, 45)],
            ),
            "storsint_martini": (178, 104, 39, [(6, 0), (13, 9), (56, 69), (62, 74)]),
        }[key]
        shell(
            m,
            glass,
            [
                (r - 2, 0),
                (r, 1.7),
                (r - 1, 3.3),
                (0.57 * r, 4.8),
                (9, 8),
                (4, 13),
                (3.6, b - 8),
                (6, b),
                (10, b + 2),
            ],
        )
        vessel(m, glass, wall, pos=(0, 0, b), gauge=1.65, base=4)
        if key == "ankeblomster_stemware":
            m.oval(glass, 0, 0, 72, 19, 19, 26)
    elif key in (
        "gladelig_blue_mug",
        "fargklar_mug",
        "stelna_glass_mug",
        "dinera_mug",
        "ofantligt_ribbed_mug",
        "blomvecklare_cup",
        "espresso_cup_saucer",
        "batikbotia_mug",
        "skuggstubb_mug",
    ):
        mat, h, r, foot, middle = {
            "gladelig_blue_mug": (blue, 83, 48, 35, 48),
            "fargklar_mug": ("blush", 102, 51, 32, 46),
            "stelna_glass_mug": (glass, 70, 43, 29, 37),
            "dinera_mug": ("3c3c46", 89, 41, 30, 37),
            "ofantligt_ribbed_mug": (clay, 102, 43, 29, 40),
            "blomvecklare_cup": ("blush", 76, 51, 29, 51),
            "espresso_cup_saucer": (clay, 56, 31, 21, 27),
            "batikbotia_mug": ("bisque", 89, 41, 36, 39),
            "skuggstubb_mug": ("983123", 102, 43, 41, 43),
        }[key]
        z = 8 if key == "espresso_cup_saucer" else 1
        if key == "espresso_cup_saucer":
            vessel(m, mat, [(29, 0), (34, 2), (47, 5), (66, 14), (68, 18)], base=8)
        ribbed = key == "ofantligt_ribbed_mug"
        wall = [
            (foot, 0),
            (foot, 5),
            (min(foot + 4, middle - 2), 7),
            (middle - 2, h * 0.29),
            (middle, h * 0.52),
            (r, h - 5),
            (r, h),
        ]
        if key == "blomvecklare_cup":
            wall = [(27, 0), (29, 8), (40, 13), (49, 25), (52, 46), (51, h)]
        vessel(
            m,
            mat,
            wall,
            pos=(0, 0, z),
            gauge=3.4,
            base=9,
            flutes=60 if ribbed else 0,
            relief=0.012 if ribbed else 0,
        )
        if key in ("gladelig_blue_mug", "fargklar_mug", "batikbotia_mug"):
            lip = {
                "gladelig_blue_mug": "713922",
                "fargklar_mug": "b48555",
                "batikbotia_mug": "dca323",
            }[key]
            rim(m, lip, z + h - 0.9, r - 1.6, 1.82)
            if key == "batikbotia_mug":
                m.ring(lip, 0, 0, z + h - 5, r - 1.6, 9, r - 4)
        if key == "stelna_glass_mug":
            m.plate(
                glass,
                [(r - 2, 70), (r + 16, 70), (r + 17, 47), (r + 12, 45), (r + 9, 52), (r - 4, 49)],
                0,
                14,
                side=True,
                edge=1.7,
            )
        else:
            reach = 24 if key == "espresso_cup_saucer" else 35
            handle = "17483b" if key == "skuggstubb_mug" else mat
            m.grasp(
                rail(
                    m,
                    handle,
                    4.1 if h < 60 else 5.6,
                    (r - 5, 0, z + h * 0.8),
                    (r + reach * 0.74, 0, z + h * 0.91),
                    (r + reach, 0, z + h * 0.7),
                    (r + reach * 0.91, 0, z + h * 0.4),
                    (middle - 6, 0, z + h * 0.2),
                ),
                "y",
            )
    elif key in (
        "cork_carafe",
        "cork_lid_pitcher",
        "vinterfint_clasp_bottle",
        "gladelig_blue_pitcher",
        "storsint_decanter",
    ):
        if key == "gladelig_blue_pitcher":
            m.pour(blue, 53, 226, 63, 4)
            rail(m, blue, 7, (39, 0, 197), (95, 0, 191), (103, 0, 109), (82, 0, 78), (47, 0, 68))
            return
        profile = {
            "cork_carafe": [(40, 0), (44, 6), (44, 172), (42, 186), (26, 208), (25, 253)],
            "cork_lid_pitcher": [(48, 0), (53, 6), (54, 188)],
            "vinterfint_clasp_bottle": [
                (36, 0),
                (39, 6),
                (39, 143),
                (36, 160),
                (19, 181),
                (16, 194),
                (16, 213),
            ],
            "storsint_decanter": [
                (62, 0),
                (85, 6),
                (99, 18),
                (101, 32),
                (96, 51),
                (82, 69),
                (54, 96),
                (32, 126),
                (25, 159),
                (24, 195),
                (26, 232),
                (37, 258),
            ],
        }[key]
        mat = "oliveglass" if key == "vinterfint_clasp_bottle" else glass
        vessel(
            m,
            mat,
            profile,
            gauge=3.7,
            flutes=36 if key == "vinterfint_clasp_bottle" else 0,
            relief=0.012 if key == "vinterfint_clasp_bottle" else 0,
        )
        rim(m, mat, 2, profile[0][0], 2.25)
        if key in ("cork_carafe", "cork_lid_pitcher"):
            r, h = profile[-1]
            shell(
                m,
                "cork",
                [
                    (r - 6, h - 18),
                    (r - 3, h - 15),
                    (r - 3, h),
                    (r + 2, h + 1),
                    (r + 3, h + 16),
                    (r + 1, h + 18),
                ],
            )
            if key == "cork_lid_pitcher":
                rail(
                    m,
                    glass,
                    7,
                    (51, 0, 177),
                    (100, 0, 164),
                    (104, 0, 101),
                    (91, 0, 74),
                    (50, 0, 51),
                )
        if key == "vinterfint_clasp_bottle":
            m.cylinder("ceramic", 0, 0, 218, 14, 16)
            m.cylinder("b93523", 0, 0, 213, 17, 4)
            rim(m, "steel", 193, 17, 1.6)
            for y in (-14, 14):
                rail(m, "steel", 1.45, (-12, y, 191), (-24, y, 179), (-27, y, 215), (0, y, 226))
            rail(m, "steel", 1.4, (0, -15, 225), (0, 15, 225))
    else:
        vessel(m, "steel", [(31, 0), (35, 4), (39, 124), (39, 132)])
        slab(m, "black", 137, 40, 22)
        slab(m, "powder", 150, 36, 8)
        board(m, "e0b028", 0, -27, 155, 23, 18, 8, 3)
        rim(m, "rubber", 5, 34, 2)
