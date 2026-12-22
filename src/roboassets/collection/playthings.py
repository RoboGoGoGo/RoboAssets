"""Playroom assemblies, counting toys and low seating."""

from .housewares import board, corners, rail, rim, shell, slab, tub
from .parts import orbit

WOOD, W, K, R, Y, B, G, A = (
    "maple",
    "white",
    "rubber",
    "cf392e",
    "efb725",
    "297bba",
    "1d8459",
    "e5741f",
)
colors = (R, A, Y, G, "42b4ad", B, "ec9a9d", "6e5587", WOOD, "aab9b0")


def wheels(m, x, y, r, c):
    for i in [-x, x]:
        m.cylinder("steel", i, 0, r, r * 0.18, y * 2, "y")
        for s in [-1, 1]:
            m.cylinder(c, i, s * y, r, r, r * 0.44, "y")
            m.cylinder(W if c == K else K, i, s * (y + r * 0.2), r, r * 0.57, r * 0.13, "y")
            m.cylinder("steel", i, s * (y + r * 0.27), r, r * 0.16, r * 0.08, "y")


def kitchen(m, w, h, c):
    for x, y in corners(w - 34, 365):
        board(m, c, x, y, 301, 34, 34, 602)
    for z in [82, 553]:
        board(m, WOOD, 0, 0, z, w, 400, 28)
    for x in [-w / 2 + 12, 0, w / 2 - 12]:
        board(m, c, x, 0, 316, 23, 391, 460)
    board(m, c, 0, 188, 310, w, 21, 450)
    for s in [-1, 1]:
        x = w * 0.245 * s
        board(m, c, x, -193, 310, w * 0.47, 21, 428)
        if s < 0:
            board(m, "screen", x, -204, 281, w * 0.37, 6, 245, 3)
        rail(
            m,
            "steel",
            10,
            (x - 109, -197, 479),
            (x - 109, -245, 479),
            (x + 109, -245, 479),
            (x + 109, -197, 479),
        )
        board(m, c, s * (w / 2 - 13), 117, (h + 570) / 2, 25, 162, h - 546)
    for z in [h - 239, h - 12]:
        board(m, c, 0, 117, z, w, 165, 24)
    board(m, c, 0, 115, h - 120, w * 0.52, 169, 218)
    board(m, "screen", 0, 28, h - 120, w * 0.42, 10, 152)
    board(m, "steel", w * 0.18, 16, h - 120, 13, 23, 105)
    board(m, "black", -0.23 * w, 0, 571, 284, 228, 12)
    for x in [-0.32 * w, -0.14 * w]:
        rim(m, "iron", 577, 55, 4, x=x)
    tub(m, "steel", 0.237 * w, -32, 566, 238, 179, 19, 6)
    rail(m, K, 11, (150, 88, 566), (150, 88, 702), (150, -21, 702), (150, -21, 665))
    if c != WOOD:
        for x in range(-250, 1, 80):
            m.cylinder("steel", x, -208, 519, 19, 24, "y")
    else:
        rail(m, "steel", 6, (-345, 61, 779), (345, 61, 779))
        for x in range(5):
            m.loop("steel", 95 + x * 41, 61, 767, 20, 38, 2, "x")


def build(m, key):
    if key in ("lillabo_train", "lillabo_locomotive"):
        wheels(m, 29, 17, 10, K)
        board(m, K, 0, 0, 19, 103, 31, 12)
        board(m, R if key == "lillabo_train" else G, 0, 0, 26, 102, 32, 10)
        if key == "lillabo_train":
            for c, y, d in [(W, 0, 32), ("screen", 0, 33)]:
                m.plate(
                    c,
                    [(-51, 30), (-32, 52), (44, 52), (51, 42), (51, 30)]
                    if c == W
                    else [(-49, 32), (-35, 46), (33, 46), (43, 40), (45, 32)],
                    y,
                    d,
                    side=True,
                )
            board(m, W, -45, 0, 34, 4, 32, 5)
            board(m, K, 6, 0, 53, 21, 9, 4)
        else:
            m.cylinder(R, -15, 0, 42, 14, 54, "x")
            slab(m, K, 58, 7, 19, x=-32)
            board(m, G, 27, 0, 44, 28, 36, 34)
            board(m, K, 27, 0, 63, 35, 43, 6)
            m.cylinder(Y, 27, 0, 50, 7, 38, "y")
    elif key == "lillabo_garage":
        board(m, "powder", 0, 0, 8, 408, 348, 16)
        for x, y in corners(352, 280):
            m.cylinder(WOOD, x, y, 96, 14, 182)
        board(m, G, 0, 0, 167, 411, 330, 14)
        board(m, G, 189, 0, 120, 26, 346, 236, 10)
        for x in [-185, -75]:
            board(m, WOOD, x, 79, 157, 16, 146, 313)
        board(m, WOOD, -130, 80, 296, 146, 155, 19)
        slab(m, G, 310, 70, 12, x=-130, y=80)
        rail(m, G, 12, (-192, -145, 91), (90, -145, 166))
        board(m, R, -122, -90, 191, 80, 43, 34, 13)
        board(m, "screen", -122, -90, 213, 52, 37, 23, 9)
    elif key == "underhalla_abacus":
        for s in (-1, 1):
            rail(m, "wood", 12, (s * 176, 0, 5), (s * 176, 0, 322))
            rail(m, WOOD, 11, (s * 176, 0, 174), (s * 176, 155, 4))
        for i, c in enumerate(colors):
            z = i * 31 + 24
            rail(m, "steel", 3, (-176, 0, z), (176, 0, z))
            for j in range(10):
                m.oval(
                    c if j < 5 else colors[(i + 2) % 10],
                    -149 + 24 * j + (89 if j >= 10 - i else 0),
                    0,
                    z,
                    23,
                    28,
                    28,
                )
    elif key == "duktig_doll_bed":
        board(m, WOOD, 0, 0, 101, 509, 342, 18)
        for x, y in corners(494, 332):
            board(m, WOOD, x, y, 146, 26, 26, 292, 5)
        for x in [-247, 247]:
            for z in [126, 259]:
                board(m, "pine_board", x, 0, z, 24, 331, 52, 6)
        board(m, "cotton", 0, 0, 131, 466, 320, 50, 18)
        board(m, "blush", 60, 0, 163, 333, 318, 23, 10)
        board(m, "denim", -171, 0, 165, 106, 296, 38, 17)
        for x in range(-73, 210, 41):
            board(m, "cotton", x, 0, 175, 13, 306, 4)
    elif key == "duktig_register":
        board(m, WOOD, 0, 0, 36, 178, 190, 72, 9)
        board(m, W, 0, 0, 70, 169, 182, 9)
        board(m, R, 0, -94, 30, 157, 6, 33)
        board(m, WOOD, 0, 72, 87, 169, 41, 44, 6)
        m.badge("screen", (0, 51, 91), (121, 4, 23), "12.50")
        for i in range(4):
            for j in range(4):
                m.printed(
                    K if i < 3 else colors[j],
                    (i * 27 - 48, j * 27 - 67, 77),
                    (24, 24, 8),
                    str((9 - j * 3 + i) % 10),
                )
    elif key == "blomfluga_toolbox":
        tub(m, WOOD, 0, 0, 0, 246, 136, 49, 13)
        for x in (-116, 116):
            board(m, G, x, 0, 77, 17, 126, 153, 8)
        m.cylinder(WOOD, 0, 0, 128, 15, 237, "x")
        for i in range(6):
            m.cylinder(colors[i], (i - 2.5) * 34, -68, 24, 10, 16, "y")
    elif key == "duktig_toy_kitchen":
        kitchen(m, 721, 1089, WOOD)
    elif key == "silltrut_kitchenette":
        kitchen(m, 679, 1000, "9b9896")
    elif key == "fjallvrak_block_tower":
        for i in range(18):
            for j in range(3):
                a = 23.8 * (j - 1)
                board(
                    m,
                    (WOOD, W, R, B, Y, "blush")[((i * 3 + j) * 7 + i // 3) % 6],
                    a if i % 2 else 0,
                    0 if i % 2 else a,
                    i * 14 + 7,
                    24 if i % 2 else 72,
                    72 if i % 2 else 24,
                    14,
                    1,
                )
    elif key == "fjallvrak_tangram":
        tub(m, WOOD, 0, 0, 0, 216, 216, 12, 7)
        for i, p in enumerate(
            [
                [(0, 0), (4, 0), (2, 2)],
                [(0, 0), (2, 2), (0, 4)],
                [(4, 0), (4, 2), (3, 1)],
                [(3, 1), (4, 2), (3, 3), (2, 2)],
                [(4, 2), (4, 4), (2, 4)],
                [(1, 3), (2, 2), (3, 3)],
                [(0, 4), (1, 3), (3, 3), (2, 4)],
            ]
        ):
            m.plate(
                (B, Y, A, K, R, W, "blush")[i],
                [(50 * x - 100, 50 * y - 100) for x, y in p],
                11,
                9,
                edge=1,
            )
    elif key == "falthare_ride_on":
        wheels(m, 241, 145, 78, W)
        board(m, R, 0, 0, 143, 658, 211, 132, 45)
        board(m, WOOD, 61, 0, 217, 178, 143, 31, 15)
        rail(m, K, 15, (-178, 0, 191), (-178, 0, 337))
        rim(m, K, 336, 75, 14, x=-178)
        slab(m, K, 336, 75, 15, x=-178)
    elif key == "duktig_pizza":
        slab(m, "flax", 12, 131, 20, 5)
        board(m, "flax", 151, 0, 11, 144, 61, 18, 8)
        slab(m, "enamel", 25, 117, 11)
        rim(m, "bread", 30, 115, 9)
        for i, (x, y) in enumerate(orbit(12, 80)):
            slab(m, ("moss", "bisque", W)[i % 3], 32, 14, 5, x=x, y=y)
        for x, y in orbit(4, 111, 0.4):
            rail(m, "bisque", 4, (0, 0, 32), (x, y, 32))
    elif key == "grejsimojs_stacker":
        for i, r in enumerate([249, 192, 145]):
            slab(m, ("blush", B, G)[i], i * 125 + 62, r, 126, 32)
            slab(m, ("bd382e", "f1b857", "e6b4c4")[i], i * 125 + 118, r - 5, 16, 7)
            rim(m, "flax", i * 125 + 115, r - 7, 3)
    elif key == "grejsimojs_rocker":
        for i, c in enumerate(["wood", WOOD, "ash"]):

            def arc(x, t, layer=i):
                return 155 * (x / 365) ** 2 + 7 * layer + t

            m.plate(
                c,
                [(x, arc(x, 0)) for x in range(-365, 366, 10)]
                + [(x, arc(x, 7)) for x in range(365, -366, -10)],
                0,
                279,
                edge=1,
                side=True,
            )
    elif key == "majbagge_monocular":
        for c, x, r, h in [
            (G, 0, 19, 73),
            (A, -39, 21, 18),
            (A, 40, 14, 11),
            ("screen", -48, 16, 4),
        ]:
            m.cylinder(c, x, 0, 0, r, h, "x")
        m.loop(A, 77, 0, 0, 88, 31, 2.8)
    elif key == "uppsta_bead_maze":
        slab(m, WOOD, 12, 139, 24, 9, aspect=0.8, power=0.6)
        for i, c in enumerate([G, B, A]):
            y = i * 57 - 57
            rail(
                m,
                c,
                5,
                (-92, y, 20),
                (-127, y, 179),
                (-76, y, 295 - i * 50),
                (83, y, 330 - i * 51),
                (134, y, 171),
                (94, y, 20),
            )
            for j in range(4):
                m.oval(colors[i * 2 + j], -92 - j * 7, y, 44 + j * 30, 32, 32, 31)
    elif key == "uppsta_pound_bench":
        board(m, WOOD, 0, 0, 81, 236, 96, 21)
        for s in [-1, 1]:
            board(m, Y, s * 111, 0, 66, 18, 98, 132, 8)
        for i in range(8):
            slab(m, colors[i], 76 + i % 3 * 14, 14, 94, x=i // 2 * 51 - 74, y=24 * (-1) ** i)
    elif key == "uppsta_fox_tower":
        for i, c in enumerate([G, K, "blush", B, "mint", Y]):
            slab(m, c, i * 22 + 11, 60 - 5 * i, 23, 7)
        m.oval(A, 0, 0, 147, 66, 61, 50)
        for s in (-1, 1):
            m.oval(A, s * 21, 0, 165, 16, 17, 31)
            m.oval(W, s * 12, -24, 141, 28, 16, 19)
            m.oval(K, s * 12, -30, 150, 5, 6, 5)
        m.oval(K, 0, -32, 140, 9, 9, 9)
    elif key == "uppsta_hedgehog":
        wheels(m, 38, 24, 18, A)
        m.oval(WOOD, 0, 0, 45, 137, 47, 72)
        m.oval(WOOD, -57, 0, 36, 52, 41, 43)
        m.cylinder(K, -63, 0, 41, 4, 43, "y")
        m.oval(R, -81, 0, 36, 14, 15, 14)
        for x, z in orbit(16, 53):
            if z > 0:
                m.oval("wood", x, 0, 48 + 0.64 * z, 24, 47, 22)
        m.cylinder(Y, 0, 0, 49, 26, 52, "y")
    elif key == "uppsta_walker":
        wheels(m, 146, 125, 44, G)
        tub(m, G, 0, 0, 58, 370, 236, 96, 12)
        board(m, WOOD, 0, 0, 72, 348, 214, 11)
        rail(m, WOOD, 12, (137, -102, 106), (178, -102, 448), (178, 102, 448), (137, 102, 106))
    elif key in ("flisat_pine_stool", "grejsimojs_round_stool"):
        round_top = key == "grejsimojs_round_stool"
        slab(m, WOOD, 264, 120 if round_top else 160, 30, 11, power=1 if round_top else 0.29)
        for x, y in corners(137 if round_top else 207, 137 if round_top else 207):
            rail(
                m,
                A if round_top else WOOD,
                16,
                (x, y, 255),
                (x * 1.23, y * 1.23, 208),
                (x * 1.31, y * 1.31, 3),
            )
    else:
        r, d, h = (220, 349, 251) if key == "bolmen_step_stool" else (185, 241, 130)
        shell(
            m,
            W,
            [(r, 0), (r - 4, 17), (r - 36, h - 12), (r - 43, h)],
            aspect=d / (2 * r),
            power=0.3,
        )
        slab(m, "mint" if h == 130 else W, h, r - 48, 6, aspect=0.67, power=0.3)
        for x, y in corners(r * 1.43, d * 0.76):
            slab(m, "rubber", 0, 18, 10, x=x, y=y)
        for i in range(-4, 5):
            for j in range(-2, 3):
                slab(m, "b5d4ca" if h == 130 else "d5d8d5", h + 3, 6, 2, x=i * 28, y=j * 26)
