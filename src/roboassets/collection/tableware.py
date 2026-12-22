"""Thrown stoneware profiles, pressed glass and serving accessories."""

from math import cos, pi, sin

from .housewares import board, rail, rim, slab, tub, vessel
from .parts import orbit

W, G, WOOD = "ceramic", "glass", "white_oak"


def build(m, key):
    # outer radius, rise, foot ratio, curvature, wall thickness and fired edge
    ware = {
        "ikea_365_cereal_bowl": (W, 76, 76, 0.38, 0.47, 4, W),
        "fargklar_slate_bowl": ("485262", 82, 64, 0.43, 0.63, 5, "c18e58"),
        "havsgadda_ribbed_bowl": ("blush", 57, 51, 0.64, 0.89, 3, "aa5048"),
        "pelarkaktus_green_bowl": ("moss", 82, 58, 0.36, 0.56, 4, "354429"),
        "daggaster_soup_bowl": ("ceramic", 70, 62, 0.48, 0.52, 6, "bisque"),
        "forelltetra_blue_bowl": ("celadon", 76, 64, 0.41, 0.66, 5, "celadon"),
        "mossmal_sage_bowl": ("bcca9c", 82, 76, 0.42, 0.5, 5, "ced7a1"),
        "gladelig_grey_plate": ("ceramic", 127, 26, 0.64, 0.81, 5, "887155"),
        "fargklar_side_plate": ("76748a", 127, 25, 0.58, 0.67, 4, "aa8150"),
        "pelarkaktus_green_plate": ("moss", 127, 21, 0.71, 0.54, 5, "384324"),
        "gladelig_blue_dish": ("azure", 108, 56, 0.49, 0.59, 5, "624835"),
        "tuvhatta_steel_tray": ("steel", 165, 25, 0.83, 0.52, 2, "chrome"),
        "blanda_blank_steel_bowl": ("steel", 139, 127, 0.34, 0.49, 2, "chrome"),
        "blanda_clear_bowl": (G, 101, 102, 0.36, 0.45, 4, G),
        "gronsaker_wood_bowl": ("acacia", 139, 102, 0.44, 1.32, 9, "acacia"),
        "ombonad_walnut_tray": ("black_walnut", 216, 51, 0.96, 0.28, 7, "walnut"),
    }
    if key in ware:
        c, r, h, f, p, t, edge = ware[key]
        b = r * f
        foot = min(7, h * 0.14)
        wall = [(b, 0), (b + 1, foot - 1), (b + 3, foot)]
        for j in range(1, 10):
            u = j / 9
            wall.append((b + 3 + (r - b - 3) * u**p, foot + (h - foot) * u))
        if key == "daggaster_soup_bowl":
            wall[-1] = (73, h)
        vessel(
            m,
            c,
            wall,
            gauge=t,
            base=t + foot,
            flutes=40 if key == "havsgadda_ribbed_bowl" else 0,
            relief=0.018 if key == "havsgadda_ribbed_bowl" else 0,
        )
        rim(m, edge, h - t * 0.05, wall[-1][0] - t * 0.5, t * 0.48)
        if key in (
            "fargklar_slate_bowl",
            "gladelig_grey_plate",
            "gladelig_blue_dish",
            "daggaster_soup_bowl",
            "pelarkaktus_green_bowl",
        ):
            rim(m, edge, foot, b + 2, 1.2)
    elif key in ("ikea_365_platter", "mixtur_glass_dish"):
        r, d, h, c = (101, 102, 29, W) if key == "ikea_365_platter" else (178, 254, 62, G)
        spec = {"aspect": d / (2 * r), "power": 0.48 if key == "ikea_365_platter" else 0.18}
        vessel(m, c, [(r - 16, 0), (r - 9, 4), (r - 5, h - 10), (r, h)], gauge=5, **spec)
        if key == "mixtur_glass_dish":
            for s in (-1, 1):
                board(m, G, s * 173, 0, 59, 21, 155, 6, 3)
        else:
            slab(m, W, 1, 85, 4, **spec)
    elif key == "tofsand_serving_stand":
        for z, r in [(25, 143), (149, 136)]:
            rim(m, "opal", z, r, 3)
        for x, y in orbit(4, 140):
            rail(
                m,
                "opal",
                3,
                (x, y, 0),
                (x, y, 150),
                (0.91 * x, 0.91 * y, 231),
                (0.51 * x, 0.51 * y, 281),
                (0, 0, 289),
            )
        m.loop("opal", 0, 0, 307, 41, 41, 3, "y")
        for z in [25, 149]:
            for s in [-1, 1]:
                rail(m, "opal", 2, (-92, s * 107, z), (92, s * 107, z))
    elif key == "snudda_lazy_susan":
        slab(m, WOOD, 24, 190, 18, 4)
        slab(m, "ash", 9, 137, 15)
        rim(m, "rubber", 2, 132, 2)
    elif key == "fascinera_oval_board":
        outline = []
        for i in range(64):
            a = i * pi / 32
            outline.append((139 * cos(a), 91 * sin(a) * (1 - 0.34 * cos(a))))
        m.plate("acacia", outline, 10, 18, edge=4)
        for x in [-64, 64]:
            board(m, "walnut", x, 0, 1, 21, 96, 5)
    elif key == "tillstallning_napkin_fan":
        for y in [-22, 22]:
            for s in [-1, 1]:
                rail(m, "gold", 4, (s * 85, y, 3), (s * 72, y, 70), (s * 25, y, 134), (0, y, 149))
                for i in range(3):
                    rail(
                        m,
                        "gold",
                        3,
                        (s * (8 + 19 * i), y, 4),
                        (-s * (47 - 22 * i), y, 100 + 24 * i),
                    )
            rail(m, "gold", 4, (-86, y, 4), (86, y, 4))
        for x in [-75, 75]:
            rail(m, "gold", 4, (x, -22, 4), (x, 22, 4))
    elif key == "skogsror_napkin_holder":
        c = "9c8365"
        slab(m, c, 2, 64, 4, aspect=0.9)
        for y in [-42, 42]:
            outline = [(-63, 0), (-63, 117), (-54, 127), (54, 127), (63, 117), (63, 0)]
            outline.extend([(39 * cos(t * pi / 24), 56 * sin(t * pi / 24)) for t in range(25)])
            m.plate(c, outline, y, 4, side=True)
    elif key == "ostbit_bamboo_tray":
        tub(m, WOOD, 0, 0, 0, 279, 203, 25, 7)
    else:
        tub(m, "acacia", 0, 0, 0, 356, 229, 27, 8)
        for s in [-1, 1]:
            x = s * 174
            for y in [-83, 83]:
                board(m, WOOD, x, y, 34, 8, 60, 24, 3)
            board(m, WOOD, x, 0, 47, 8, 224, 9, 3)
