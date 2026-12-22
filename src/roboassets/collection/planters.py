"""Thrown pottery, woven cachepots and gardening equipment."""

from math import cos, pi, sin

import numpy as np

from .forms import _join, _strip
from .housewares import board, cane, corners, rail, rim, shell, slab, vessel
from .parts import orbit


def _u_bend():
    path = [(-43, z, -pi / 2) for z in (121, 113, 85)]
    path.extend((43 * sin(t), 70 - 43 * cos(t), t) for t in np.linspace(-pi / 2, pi / 2, 33))
    path.extend((43, z, pi / 2) for z in (80, 91))
    a = np.arange(80) * pi / 40
    rings = []
    for radius, route in [(27 + np.cos(16 * a), path), (22, np.asarray(path)[::-1])]:
        for x, z, angle in route:
            rings.append(
                np.c_[
                    x + radius * np.cos(a) * sin(angle),
                    radius * np.sin(a),
                    z - radius * np.cos(a) * cos(angle),
                ]
            )
    return _join([_strip(rings + [rings[0]])])


def build(m, key):
    c, g, d = "ceramic", "glass", "powder"
    if key == "raffelbjork_u_vase":
        m.sculpt(g, _u_bend)
        for x, z in [(-43, 121), (43, 91)]:
            rim(m, g, z, 24.7, 2.4, x)
    elif key in ("askholmen_flower_box", "sjoelefant_window_box"):
        stand = key == "askholmen_flower_box"
        W, D, h = (610, 380, 380) if stand else (559, 178, 178)
        low = 103 if stand else 9
        mat = "oak" if stand else "wood"
        board(m, mat, 0, 0, low, W - 27, D - 26, 21)
        for x, y in corners(W - 39, D - 39):
            board(m, mat, x, y, h / 2, 38, 38, h, 5)
        for a in (-1, 1):
            if stand:
                for count, width, b in [(12, W, True), (7, D, False)]:
                    for j in range(count):
                        pos = (j - (count - 1) / 2) * width / count
                        board(
                            m,
                            mat,
                            pos if b else a * (W - 15) / 2,
                            a * (D - 15) / 2 if b else pos,
                            235,
                            39 if b else 16,
                            16 if b else 39,
                            287,
                        )
            else:
                for j in range(4):
                    board(m, mat, 0, a * 82, 25 + 42 * j, W, 16, 38)
                    board(m, mat, 270 * a, 0, 25 + 42 * j, 16, D - 24, 38)
                rail(m, d, 8, (a * 182, -99, 16), (a * 182, -99, 205), (a * 182, -25, 196))
    elif key in ("vattenkrasse_can", "doftrips_can", "korkgran_sprinkler_can"):
        watering(m, key)
    elif key == "olivblad_plant_stand":
        for z in (76, 524):
            vessel(
                m,
                d,
                [(265, 0), (274, 5), (275, 34)],
                base=3,
                gauge=2,
                power=0.49,
                aspect=0.45,
                pos=(0, 0, z),
            )
        for x, y in corners(411, 175):
            rail(m, d, 8, (x, y, 0), (x, y, 540))
    elif key == "daksjus_plant_stand":
        for j in range(-4, 5):
            board(m, "ash", j * 32, 0, 201, 29, 2 * (149**2 - (32 * j) ** 2) ** 0.5, 17, 4)
        rim(m, "ash", 199, 146, 10)
        for x, y in orbit(4, 155, 0.76):
            slab(m, "ash", 139, 15, 278, 5, x, y)
    elif key == "fridfull_woven_pot":
        cane(m, "reed", 0, 0, 3, 141, 141, 119, 11, True)
        rim(m, "ash", 123, 71, 4)
    else:
        mat, wall, n, depth, twist = {
            "stilren_ribbed_vase": (
                c,
                [(26, 0), (30, 4), (31, 12), (31, 95), (30, 106), (26, 116), (19, 121)],
                22,
                0.036,
                0,
            ),
            "konstfull_vase": (
                "tea",
                [(68, 0), (83, 7), (88, 18), (89, 120), (86, 129), (79, 134), (56, 137), (54, 159)],
                0,
                0,
                0,
            ),
            "pomp_vase": (
                g,
                [(42, 0), (50, 7), (53, 18), (64, 143), (69, 168), (76, 178)],
                0,
                0,
                0,
            ),
            "berakna_vase": (
                g,
                [(51, 0), (69, 7), (74, 18), (76, 57), (72, 112), (60, 178)],
                0,
                0,
                0,
            ),
            "pelarbjork_bulb_vase": (
                c,
                [(51, 0), (63, 7), (72, 39), (74, 71), (71, 88), (59, 110), (34, 123), (31, 140)],
                23,
                0.034,
                0,
            ),
            "blodbjork_vase": (
                "bisque",
                [(80, 0), (88, 8), (89, 98), (86, 115), (79, 125), (54, 138), (48, 148), (47, 159)],
                0,
                0,
                0,
            ),
            "kornsparv_swirl_vase": (
                "moss",
                [(28, 0), (40, 8), (48, 33), (49, 59), (46, 75), (38, 91), (19, 112), (17, 121)],
                10,
                0.068,
                0.013,
            ),
            "kapkastanj_bottle_vase": (
                c,
                [(49, 0), (59, 10), (57, 113), (54, 156), (48, 184), (33, 202), (32, 229)],
                36,
                0.017,
                0,
            ),
            "honungspalm_pot": ("moss", [(85, 0), (93, 11), (106, 182), (105, 210)], 48, 0.025, 0),
            "sandkorsbar_pot": (
                "bisque",
                [(103, 0), (106, 21), (122, 25), (135, 38), (139, 241)],
                0,
                0,
                0,
            ),
            "hasselbukett_pot": (
                "umber",
                [
                    (54, 0),
                    (67, 4),
                    (73, 19),
                    (72, 33),
                    (66, 41),
                    (74, 48),
                    (76, 62),
                    (74, 77),
                    (67, 85),
                    (74, 97),
                    (75, 109),
                    (70, 122),
                    (64, 127),
                ],
                0,
                0,
                0,
            ),
            "fjarilsbuske_pot": ("azure", [(39, 0), (43, 7), (54, 102)], 0, 0, 0),
            "gradvis_cachepot": ("c1c6c9", [(52, 0), (69, 12), (77, 37), (78, 152)], 52, 0.012, 0),
            "sammetssyren_pot": (
                "celadon",
                [(55, 0), (58, 30), (71, 40), (76, 53), (75, 127)],
                0,
                0,
                0,
            ),
            "muskotblomma_planter": (
                "terracotta",
                [(49, 8), (73, 106), (79, 111), (79, 119), (76, 127)],
                0,
                0,
                0,
            ),
            "mabarsbuske_pot": (
                "7d7063",
                [
                    (180, 0),
                    (197, 8),
                    (215, 158),
                    (240, 177),
                    (251, 195),
                    (250, 222),
                    (235, 241),
                    (209, 248),
                ],
                0,
                0,
                0,
            ),
        }[key]
        thickness = 3 if mat in (g, "tea") else 5 if wall[-1][1] < 170 else 8
        vessel(
            m,
            mat,
            wall,
            base=19 if key == "muskotblomma_planter" else thickness + 3,
            gauge=thickness,
            flutes=n,
            relief=depth,
            twist=twist,
        )
        if key == "muskotblomma_planter":
            vessel(m, mat, [(65, 0), (77, 5), (79, 22)], base=8, gauge=6)
        else:
            rim(m, mat, 1, wall[0][0] - 3, 2.1)
        if key in (
            "konstfull_vase",
            "kapkastanj_bottle_vase",
            "fjarilsbuske_pot",
            "honungspalm_pot",
            "hasselbukett_pot",
        ):
            r, z = wall[-1]
            rim(
                m,
                "b9976c"
                if key in ("fjarilsbuske_pot", "honungspalm_pot", "hasselbukett_pot")
                else mat,
                z - 1,
                r - 2,
                2.2,
            )


def watering(m, key):
    mat, r, h = {
        "vattenkrasse_can": ("f1e8cd", 73, 137),
        "doftrips_can": ("c73423", 76, 222),
        "korkgran_sprinkler_can": ("steel", 78, 116),
    }[key]
    vessel(
        m,
        mat,
        [(r - 5, 0), (r, 5), (r, 55), (r * 0.65, h - 19), (r * 0.5, h)]
        if key == "vattenkrasse_can"
        else [(r - 4, 0), (r, 6), (30 if key == "doftrips_can" else r, h)],
    )
    if key == "korkgran_sprinkler_can":
        rail(m, mat, 4, (0, -71, 81), (0, -82, 191), (0, 76, 191), (0, 72, 78))
        rail(m, "ash", 8, (0, -34, 190), (0, 34, 190))
        shell(
            m,
            mat,
            [(17, 0), (11, 100), (26, 120), (28, 127), (24, 127), (8, 99), (14, 0)],
            pos=(-61, 0, 31),
            axis=(-0.73, 0, 1),
            closed=True,
        )
        rim(m, mat, h, 78, 3)
        for z in (8, 94):
            rim(m, mat, z, 78, 1.5)
        rail(m, mat, 9, (72, 0, 102), (121, 0, 112), (122, 0, 41), (69, 0, 23))
    else:
        rail(
            m,
            mat,
            6,
            (-61, 0, 29),
            (-105, 0, 44),
            (-145, 0, h * 0.77),
            (-173, 0, h * 0.86),
            (-200, 0, h * 0.88),
        )
        if key == "vattenkrasse_can":
            rail(m, "gold", 5, (20, 0, 123), (16, 0, 161), (122, 0, 161), (122, 0, 21), (67, 0, 20))
        else:
            rail(m, mat, 7, (43, 0, 153), (129, 0, 166), (123, 0, 82), (59, 0, 47))
