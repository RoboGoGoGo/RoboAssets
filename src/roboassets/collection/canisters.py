"""Pantry containers, condiment dispensers and countertop storage."""

from .housewares import board, corners, rim, shell, slab, tub, vessel
from .parts import orbit

G, WOOD, S, K = "glass", "white_oak", "steel", "black"


def build(m, key):
    boxes = {
        "ikea_365_steel_box": (150, 150, 60, S, None),
        "havstobis_lunch_box": (210, 108, 68, G, "a2b6a9"),
        "kaptensfisk_snack_pod": (229, 127, 44, "f4d149", "ece6cd"),
        "ikea_365_bamboo_box": (321, 210, 115, "glass", WOOD),
        "korallvippa_pantry_box": (178, 102, 167, G, "white"),
        "klippkaktus_fridge_bin": (298, 190, 140, G, None),
        "blomning_coffee_tin": (102, 102, 83, "ceramic", "ceramic"),
    }
    if key in boxes:
        w, d, h, c, lid = boxes[key]
        spec = {"power": 0.53 if key == "kaptensfisk_snack_pod" else 0.23, "aspect": d / w}
        r = w / 2
        vessel(
            m,
            c,
            [
                (r * 0.87, 0),
                (r * 0.91, 3),
                (r * 0.93, h * 0.4),
                (r * 0.97, h - 9),
                (r, h - 6),
                (r, h),
            ],
            **spec,
        )
        if lid:
            slab(m, "brass" if key == "blomning_coffee_tin" else "e1ded6", h, r - 2, 5, **spec)
            slab(m, lid, h + 7, r, 12, 4, **spec)
            if key in ("havstobis_lunch_box", "kaptensfisk_snack_pod"):
                for s in [-1, 1]:
                    board(
                        m,
                        c if key == "kaptensfisk_snack_pod" else lid,
                        0,
                        s * d * 0.49,
                        h - 4,
                        w * 0.52,
                        6,
                        29,
                        3,
                    )
        elif key == "klippkaktus_fridge_bin":
            for i in range(9):
                board(m, "glass", (i - 4) * 26, 0, 6, 10, 154, 9, 4)
        else:
            shell(
                m, S, [(r - 3, h - 6), (r + 3, h - 4), (r + 3, h), (r - 3, h)], closed=True, **spec
            )
    elif key == "nalblecka_spice_rack":
        for z in [0, 242]:
            tub(m, "acacia", 0, 0, z, 381, 130, 37, 7)
        for x, y in corners(337, 94):
            m.cylinder("blackmetal", x, y, 132, 4, 252)
    elif key == "nalblecka_bread_bin":
        board(m, WOOD, 0, 0, 7, 381, 254, 14)
        board(m, WOOD, 0, 120, 120, 360, 12, 213)
        tub(m, WOOD, 0, 47, 190, 381, 160, 39, 10)
        for x in (-184, 184):
            board(m, WOOD, x, 0, 94, 13, 254, 184)
        for i in range(14):
            board(
                m,
                "acacia" if i % 4 == 0 else WOOD,
                0,
                -120 + i * 0.41 * i,
                20 + i * 12.8,
                357,
                15,
                14,
                3,
            )
        board(m, "wood", 0, -131, 38, 118, 20, 14, 4)
    elif key in (
        "eklatant_bamboo_jar",
        "vardagen_candy_jar",
        "brugdhaj_salt_jar",
        "eklatera_black_jar",
        "aftonhaj_swing_tin",
        "splitterny_snack_cup",
        "efterfragad_food_jar",
        "enkelsparig_vacuum_bottle",
    ):
        c, r, h, lid, b = {
            "eklatant_bamboo_jar": (G, 75, 161, WOOD, 17),
            "vardagen_candy_jar": (G, 73, 153, G, 10),
            "brugdhaj_salt_jar": ("bisque", 98, 174, "cork", 23),
            "eklatera_black_jar": ("powder", 51, 139, WOOD, 13),
            "aftonhaj_swing_tin": (S, 63, 115, S, 12),
            "splitterny_snack_cup": (G, 40, 98, "9d8771", 14),
            "efterfragad_food_jar": (S, 43, 121, K, 31),
            "enkelsparig_vacuum_bottle": (S, 35, 150, "ceramic", 28),
        }[key]
        q = r * (0.64 if key == "enkelsparig_vacuum_bottle" else 0.88)
        vessel(
            m,
            c,
            [
                (r * 0.86, 0),
                (r * 0.96, 3),
                (r, 11),
                (r if key != "aftonhaj_swing_tin" else q, h - 25),
                (q + 2, h - 13),
                (q, h - 7),
                (q + 2, h - 3),
                (q + 2, h),
            ],
            flutes=8 if key == "brugdhaj_salt_jar" else 0,
            relief=0.012,
        )
        rim(
            m,
            K if key in ("efterfragad_food_jar", "enkelsparig_vacuum_bottle") else lid,
            h - 2,
            q,
            2,
        )
        slab(m, lid, h + b / 2 - 1, q + 4, b, 4)
        if key == "vardagen_candy_jar":
            shell(m, G, [(11, 160), (8, 167), (15, 174), (13, 181), (8, 183)])
        if key == "aftonhaj_swing_tin":
            m.cylinder("iron", 0, 0, h + b, 1.8, q * 1.85, "x")
        if key == "splitterny_snack_cup":
            m.oval(G, 0, 0, 111, 74, 74, 57)
    elif key in ("aftonhaj_shaker", "plats_steel_shaker"):
        r = 19 if key == "aftonhaj_shaker" else 12.5
        if key == "aftonhaj_shaker":
            slab(m, "walnut", 12, 17, 24, 6)
        shell(
            m,
            S,
            [
                (r * 0.89, 17 if key == "aftonhaj_shaker" else 0),
                (r, 23 if key == "aftonhaj_shaker" else 2),
                (r, 36),
                (r * 0.86 if r == 19 else r, 70),
                (r * 0.81, 76),
            ],
        )
        for x, y in orbit(7, 6):
            m.cylinder("iron", x, y, 76, 0.95, 0.4)
        rim(m, "chrome", 74, r * 0.83, 1)
    else:
        c, r, h, q = {
            "citronhaj_spice_jar": (G, 38, 110, 33),
            "citronhaj_spice_bottle": (G, 19, 105, 16),
            "citronhaj_oil_pourer": (G, 20, 111, 15),
            "ikea_365_ihardig_pepper_mill": (G, 25, 67, 20),
            "citronhaj_sugar_pourer": (G, 32, 114, 30),
            "halvtom_vinegar_bottle": ("tea", 38, 140, 19),
        }[key]
        vessel(
            m,
            c,
            [
                (r - 4, 0),
                (r - 1, 2),
                (r, 7),
                (r if key != "halvtom_vinegar_bottle" else q + 3, h - 19),
                (q, h - 10),
                (q, h - 7),
                (q + 2, h - 4),
                (q + 2, h),
            ],
        )
        if key == "ikea_365_ihardig_pepper_mill":
            shell(m, K, [(21, 65), (25, 77), (25, 94), (21, 123), (18, 127)])
            slab(m, "rubber", 126, 15, 3)
        elif key == "halvtom_vinegar_bottle":
            shell(m, "ceramic", [(q, 136), (21, 139), (17, 167), (17, 178)])
            m.cylinder("walnut", 0, -18, 160, 3, 5, "y")
        else:
            slab(m, S, h + 6, q + 3, 16, 2)
            rim(m, "chrome", h + 2, q + 3, 1.2)
            if key in ("citronhaj_oil_pourer", "citronhaj_sugar_pourer"):
                m.ring(S, 0, 0, h + 21, 6, 44, 3)
                if key == "citronhaj_oil_pourer":
                    m.cylinder(S, 7, 0, h + 36, 2, 18, "x")
                    slab(m, S, h + 44, 7, 2)
            else:
                for j in range(2):
                    rim(m, S, h + 9 + j * 3, q + 2, 1.2)
