"""Hanging shades, flush fixtures and directional ceiling lights."""

from .housewares import board, rail, rim, shell, slab
from .parts import orbit


def build(m, key):
    k, w, b, s = "powder", "white", "brass", "steel"

    def cord(z, mat=k, x=0, y=0, top=None):
        top = top or z + 226
        m.cylinder(mat, x, y, (z + top) / 2, 3, top - z + 14)
        if key != "hogvind_cluster_pendant":
            shell(m, mat, [(20, top - 36), (47, top - 20), (52, top)], pos=(x, y, 0))

    if key in (
        "solklint_flush_lamp",
        "nosund_spiral_lamp",
        "trubbrufse_drum_lamp",
        "kattarp_framed_ceiling",
    ):
        mat, r, h = {
            "solklint_flush_lamp": (b, 139, 203),
            "nosund_spiral_lamp": ("ash", 216, 127),
            "trubbrufse_drum_lamp": ("reed", 228, 152),
            "kattarp_framed_ceiling": (k, 165, 127),
        }[key]
        slab(m, mat, h - 17, r * 0.56, 34, 6)
        if key == "solklint_flush_lamp":
            shell(
                m,
                "glass",
                [
                    (58, 0),
                    (100, 12),
                    (129, 32),
                    (135, 60),
                    (132, 90),
                    (106, 134),
                    (76, 147),
                    (52, 150),
                ],
                flutes=54,
                relief=0.023,
            )
            slab(m, b, 175, 71, 63, 7)
            return
        slab(m, "opal", h * 0.42, r - 13, h * 0.84, 13)
        if key == "nosund_spiral_lamp":
            for i in range(3):
                m.ring(mat, 0, 0, 25 + 34 * i, r - 29 + i * 14, 43, r - 35 + i * 14, sides=84)
            for x, y in orbit(6, r - 16):
                m.cylinder(mat, x, y, 60, 18, 101)
        elif key == "trubbrufse_drum_lamp":
            for x, y in orbit(70, r - 5):
                rail(m, mat, 4, (x, y, 4), (x, y, h - 14))
            for z in (6, h - 17):
                m.ring(mat, 0, 0, z, r, 9, r - 20, sides=80)
        else:
            for x, y in orbit(6, r - 10):
                m.cylinder(k, x, y, 53, 4, 93)
            for z in (9, 98):
                m.ring(k, 0, 0, z, r, 14, r - 21, sides=80)
    elif key == "kranbalk_globe_ceiling":
        slab(m, "bisque", 350, 74, 62)
        for a in [-1, 1]:
            z = 118 + 47 * a
            m.cylinder(b, 0, 0, (z + 340) / 2, 8, 340 - z)
            m.cylinder("bisque", a * 67, 0, z, 26, 187, "x")
            m.oval("opal", a * 178, 0, z, 127, 127, 127)
    elif key in ("barometer_brass_track", "skurup_triple_spot"):
        gold = key == "barometer_brass_track"
        mat, L, count = (b, 1210, 5) if gold else (k, 956, 3)
        slab(m, mat, 188, 69, 34)
        board(m, mat, 0, 0, 171, L, 23, 22, 5)
        for i in range(count):
            x = (i / (count - 1) - 0.5) * (L - 99)
            m.cylinder(mat, x, 0, 140, 8, 60)
            m.cylinder(s, x, 0, 112, 18, 40, "y")
            axis = ((i % 3 - 1) * 0.48, -0.38, -1)
            shell(
                m,
                mat,
                [(14, 0), (24, 12), (41, 72), (42, 89), (39, 89), (35, 62), (19, 19)],
                axis=axis,
                pos=(x, 0, 112),
            )
            rail(m, mat, 12, (x, 0, 112), (x + axis[0] * 46, -17, 66))
            m.oval("opal", x + axis[0] * 56, -21, 56, 57, 57, 57)
    elif key == "varptross_linear_pendant":
        for z in (6, 173):
            shell(
                m,
                "oak",
                [(390, z - 5), (390, z + 5), (378, z + 5), (378, z - 5)],
                closed=True,
                aspect=0.195,
                power=0.34,
            )
        for x in (-311, 311):
            m.cylinder(s, x, 0, 292, 2, 252)
        for a in (-1, 1):
            for i in range(-26, 27):
                x = 14 * i
                y = 75 * (1 - (abs(x) / 386) ** (2 / 0.34)) ** 0.17
                board(m, "reed", x, a * y, 89, 8, 7, 171)
        board(m, "ash", 0, 0, 170, 773, 34, 14)
        for x in (-256, 0, 256):
            m.cylinder(b, x, 0, 140, 23, 59)
            m.oval("opal", x, 0, 96, 70, 70, 75)
    elif key == "hogvind_cluster_pendant":
        slab(m, s, 690, 132, 42)
        for j, (x, y) in enumerate(orbit(3, 116)):
            z = j * 99
            shell(
                m,
                "smoke",
                [
                    (72, 0),
                    (88, 14),
                    (90, 86),
                    (75, 131),
                    (41, 148),
                    (20, 149),
                    (20, 145),
                    (43, 140),
                    (82, 98),
                    (84, 12),
                    (67, 0),
                ],
                closed=True,
                pos=(x, y, z),
            )
            m.cylinder(s, x, y, z + 126, 25, 76)
            m.oval("opal", x, y, z + 71, 80, 80, 82)
            cord(z + 154, s, x, y, 684)
    else:
        # Each section runs from the open hem to the socket.
        mat, wire, flutes, section = {
            "gullsudare_paper_orb": (
                "cotton",
                w,
                0,
                [
                    (99, 0),
                    (195, 32),
                    (273, 95),
                    (335, 184),
                    (355, 276),
                    (330, 380),
                    (257, 460),
                    (160, 520),
                    (53, 536),
                ],
            ),
            "sinnerlig_cane_pendant": (
                "reed",
                k,
                44,
                [
                    (182, 0),
                    (182, 111),
                    (237, 112),
                    (252, 150),
                    (252, 342),
                    (235, 376),
                    (182, 377),
                    (182, 498),
                    (33, 499),
                ],
            ),
            "stockholm_2025_pleat_pendant": (
                "flax",
                w,
                18,
                [(238, 0), (238, 240), (109, 258), (93, 310), (36, 323)],
            ),
            "mudderverk_dome_pendant": (
                "ceramic",
                b,
                0,
                [(139, 0), (139, 11), (125, 160), (99, 196), (51, 222), (20, 225)],
            ),
            "rodflik_bell_pendant": (
                "6f877f",
                "637671",
                0,
                [(139, 0), (139, 22), (135, 122), (119, 169), (77, 221), (34, 237), (34, 279)],
            ),
            "narrkolv_basket_pendant": (
                "wood",
                k,
                42,
                [(272, 0), (265, 46), (222, 87), (151, 107), (36, 119)],
            ),
            "skurup_enamel_pendant": (
                "blackmetal",
                k,
                0,
                [(190, 0), (187, 25), (163, 88), (119, 134), (67, 161), (54, 239), (31, 243)],
            ),
            "misterhult_lattice_pendant": (
                "reed",
                w,
                32,
                [(165, 0), (219, 81), (221, 171), (183, 233), (85, 320), (61, 336), (59, 381)],
            ),
            "dykarklocka_stepped_pendant": (
                "ash",
                w,
                0,
                [
                    (72, 0),
                    (105, 39),
                    (83, 40),
                    (152, 85),
                    (131, 87),
                    (184, 119),
                    (165, 122),
                    (202, 159),
                    (183, 164),
                    (157, 218),
                    (122, 222),
                    (96, 271),
                    (70, 279),
                    (60, 315),
                ],
            ),
            "solklint_ribbed_pendant": (
                "glass",
                b,
                36,
                [(91, 0), (110, 46), (110, 186), (92, 207), (26, 219)],
            ),
            "ranarp_brass_pendant": (
                "powder",
                b,
                0,
                [(190, 0), (189, 23), (158, 64), (59, 104), (43, 158), (25, 161)],
            ),
            "risbyn_rice_pendant": (
                "cotton",
                w,
                0,
                [
                    (148, 0),
                    (245, 42),
                    (279, 129),
                    (267, 208),
                    (222, 266),
                    (94, 328),
                    (50, 382),
                    (49, 424),
                ],
            ),
            "bunkeflo_collar_pendant": (
                "opal",
                "ash",
                0,
                [(110, 0), (164, 24), (177, 65), (174, 137), (155, 166), (92, 194), (43, 197)],
            ),
            "melodi_cone_lamp": (
                "opal",
                w,
                0,
                [(139, 0), (133, 25), (89, 94), (52, 164), (36, 225), (32, 244)],
            ),
            "zebrasav_cone_pendant": ("cotton", w, 36, [(223, 0), (29, 202), (13, 208)]),
            "blasverk_twin_pendant": (
                "opal",
                "bisque",
                0,
                [(86, 0), (144, 19), (179, 48), (190, 88), (177, 128), (119, 157), (24, 161)],
            ),
        }[key]
        z = section[-1][1]
        shell(
            m,
            mat,
            section + [(r - 3, h) for r, h in reversed(section)],
            closed=True,
            flutes=flutes,
            relief=0.034 if flutes else 0,
        )
        if key in ("gullsudare_paper_orb", "risbyn_rice_pendant"):
            for (r1, z1), (r2, z2) in zip(section[:-1], section[1:], strict=True):
                for j in range(5):
                    rim(m, mat, z1 + (z2 - z1) * j / 5, r1 + (r2 - r1) * j / 5, 2.1)
        if key in (
            "sinnerlig_cane_pendant",
            "narrkolv_basket_pendant",
            "misterhult_lattice_pendant",
        ):
            for r, h in section[:-1]:
                rim(m, "oak", h, r, 3)
        if key == "blasverk_twin_pendant":
            slab(m, "bisque", 94, 190, 14, 5)
        height = (
            138
            if key == "mudderverk_dome_pendant"
            else 79
            if key == "bunkeflo_collar_pendant"
            else 31
        )
        slab(m, wire, z + height / 2 - 6, section[-1][0] + 5, height, 4)
        m.cylinder(wire, 0, 0, z * 0.81, 19, z * 0.41)
        m.oval("opal", 0, 0, z * 0.54, 82, 82, min(z * 0.42, 120))
        cord(z + height - 9, wire)
