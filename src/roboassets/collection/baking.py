"""Bakeware, wire tools and punched sheets for food preparation."""

from .forms import drilled
from .housewares import board, rail, rim, shell, slab, vessel
from .parts import orbit

S, W, WOOD = "steel", "ceramic", "maple"


def perforated(w, h, n, k, r, y, z):
    holes = [
        (w * ((i + 0.5) / n - 0.5), h * ((j + 0.5) / k - 0.5)) for j in range(k) for i in range(n)
    ]
    points, faces = drilled((w, h, 2), n, k, holes, r, 0.56)
    return points[:, [0, 2, 1]] * [1, -1, 1] + [0, y, z], faces


def build(m, key):
    if key == "lattbakad_cooling_rack":
        for x in range(-180, 181, 10):
            rail(m, S, 1.5, (x, -139, 73), (x, 139, 73))
        for y in (-138, 0, 138):
            rail(m, S, 3, (-190, y, 70), (190, y, 70))
        for s in (-1, 1):
            x = s * 133
            rail(m, S, 3, (x, -138, 71), (x * 1.32, -105, 2), (x * 1.32, 105, 2), (x, 138, 71))
    elif key == "lattbakad_scraper":
        c = "87c8cc"
        m.plate(
            c,
            [
                (-50, -26),
                (-43, -45),
                (-29, -60),
                (0, -66),
                (31, -59),
                (47, -43),
                (51, -21),
                (45, 11),
                (17, 64),
                (0, 72),
                (-17, 64),
                (-45, 11),
            ],
            0,
            5,
            edge=2,
        )
        m.ring(c, 0, 51, 2, 10, 3, 6)
        m.cylinder("rubber", 0, 51, 2, 6, 2)
    elif key == "vinterrocka_springform":
        vessel(m, S, [(124, 0), (129, 3), (128, 8), (128, 57)], base=3, gauge=2)
        for z in [4, 55]:
            rim(m, "chrome", z, 129, 1.5)
        board(m, S, 0, -129, 26, 56, 6, 25)
        board(m, "chrome", 9, -134, 27, 49, 6, 17)
        for x in [-18, 20]:
            m.cylinder("iron", x, -137, 26, 3, 3, "y")
    elif key == "baktider_rolling_pin":
        shell(
            m,
            WOOD,
            [(7, -228), (10, -222), (12, -155), (13, 0), (12, 155), (10, 222), (7, 228)],
            axis=(1, 0, 0),
        )
        for x in [-214, 214]:
            m.cylinder("wood", x, 0, 0, 10.7, 2, "x")
    elif key == "lattbakad_dough_cutter":
        board(m, S, 0, 0, 57, 156, 2, 114)
        m.cylinder("ded6ca", 0, 0, 107, 15, 156, "x")
        for x in [-42, 42]:
            m.cylinder(S, x, 0, 108, 4, 31, "y")
    elif key == "idealisk_sifter":
        m.ring(S, 0, 0, 47, 53, 94, 51)
        slab(m, "mesh", 5, 52, 3)
        for z in [4, 47, 93]:
            rim(m, "chrome", z, 53, 1.5)
        rail(m, S, 5, (51, 0, 87), (98, 0, 87), (98, 0, 6), (52, 0, 6))
        rail(m, "chrome", 3, (51, 0, 82), (80, 0, 79), (80, 0, 24), (52, 0, 13))
    elif key == "baktider_muffin_pan":
        c = "edd1b3"
        holes = [(x, y) for y in (-76, 0, 76) for x in [-129, -43, 43, 129]]
        size = (344, 228, 3)
        m.add(c, (0, 0, 30), size, "drilled", size, 4, 3, holes, 31, 1)
        for x, y in holes:
            vessel(m, c, [(24, 0), (27, 3), (34, 32)], base=3, gauge=2.5, pos=(x, y, 0))
    elif key == "svartabborre_tray_stand":
        for s in [-1, 1]:
            board(m, "blackmetal", s * 130, 121, 165, 10, 11, 330)
            for z in [16, 109, 202, 295]:
                for y in [-123, 121]:
                    board(m, "blackmetal", 0, y, z, 270, 9, 14)
                board(m, "blackmetal", s * 130, 0, z, 10, 251, 14)
    elif key in ("vardagen_dough_whisk", "koncis_whisk"):
        wire = key == "koncis_whisk"
        slab(m, S if wire else WOOD, 75, 9 if wire else 12, 150, 6)
        slab(m, "chrome", 149, 10, 15)
        if wire:
            for x, y in orbit(6, 38):
                rail(
                    m,
                    S,
                    1.5,
                    (0.08 * x, 0.08 * y, 150),
                    (x, y, 243),
                    (x, y, 303),
                    (-x, -y, 303),
                    (-x, -y, 243),
                    (-0.08 * x, -0.08 * y, 150),
                )
        else:
            rail(m, S, 2, (0, 0, 150), (0, 0, 177))
            for x, z, r in [(0, 213, 46), (-15, 223, 26), (19, 199, 21)]:
                m.loop(S, x, 0, z, r * 2, r * 2, 2.3, "y")
    elif key == "bandslatting_proofing_basket":
        vessel(m, "reed", [(56, 0), (69, 7), (89, 33), (114, 102)], gauge=8, base=8)
        for i in range(10):
            rim(m, "reed", 5 + 10 * i, 65 + 6 * min(i, 3) + 3.8 * max(0, i - 3), 6)
    elif key in (
        "lyckad_loaf_dish",
        "koncis_roaster",
        "lattviktig_gratin",
        "poetisk_fluted_baker",
        "baktider_oven_pan",
        "fisktarna_pie_dish",
        "havstulpan_pizza_pan",
    ):
        c, r, d, h, p = {
            "lyckad_loaf_dish": (W, 144, 185, 64, 0.26),
            "koncis_roaster": (S, 187, 330, 76, 0.22),
            "lattviktig_gratin": (W, 136, 178, 76, 1),
            "poetisk_fluted_baker": (W, 165, 229, 76, 0.26),
            "baktider_oven_pan": (S, 188, 330, 102, 0.23),
            "fisktarna_pie_dish": ("opal", 127, 254, 76, 1),
            "havstulpan_pizza_pan": ("powder", 162, 324, 24, 1),
        }[key]
        spec = {"power": p, "aspect": d / (2 * r)}
        vessel(
            m,
            c,
            [(r - 24, 0), (r - 14, 4), (r - 9, h * 0.33), (r - 6, h - 8), (r, h - 4), (r, h)],
            gauge=4,
            base=6,
            flutes=48 if key in ("poetisk_fluted_baker", "fisktarna_pie_dish") else 0,
            relief=0.014 if key in ("poetisk_fluted_baker", "fisktarna_pie_dish") else 0,
            **spec,
        )
        if key in ("lattviktig_gratin", "havstulpan_pizza_pan"):
            for s in [-1, 1]:
                slab(m, c, h - 4, 27, 7, x=s * (r - 9), aspect=1.37, power=0.54)
        elif key in ("koncis_roaster", "baktider_oven_pan"):
            for s in [-1, 1]:
                x = s * (r - 10)
                z = h + 34 if key == "baktider_oven_pan" else h - 53
                rail(
                    m, S, 4, (x, 92, h - 17), (s * 199, 92, z), (s * 199, -92, z), (x, -92, h - 17)
                )
            for x in range(-150, 151, 25):
                rail(m, S, 2, (x, -140, 25), (x, 140, 25))
            for y in [-132, 132]:
                rail(m, S, 3, (-156, y, 22), (156, y, 22))
                for x in (-126, 126):
                    rail(m, S, 3, (x, y, 23), (x, y, 5))
        else:
            slab(m, c, 2, r - 23, 6, **spec)
    elif key == "krispig_cake_carrier":
        slab(m, "white", 7, 181, 14, 6)
        shell(
            m,
            "glass",
            [
                (177, 10),
                (162, 142),
                (156, 150),
                (143, 153),
                (142, 150),
                (154, 146),
                (159, 141),
                (174, 10),
            ],
            closed=True,
        )
        slab(m, "glass", 151, 144, 4)
        rail(m, "white", 6, (-45, 0, 151), (-45, 0, 168), (45, 0, 168), (45, 0, 151))
        for x in [-178, 178]:
            board(m, "white", x, 0, 16, 9, 50, 25)
    elif key == "lattbakad_brush":
        shell(m, "ded7be", [(9, 0), (10, 14), (7, 121), (14, 135), (14, 144)])
        for x, y in orbit(19, 10):
            rail(m, "flax", 1.5, (x, y, 143), (x * 1.2, y * 1.2, 181))
        m.cylinder("flax", 0, 0, 162, 8, 37)
    elif key in ("idealisk_box_grater", "vardagen_rasp"):
        if key == "idealisk_box_grater":
            m.sculpt(S, perforated, 120, 167, 7, 9, 5, -48, 84)
            for x in [-59, 59]:
                board(m, S, x, 0, 84, 2, 96, 167)
            board(m, S, 0, 48, 84, 120, 2, 167)
            rail(m, S, 6, (-57, 0, 162), (-57, 0, 196), (57, 0, 196), (57, 0, 162))
        else:
            m.sculpt(S, perforated, 39, 196, 5, 24, 1.9, 0, 98)
            for x in [-19, 19]:
                rail(m, S, 2, (x, 0, 0), (x, 0, 205), (0, 0, 213))
            slab(m, WOOD, 268, 11, 124, 6)
            slab(m, S, 211, 12, 12)
    elif key == "idealisk_potato_press":
        vessel(m, S, [(39, 0), (41, 5), (41, 84)])
        for x, y in orbit(26, 40):
            m.cylinder("iron", x, y, 19, 2, 1.5)
        for z in [11, 20, 29]:
            for x in range(-24, 25, 8):
                m.oval("powder", x, -((41**2 - x**2) ** 0.5), z, 4, 3, 4)
        board(m, S, 91, 0, 78, 209, 28, 7)
        rail(m, S, 6, (-42, 0, 75), (-41, 0, 100), (197, 0, 141))
        m.cylinder(S, -38, 0, 79, 9, 37, "y")
    elif key == "koncis_cheese_plane":
        slab(m, S, 168, 9, 122, 5)
        rail(m, S, 4, (0, 0, 109), (0, 0, 89))
        m.plate(S, [(-24, 0), (24, 0), (36, 61), (6, 92), (-6, 92), (-36, 61)], 0, 3, side=True)
        board(m, "iron", 0, -1.5, 53, 51, 1, 4)
        board(m, "chrome", 0, -3, 50, 51, 3, 3)
    else:
        vessel(m, "powder", [(72, 0), (76, 4), (76, 102)], gauge=22, base=25)
        slab(m, "iron", 24, 76.5, 46)
        rail(m, "powder", 21, (0, 0, 30), (76, 0, 161))
