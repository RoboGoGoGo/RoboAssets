"""Coffee tables, consoles, dining surfaces and bedside storage."""

from math import pi, sin

from .housewares import board, corners, rail, rim, shell, slab
from .parts import orbit


def build(m, key):
    k, w, brown, oak = "powder", "white", "espresso", "ash"

    def plank(mat, x, y, z, W, D, H):
        board(m, mat, x, y, z, W, D, H, 3)

    def frame(mat, W, D, H, r=21):
        for x, y in corners(W, D):
            plank(mat, x, y, H / 2, r, r, H)

    def crossed(mat, x, y, z, r):
        for a in (-1, 1):
            rail(m, mat, r, (-x, -y * a, z), (x, y * a, z))

    if key == "lack_coffee_table":
        frame(brown, 842, 493, 410, 51)
        plank(brown, 0, 0, 430, 900, 550, 43)
        plank(brown, 0, 0, 146, 803, 493, 21)
        for x, y in corners(391 * 2, 442):
            m.cylinder(k, x, y, 128, 7, 19)
    elif key in ("ugglerum_table", "ortrask_oval_table", "valnas_cross_table"):
        W, D, h, p = {
            "ugglerum_table": (1300, 650, 429, 0.65),
            "ortrask_oval_table": (1100, 680, 349, 1),
            "valnas_cross_table": (1180, 720, 498, 1),
        }[key]
        wood = oak if key == "valnas_cross_table" else "walnut"
        slab(m, wood, h - 17, W / 2, 34, 8, aspect=D / W, power=p)
        x, y = W * 0.305, D * 0.315
        for i, j in corners(2 * x, 2 * y):
            shell(
                m,
                wood,
                [(24 if key == "ortrask_oval_table" else 14, 0), (32, h - 32)],
                pos=(i, j, 0),
            )
        if key == "valnas_cross_table":
            crossed(wood, x, y, 121, 18)
            plank(wood, 0, 0, 274, 32, 32, 312)
        else:
            for sign in (-1, 1):
                plank(wood, 0, sign * y, h - 55, 2 * x, 20, 51)
    elif key == "tranered_tray_table":
        for a in (-1, 1):
            plank(brown, a * 229, 0, 149, 47, 737, 298)
            plank(brown, 0, a * 438, 349, 900, 24, 122)
            plank(brown, a * 438, 0, 349, 24, 850, 122)
        plank(brown, 0, 0, 314, 882, 869, 50)
    elif key == "stockholm_glass_table":
        slab(m, "glass", 354, 470, 16, 3)
        m.ring(oak, 0, 0, 349, 486, 64, 461, sides=112)
        for x, y in orbit(4, 437, 0.785):
            rail(m, oak, 28, (x, y, 0), (x, y, 239), (x * 0.88, y * 0.88, 315), (0, 0, 315))
            m.cylinder(k, x, y, 320, 23, 54)
        m.cylinder(oak, 0, 0, 292, 78, 56)
    elif key in ("gladom_tray_table", "torsjo_glass_table"):
        gold = key == "torsjo_glass_table"
        mat = "gold" if gold else k
        h = 549 if gold else 524
        for x, y in orbit(4, 218, 0.785):
            rail(m, mat, 7, (x, y, 3), (x, y, h - 16))
            m.cylinder(mat, x, y, 6, 10, 12)
        crossed(mat, 154, 154, 73, 6)
        slab(m, "glass" if gold else mat, h - 35, 220, 9)
        m.ring(mat, 0, 0, h - 22, 225, 44, 220, sides=96)
        rim(m, mat, h, 223, 3)
    elif key == "jattesta_coffee_table":
        frame(w, 772, 772, 412, 26)
        for z in (72, 395):
            plank(oak, 0, 0, z, 765, 765, 27)
        plank(oak, 0, 0, 234, 26, 738, 303)
        plank(oak, 181, 0, 234, 370, 27, 303)
        for a in (-1, 1):
            plank(w, 0, 386 * a, 390, 771, 22, 28)
    elif key in ("holmerud_side_table", "lack_console"):
        long = key == "lack_console"
        W, D, H = (1400, 391, 651) if long else (800, 311, 521)
        mat = "pine" if long else oak
        plank(mat, 0, 0, H - 19, W, D, 38)
        for a in (-1, 1):
            plank(mat, a * (W / 2 - 19), 0, (H - 38) / 2, 38, D, H - 38)
        plank(mat, 0, 0, H - 217, W - 70, D, 31)
        if not long:
            plank(mat, 121, 0, H - 124, 39, D, 177)
            plank(mat, -178, 0, 148, 29, D, 296)
    elif key == "valnas_round_table":
        for z in (63, 533):
            slab(m, oak, z, 265, 31, 8)
            rim(m, oak, z + 12, 261, 4)
        for x, y in orbit(4, 222, 0.785):
            m.cylinder(oak, x, y, 260, 23, 520)
            m.cylinder("walnut", x, y, 485, 27, 8)
    elif key == "baggboda_side_table":
        for z in (23, 456):
            plank(w, 0, 0, z, 678, 472, 28)
        for y in (-241, 241):
            rail(
                m,
                "steel",
                10,
                (-279, y, 9),
                (-351, y, 9),
                (-351, y, 456),
                (-294, y, 456),
                (294, y, 456),
                (351, y, 456),
                (351, y, 9),
                (279, y, 9),
                (-283, y, 9),
            )
    elif key in (
        "fagelfjallet_nightstand",
        "gullaberg_nightstand",
        "hauga_bedside_chest",
        "storemolla_nightstand",
        "grafjallet_nightstand",
        "nordkisa_nightstand",
    ):
        nightstand(m, key)
    elif key == "skogsta_trestle_table":
        for j in range(5):
            plank("wood" if j % 2 else "oak", 0, (j - 2) * 200, 719, 2350, 198, 42)
        for a in (-1, 1):
            for b in (-1, 1):
                rail(m, k, 42, (a * 881, b * 420, 0), (a * 776, b * 389, 703))
                rail(m, k, 23, (a * 822, b * 410, 301), (0, b * 379, 696))
            plank(k, 0, a * 408, 271, 1636, 43, 55)
            plank(k, a * 781, 0, 645, 71, 897, 111)
    elif key == "morbylanga_dining_table":
        plank("walnut", 0, 0, 715, 2200, 1000, 50)
        for x in (-860, 860):
            for y in (-433, 433):
                plank(brown, x, y, 345, 74, 74, 690)
            for z in (36, 654):
                plank(brown, x, 0, z, 73, 868, 72)
    elif key == "skansnas_round_table":
        slab(m, "walnut", 730, 574, 38, 7)
        m.ring("walnut", 0, 0, 685, 506, 56, 478, sides=96)
        for x, y in orbit(4, 471, 0.785):
            m.tube("walnut", [26, 39], (x, y, 0), (x, y, 699), sides=24)
        plank(brown, 0, 0, 748, 1146, 2, 3)
    elif key == "nordviken_drop_leaf":
        frame(k, 661, 642, 710, 68)
        for a in (-1, 1):
            plank(k, a * 324, 0, 651, 52, 633, 119)
            plank(k, 0, a * 320, 651, 671, 51, 119)
        plank(k, 0, 0, 729, 740, 740, 40)
        plank(k, 392, 0, 572, 37, 740, 302)
        for y in (-201, 201):
            m.cylinder("steel", 374, y, 719, 10, 71, "y")
    elif key == "tanebro_side_table":
        mat = "e89baf"
        slab(m, mat, 592, 230, 27, 9)
        m.cylinder(mat, 0, 0, 513, 23, 141)
        for x, y in orbit(4, 198, 0.785):
            rail(m, mat, 8, (x, y, 0), (x, y, 202), (0, 0, 348), (0, 0, 573))
    else:
        slab(m, k, 393, 262, 19, 6, aspect=0.85)
        shell(
            m,
            k,
            [(246, 397), (266, 390), (266, 410), (259, 410), (255, 397)],
            closed=True,
            aspect=0.85,
        )
        for x, y in orbit(30, 1):
            rail(
                m,
                "reed",
                6,
                (222 * x, 188 * y, 10),
                (291 * x, 248 * y, 146),
                (285 * x, 238 * y, 304),
                (249 * x, 212 * y, 398),
            )
        for z in range(14, 399, 29):
            r = 229 + 54 * sin(z / 410 * pi) + 4 * (z / 400) ** 4
            m.loop("oak", 0, 0, z, 2 * r, 1.7 * r, 5, n=60)


def nightstand(m, key):
    w = "white"
    mat, W, D, H, base, drawers, top = {
        "fagelfjallet_nightstand": ("344555", 520, 460, 660, 63, 1, 494),
        "gullaberg_nightstand": (w, 530, 430, 689, 391, 1, 641),
        "hauga_bedside_chest": (w, 499, 460, 680, 41, 2, 482),
        "storemolla_nightstand": ("bcaf9c", 498, 498, 721, 201, 2, 674),
        "grafjallet_nightstand": ("powder", 451, 359, 591, 112, 1, 356),
        "nordkisa_nightstand": ("ash", 400, 400, 670, 265, 1, 486),
    }[key]
    for x, y in corners(W - 43, D - 44):
        board(m, mat, x, y, H / 2 - 12, 31, 32, H - 24)
    for z in [base, H - 14]:
        board(m, mat, 0, 0, z, W, D, 27, 3)
    if key in ("gullaberg_nightstand", "nordkisa_nightstand"):
        board(m, mat, 0, 0, 131, W - 36, D - 28, 21)
    if key in ("fagelfjallet_nightstand", "hauga_bedside_chest", "storemolla_nightstand"):
        board(m, mat, 0, D / 2 - 11, H / 2, W - 28, 18, H - 25)
        for a in (-1, 1):
            board(m, mat, a * (W - 27) / 2, 0, H / 2, 22, D - 26, H - 33)
    if top < H - 90:
        board(m, mat, 0, 0, top, W - 32, D - 32, 24)
    step = (top - base) / drawers
    for j in range(drawers):
        z = base + (j + 0.5) * step
        board(m, mat, 0, -D / 2 + 9, z, W - 64, 24, step - 15, 3)
        board(m, mat, 0, 0, z, W - 71, D - 47, step - 21, 4)
        x = -W * 0.31 if key == "fagelfjallet_nightstand" else 0
        handle = (
            z if key not in ("grafjallet_nightstand", "nordkisa_nightstand") else z + step * 0.33
        )
        m.cylinder("steel", x, -D / 2 - 13, handle, 7, 21, "y")
        m.oval(
            "blackmetal" if key != "gullaberg_nightstand" else w, x, -D / 2 - 23, handle, 29, 24, 29
        )
