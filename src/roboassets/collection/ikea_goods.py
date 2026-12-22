"""Small household assemblies based on the saved product views."""

from .housewares import corners, rail, rim, shell, slab, vessel
from .parts import orbit


def build(m, kind, c):
    box = m.box
    cyl = m.cylinder
    if kind == "woven_hamper":
        vessel(m, c, [(182, 0), (196, 14), (200, 495)], gauge=9, base=15, flutes=72, relief=0.008)
        for z in range(17, 484, 15):
            rim(m, "black" if z in (422, 437, 482) else c, z, 199, 5)
        slab(m, c, 493, 201, 18)
        for r in (24, 42, 78, 96, 165, 185):
            rim(m, "black", 502, r, 10)
    elif kind == "laundry":
        vessel(
            m,
            c,
            [(278, 0), (290, 20), (299, 590)],
            aspect=0.61,
            power=0.19,
            gauge=11,
            flutes=46,
            relief=0.01,
        )
        slab(m, "flax", 575, 304, 45, 6, aspect=0.61, power=0.2)
        slab(m, c, 601, 303, 19, 5, aspect=0.61, power=0.2)
        box("leather", 0, -187, 587, 32, 12, 49)
        for x, y in corners(568, 333):
            cyl("reed", x, y, 300, 13, 600)
    elif kind == "tote":
        vessel(m, "flax", [(248, 0), (280, 249), (279, 264)], aspect=0.65, power=0.22, gauge=5)
        for s in (-1, 1):
            for dx in (-7, 0, 7):
                rail(
                    m,
                    "flax" if dx == 0 else "black",
                    4,
                    (-124 + dx, s * 176, 224),
                    (-119 + dx, s * 175, 391),
                    (119 + dx, s * 175, 391),
                    (124 + dx, s * 176, 224),
                )
    elif kind == "vehicles":
        for i, tint in enumerate(("e7a136", "eceae3", "c32832")):
            x = (i - 1) * 108
            box("maple", x, 0, 20, 108, 48, 12, 5)
            box(tint, x + 23, 0, 38, 36, 44, 29, 7)
            box("243138", x + 22, 0, 48, 25, 45, 14, 5)
            if i == 0:
                m.plate(
                    tint, [(x - 43, 24), (x + 4, 24), (x + 4, 53), (x - 54, 62)], 0, 48, side=True
                )
            elif i == 1:
                cyl("3f7d9a", x - 21, 0, 45, 22, 40, "y")
                cyl("white", x - 21, 0, 45, 14, 41, "y")
            else:
                box("black", x - 13, 0, 33, 38, 49, 18, 6)
                box(tint, x - 15, 0, 51, 35, 48, 32, 13)
            for offset in (-31, 31):
                for y in (-26, 26):
                    cyl("rubber", x + offset, y, 15, 15, 12, "y")
                    cyl("white", x + offset, y, 15, 9, 13, "y")
                    cyl("steel", x + offset, y, 15, 4, 14, "y")
    elif kind == "dishbrush":
        for x, y in orbit(30, 17):
            rail(m, c, 2, (x * 1.42, y * 1.42, 2), (x, y, 31))
        slab(m, c, 32, 25, 10)
        cyl("glass", 0, 0, 61, 20, 50)
        slab(m, c, 88, 23, 15)
        slab(m, "50b67d", 97, 17, 7)
    elif kind == "knife_board":
        box(c, 0, 0, 100, 241, 20, 194, 7)
        for x in (-96, 96):
            rail(m, c, 11, (x, 0, 170), (x, 106, 10))
        for z in (17, 81, 144):
            box("ash", 0, -10, z, 223, 2, 3)
    elif kind == "serving":
        slab(m, c, 3, 68, 6, aspect=1.63)
        for z in (16, 29, 42):
            m.loop(c, 0, 0, z, 136 + z * 0.39, 220 + z * 0.5, 2.5)
        for x, y in orbit(44, 1):
            rail(m, c, 2, (x * 66, y * 108, 4), (x * 76, y * 121, 42))
    elif kind == "tray":
        vessel(m, "272d32", [(178, 0), (190, 25)], gauge=5, base=4, power=0.28, aspect=0.73)
        for x, y, r in [(0, 0, 63), (-42, -34, 46), (41, 30, 39), (30, -24, 35)]:
            slab(m, "white", 4, r, 1, x=x, y=y)
        slab(m, "f7b93d", 4.6, 27, 1)
    elif kind == "bowl":
        vessel(m, c, [(51, 0), (65, 3), (92, 19), (106, 37)], gauge=4, base=6)
    elif kind == "watering":
        shell(m, "terracotta", [(3, 0), (10, 68), (14, 77)])
        shell(m, "d1dce7", [(13, 75), (15, 86), (41, 180), (44, 186), (43, 193), (30, 197)])
    elif kind == "lobes":
        wall = [(32, 0)]
        for i in range(4):
            wall.extend([(41, i * 58 + 5), (54, i * 58 + 27), (51, i * 58 + 41), (39, i * 58 + 57)])
        vessel(m, c, [*wall, (32, 238), (32, 259)], gauge=4)
    elif kind == "baking_tins":
        for x, shade in [(-114, "b6cbdb"), (114, "e8d98d")]:
            shell(m, shade, [(110, 0), (114, 4), (114, 65)], pos=(x, 0, 0), flutes=70, relief=0.01)
            slab(m, shade, 68, 116, 14, 3, x)
            rim(m, "steel", 67, 115, 1.3, x)
            slab(m, shade, 76, 12, 6, 2, x)
    elif kind == "shower_caddy":
        for z in (50, 290):
            for h in (0, 66, 81):
                box(c, 0, -58, z + h, 294, 4, 5)
                box(c, 0, 58, z + h, 294, 4, 5)
                for x in (-145, 145):
                    box(c, x, 0, z + h, 5, 118, 5)
            for j in range(-6, 7):
                rail(
                    m,
                    c,
                    2,
                    (j * 21, -58, z + 82),
                    (j * 21, -58, z),
                    (j * 21, 58, z),
                    (j * 21, 58, z + 82),
                )
        rail(m, c, 4, (-128, 58, 48), (-128, 58, 441), (128, 58, 441), (128, 58, 48))
        rail(
            m,
            c,
            4,
            (0, 58, 440),
            (0, 58, 499),
            (32, 58, 513),
            (32, 58, 562),
            (-18, 58, 562),
            (-18, 58, 534),
        )
        for x in (-80, 0, 80):
            rail(m, c, 4, (x, -58, 50), (x, -58, 4), (x, -80, 4), (x, -80, 20))
    elif kind == "cable_tray":
        box(c, 0, 0, 10, 380, 100, 8)
        for s in (-1, 1):
            box(c, 0, s * 50, 44, 380, 6, 81)
            box(c, s * 163, 50, 93, 23, 7, 143)
            box(c, s * 163, 20, 162, 25, 70, 8)
            cyl("steel", s * 163, 4, 132, 4, 64)
            cyl(c, s * 163, 4, 104, 12, 7)
    elif kind == "clips":
        box(c, 0, 0, 3, 76, 25, 6)
        for x in (-30, -10, 10, 30):
            rail(m, c, 3, (x - 7, 0, 5), (x - 7, 0, 23), (x + 7, 0, 23), (x + 7, 0, 13))
    elif kind == "level":
        box(c, 0, 0, 28, 232, 19, 56, 7)
        for x in (-90, 0, 90):
            cyl("steel", x, 0, 28, 18, 20, "y")
            cyl("424744", x, 0, 28, 16, 21, "y")
            rail(m, "bdd76a", 3.6, (x - 13, -11, 27), (x + 13, -11, 29))
    elif kind == "usb_disc":
        slab(m, c, 12, 38, 24)
        cyl("white", 0, 0, 23, 30, 4)
        for y in (-13, 0, 13):
            box("black", 0, y, 25, 16, 6, 1)
    elif kind == "wall_adapter":
        box(c, 0, 0, 16, 49, 54, 32, 12)
        box("daddd6", -24, 0, 16, 3, 46, 26, 1)
        for y in (-8, 8):
            box("black", -26, y, 16, 2, 4, 10, 0.9)
            box("steel", 33, y, 16, 20, 2, 8)
    elif kind == "charge_bowl":
        vessel(m, c, [(88, 0), (103, 9), (118, 26), (126, 43)], gauge=4, base=8)
        slab(m, c, 23, 32, 32)
        rim(m, "deddd9", 39, 26, 1)
    elif kind == "guard":
        box(c, 0, 0, 115, 959, 18, 100, 4)
        for x in (-401, 401):
            box("steel", x, -12, 55, 38, 9, 105)
            box("steel", x, 8, 8, 38, 54, 12)
            for z in (71, 94):
                cyl("iron", x, -17, z, 5, 3, "y")
    elif kind == "shelf_insert":
        box(c, 0, 0, 156, 321, 130, 7)
        for x in (-155, 155):
            box(c, x, 0, 7, 15, 130, 13)
            for y in (-57, 57):
                box(c, x, y, 81, 13, 14, 156)
    elif kind == "shoe_box":
        box(c, 0, 0, 80, 222, 343, 159, 7)
        box("e0ded5", 0, -171, 80, 201, 6, 134, 3)
        box(c, 0, -175, 132, 49, 8, 16)
    elif kind == "shoe_bag":
        slab(m, "cotton", 58, 233, 115, 35, aspect=0.55, power=0.37)
        rail(m, "df683c", 4, (-225, 0, 82), (-180, 0, 117), (180, 0, 117), (225, 0, 82))
    elif kind == "shoe_riser":
        box(c, 0, 0, 134, 273, 248, 12, 5)
        for s in (-1, 1):
            rail(
                m,
                c,
                9,
                (s * 129, -116, 131),
                (s * 129, -68, 14),
                (s * 129, 58, 14),
                (s * 129, 116, 131),
            )
        for i in range(-5, 6):
            box(c, 0, i * 19, 140, 268, 3, 2)
    elif kind == "cactus_stand":
        vessel(m, "powder", [(190, 0), (232, 333)], gauge=14, base=14)
        cyl("black", 0, 0, 309, 218, 26)
        cyl(c, 0, 0, 774, 49, 920)
        m.oval(c, 0, 0, 1232, 98, 98, 92)
        for i in range(6):
            s = (-1) ** i
            z = 493 + 112 * i
            rail(m, c, 31, (0, 0, z), (s * 142, 0, z), (s * 142, 0, z + 126))
            m.oval(c, s * 142, 0, z + 126, 62, 62, 62)
    elif kind == "mat":
        slab(m, c, 12, 252, 23, 6, aspect=0.72, power=0.23)
        for y in (-167, 167):
            m.oval(c, 0, y, 19, 482, 45, 37)
    elif kind == "paper":
        box(c, 0, 0, 8, 500, 126, 15)
        for x in (-242, 242):
            box(c, x, 0, 89, 16, 125, 178)
        box(c, 0, 36, 148, 485, 49, 57)
        box("enamel", 0, -58, 21, 478, 9, 17)
        cyl(c, 0, 0, 77, 11, 493, "x")
    elif kind == "monitor_light":
        cyl(c, 0, 0, 102, 8, 400, "x")
        box("opal", 0, -3, 96, 376, 9, 6)
        box(c, 0, 29, 89, 48, 58, 24, 8)
        box(c, 0, 52, 48, 48, 10, 85, 4)
        box("rubber", 0, 37, 6, 48, 40, 12)
    elif kind == "patio":
        box(c, 0, 0, 276, 730, 730, 36)
        for x, y in corners(673, 673):
            box(c, x, y, 132, 40, 40, 264)
    elif kind == "mist":
        slab(m, "black", 11, 34, 22, 5, aspect=0.63, power=0.48)
        cyl(c, -11, 0, 25, 16, 16)
        cyl("steel", -11, 0, 33, 13, 3)
        cyl("powder", -11, 0, 35, 9, 2)
    elif kind in ("washbasin", "double_bowl", "round_sink"):
        double = kind == "double_bowl"
        round_sink = kind == "round_sink"
        for x in [-252, 252] if double else [0]:
            r = 252 if double else 348
            vessel(
                m,
                c,
                [(r - 36, 0), (r - 14, 23), (r, 110)],
                base=16,
                gauge=18,
                power=1 if round_sink else 0.23,
                aspect=1 if round_sink else 0.69,
                pos=(x, 0, 0),
            )
            cyl("chrome", x, 0, 16, 27, 6)
        if not round_sink:
            box(c, 0, r * 0.7, 91, 1008 if double else 696, 97, 38)
            for x in [-252, 252] if double else [0]:
                cyl("iron", x, r * 0.7, 110, 14, 2)
    elif kind == "lidded":
        box("maple", 0, 0, 65, 171, 121, 130, 5)
        box(c, 0, 0, 134, 173, 123, 11, 3)
    elif kind == "timer":
        box(c, 0, 0, 84, 98, 30, 168, 14)
        for z, color in [(45, "df9274"), (124, "cae2e0")]:
            cyl("a9c7c4", 0, -13, z, 36, 9, "y")
            cyl(color, 0, -18, z, 32, 7, "y")
    elif kind == "wall_baskets":
        for z in (0, 275):
            vessel(
                m,
                c,
                [(67, z), (82, z + 32), (96, z + 163)],
                gauge=6,
                base=z + 10,
                flutes=31,
                relief=0.026,
            )
            rim(m, "maple", z + 160, 95, 6)
        rail(
            m,
            c,
            6,
            (0, 65, 4),
            (0, 92, 161),
            (0, 70, 287),
            (0, 95, 440),
            (0, 95, 561),
            (0, 67, 561),
            (0, 67, 512),
        )
    elif kind in ("hat", "coat", "hooks", "wall_shelf"):
        short = kind == "hooks"
        box(c, 0, 0, 60, 408, 11, 112, 3)
        if not short:
            box(c, 0, -87, 116, 408, 190, 14, 3)
        for i in range(3 if short else 4):
            x = (i - (1 if short else 1.5)) * 97
            rail(m, c if short else "iron", 6, (x, 0, 29), (x, -36, 8), (x, -44, 39))
        if kind == "hat":
            cyl("steel", 0, -135, 58, 7, 400, "x")
            for x in (-186, 186):
                box(c, x, -115, 81, 12, 85, 57)
    elif kind in ("support", "phone"):
        for x in (-120, 120):
            rail(m, c, 10, (x, -118, 48), (x, -118, 20), (x, 124, 130), (x, 124, 12), (x, -118, 12))
        for y, z in [(-118, 14), (119, 65)]:
            rail(m, c, 10, (-120, y, z), (120, y, z))
        if kind == "phone":
            m.ring("steel", 0, -140, 13, 33, 5, 29)
    elif kind == "wine_grid":
        for x in range(-110, 111, 44):
            box(c, x, 0, 14, 13, 237, 15)
        for y in (-93, 93):
            box(c, 0, y, 5, 261, 13, 10)
    elif kind == "wine_tower":
        for x, y in corners(150, 113):
            cyl(c, x, y, 225, 4, 450)
        for y in (-56, 56):
            box(c, 0, y, 447, 152, 7, 7)
            for z in (92, 199, 306, 413):
                rail(m, c, 4, (-75, y, z), (-42, y, z - 65), (42, y, z - 65), (75, y, z))
        for x in (-75, 75):
            box(c, x, 0, 4, 8, 119, 8)
    elif kind in ("wine_shelves", "ladder", "metal_shelves"):
        metal = kind == "metal_shelves"
        for x, y in corners(562, 312):
            cyl(c, x, y, 568, 10 if metal else 19, 1136)
        for z in [113, 673] if metal else [96, 386, 724, 1077]:
            box(c, 0, 0, z, 593, 334, 27)
        if metal:
            rail(m, c, 10, (-281, 156, 1110), (-164, 156, 1170), (164, 156, 1170), (281, 156, 1110))
        else:
            for x in (-281, 281):
                for z in (294, 946):
                    box(c, x, 0, z, 27, 321, 34)
    elif kind == "rattan":
        for z in (10, 186):
            box(c, 0, 0, z, 584, 192, 18)
        for x in (-287, 287):
            box(c, x, 0, 145, 19, 192, 290)
        for z in range(24, 290, 28):
            rail(m, "reed", 4, (-291, 87, z), (291, 87, z))
    elif kind == "mesh_shelf":
        for y in range(-91, 92, 13):
            m.tube(c, 2, (-300, y, 12), (-300, y, 175), (300, y, 175), (300, y, 340))
        for x in range(-298, 299, 15):
            rail(m, c, 2, (x, -97, 175), (x, 97, 175))
        for z in range(15, 340, 15):
            x = -300 if z < 175 else 300
            rail(m, c, 2, (x, -95, z), (x, 95, z))
    elif kind == "hourglass":
        shell(
            m,
            c,
            [
                (71, 0),
                (74, 5),
                (71, 33),
                (31, 62),
                (31, 70),
                (74, 96),
                (74, 112),
                (24, 112),
                (22, 66),
                (21, 53),
            ],
        )
    elif kind == "lantern":
        slab(m, c, 42, 25, 84, 6)
        cyl("steel", 0, 0, 89, 17, 15)
        shell(
            m,
            "glass",
            [
                (14, 96),
                (17, 99),
                (17, 119),
                (11, 126),
                (11, 177),
                (9, 177),
                (9, 126),
                (15, 119),
                (15, 99),
                (12, 96),
            ],
            closed=True,
        )
    elif kind == "twin_drum":
        shell(m, c, [(76, 0), (76, 96), (71, 107), (54, 114), (71, 122), (76, 128), (76, 229)])
    elif kind == "plate_rack":
        vessel(m, c, [(165, 0), (191, 151)], base=11, gauge=7, aspect=0.6, power=0.26)
        for x in (-90, -20, 50, 120):
            for y in (-48, 48):
                cyl(c, x, y, 35, 9, 57)
        box(c, -125, 0, 54, 8, 157, 96)
    elif kind == "wire_rack":
        for i in range(-4, 5):
            box(c, i * 90, 0, 8, 6, 299, 6)
        for y in (-142, 142):
            box(c, 0, y, 17, 819, 8, 17)
    elif kind == "battery":
        box(c, 0, 0, 13, 76, 44, 25, 11)
        for j in range(5):
            box("iron", -38, j * 3 - 6, 13, 2, 1.5, 7)
    elif kind == "filter":
        box(c, 0, 0, 17, 368, 292, 34)
        for x in range(-175, 176, 7):
            box("eceae2", x, 0, 34, 4, 281, 6)
    else:
        raise ValueError(kind)
