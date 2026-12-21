"""Loose household goods. Design measurements below are millimetres, masses are kg."""

from .finishes import BRASS, INK, IVORY, OAK, RAIL, RED, STEEL, STONE, TEAL
from .model import Asset, Finish, Part, Site

# Each free object has one enclosing collision shape. Visual contours, latches,
# buttons and labels do not add contacts to the solver.
GOODS = {
    "egg": ((22, 58), 0.058),
    "bowl": ((88, 72), 0.31),
    "vase": ((62, 205), 0.63),
    "planter": ((85, 142), 0.78),
    "carafe": ((53, 261), 0.47),
    "thermos": ((40, 246), 0.42),
    "mill": ((34, 203), 0.24),
    "soap": ((42, 191), 0.36),
    "tumbler": ((46, 144), 0.28),
    "lunchbox": ((186, 128, 78), 0.32),
    "keyboard": ((365, 146, 22), 0.64),
    "mouse": ((66, 110, 39), 0.092),
    "book": ((146, 208, 27), 0.44),
    "remote": ((46, 166, 21), 0.105),
    "phone": ((74, 152, 10), 0.18),
    "sponge": ((106, 70, 36), 0.026),
    "parcel": ((211, 153, 102), 0.58),
    "cutting_board": ((316, 204, 19), 0.59),
}


def _metres(values):
    return tuple(x / 1000 for x in values)


def keycaps(z, y, scale, link):
    """Low-profile keycaps shared by the anchored and movable keyboards, in metres."""
    keys = []
    for row in range(4):
        for col in range(12):
            center = ((col - 5.5) * 0.023 * scale, y + (0.042 - 0.021 * row) * scale, z)
            keys.append(
                Part(
                    f"key_{row}_{col}",
                    center,
                    (0.020 * scale, 0.018 * scale, 0.003),
                    INK,
                    link,
                    collision=False,
                    bevel=0.001,
                )
            )
    keys.append(
        Part(
            "space",
            (0, y - 0.042 * scale, z),
            (0.134 * scale, 0.018 * scale, 0.003),
            INK,
            link,
            collision=False,
            bevel=0.001,
        )
    )
    return keys


def household(kind, finish):
    size, mass = GOODS[kind]
    parts = [
        Part("envelope", (0, 0, size[-1] / 2000), _metres(size), INK, "body", mass, visible=False)
    ]

    def detail(name, center, dims, material, bevel=0):
        parts.append(
            Part(
                name,
                _metres(center),
                _metres(dims),
                material,
                "body",
                bevel=bevel / 1000,
                collision=False,
            )
        )

    def band(name, radius, low, high, material, bevel=0.4):
        detail(name, (0, 0, (low + high) / 2), (radius, high - low), material, bevel)

    def turn(name, material, *points):
        parts.append(Part.revolved(name, [_metres(row) for row in points], material, "body"))

    if kind == "egg":
        # Loose, upright egg. The rigid contact envelope does not model shell fracture.
        turn(
            "shell",
            Finish((244, 213, 171), 0.55),
            (0, 0),
            (5, 0),
            (10, 1.7),
            (15, 5.4),
            (19, 11),
            (21.4, 18),
            (22, 24),
            (21.6, 29),
            (20.3, 35),
            (18, 42),
            (15, 48),
            (11, 53),
            (7, 56.3),
            (3, 57.7),
            (0, 58),
        )
        return Asset(
            kind,
            parts,
            sites=(
                Site("left_side", "shell", ("grasp",), (-1, 0, -5 / 29)),
                Site("right_side", "shell", ("grasp",), (1, 0, -5 / 29)),
            ),
        )
    if kind == "bowl":
        turn(
            "glaze",
            finish,
            (0, 0),
            (40, 0),
            (43, 2),
            (44, 6),
            (55, 10),
            (66, 18),
            (76, 30),
            (83, 44),
            (87, 59),
            (88, 70),
            (86, 72),
            (83, 71),
            (82, 60),
            (78, 46),
            (71, 33),
            (62, 22),
            (52, 16),
            (39, 12),
            (0, 12),
        )
        band("foot", 44, 3, 6, IVORY)
    elif kind == "vase":
        turn(
            "porcelain",
            finish,
            (0, 0),
            (38, 0),
            (42, 3),
            (52, 19),
            (59, 42),
            (62, 65),
            (61, 86),
            (56, 104),
            (47, 123),
            (33, 142),
            (24, 158),
            (21, 173),
            (21, 191),
            (26, 201),
            (26, 204),
            (24, 205),
            (21, 205),
            (17, 192),
            (17, 173),
            (20, 156),
            (31, 137),
            (43, 120),
            (52, 101),
            (57, 83),
            (57, 63),
            (54, 42),
            (47, 22),
            (36, 7),
            (0, 7),
        )
        band("base", 42, 1, 3, BRASS)
    elif kind == "planter":
        turn(
            "pot",
            finish,
            (0, 0),
            (56, 0),
            (59, 3),
            (78, 112),
            (83, 112),
            (85, 115),
            (85, 139),
            (83, 142),
            (75, 142),
            (73, 139),
            (73, 114),
            (54, 9),
            (0, 9),
        )
        band("soil", 69, 108, 115, Finish((72, 48, 31), 0.96))
    elif kind == "carafe":
        turn(
            "ceramic",
            finish,
            (0, 0),
            (44, 0),
            (49, 3),
            (53, 13),
            (53, 145),
            (51, 158),
            (45, 170),
            (31, 187),
            (25, 197),
            (24, 210),
            (24, 232),
            (28, 240),
            (28, 244),
            (0, 244),
        )
        band("collar", 25, 207, 217, BRASS)
        band("stopper", 22, 244, 261, OAK, 2)
    elif kind == "thermos":
        turn(
            "insulation",
            finish,
            (0, 3),
            (36, 3),
            (40, 9),
            (40, 179),
            (39, 185),
            (36, 191),
            (31, 195),
            (31, 204),
            (0, 204),
        )
        band("boot", 39, 0, 8, INK, 2)
        band("neck", 34, 198, 205, STEEL)
        band("seal", 32, 205, 208, INK)
        band("cap", 37, 208, 246, STEEL, 3)
        band("grip", 38, 215, 231, finish, 1)
    elif kind == "mill":
        turn(
            "shaft",
            finish,
            (0, 0),
            (30, 0),
            (34, 5),
            (34, 12),
            (28, 19),
            (32, 25),
            (32, 29),
            (28, 35),
            (22, 47),
            (18, 69),
            (18, 93),
            (20, 112),
            (26, 131),
            (31, 137),
            (31, 143),
            (27, 148),
            (0, 148),
        )
        band("ring", 29, 148, 152, BRASS)
        turn(
            "head",
            finish,
            (0, 152),
            (24, 152),
            (30, 157),
            (33, 165),
            (33, 173),
            (29, 183),
            (23, 190),
            (14, 194),
            (0, 195),
        )
        band("knob", 8, 194, 203, STEEL, 1.5)
    elif kind == "soap":
        turn(
            "dispenser",
            finish,
            (0, 0),
            (35, 0),
            (40, 4),
            (42, 13),
            (42, 112),
            (41, 121),
            (38, 128),
            (30, 135),
            (17, 140),
            (17, 147),
            (0, 147),
        )
        band("collar", 20, 144, 164, BRASS, 1.5)
        band("tube", 7, 164, 181, STEEL)
        detail("pump", (0, -12, 185), (22, 58, 12), INK, 4)
        detail("tip", (0, -35, 177), (12, 10, 10), INK, 2)
    elif kind == "tumbler":
        turn(
            "cup",
            finish,
            (0, 0),
            (31, 0),
            (34, 3),
            (36, 10),
            (46, 140),
            (45, 144),
            (42, 144),
            (41, 141),
            (31, 11),
            (28, 8),
            (0, 8),
        )
    elif kind == "lunchbox":
        detail("box", (0, 0, 32), (172, 119, 64), finish, 11)
        detail("seal", (0, 0, 62), (176, 122, 5), INK, 2)
        detail("lid", (0, 0, 71), (179, 128, 14), IVORY, 5)
        for i, s in enumerate((-1, 1)):
            detail(f"latch_{i}", (89 * s, 0, 58), (8, 55, 31), finish, 3)
    elif kind == "keyboard":
        detail("housing", (0, 0, 9.5), (365, 146, 19), finish, 6)
        parts.extend(keycaps(0.0205, 0, 1.25, "body"))
        for i in range(3):
            detail(f"light_{i}", (112 + i * 10, -53, 19), (6, 3, 1), IVORY if i == 0 else INK)
    elif kind == "mouse":
        detail("base", (0, 0, 10), (66, 110, 20), INK, 9)
        detail("shell", (0, -11, 22), (65, 88, 34), finish, 16)
        for i, s in enumerate((-1, 1)):
            detail(f"button_{i}", (s * 16, 32, 23), (30, 44, 22), finish, 9)
        detail("wheel", (0, 33, 31), (7, 18, 13), STEEL, 3)
    elif kind == "book":
        detail("pages", (2, 0, 13.4), (138, 201, 22), IVORY, 1)
        detail("spine", (-69, 0, 13.5), (8, 208, 27), finish, 3)
        for i, z in enumerate((1.5, 25.3)):
            detail(f"cover_{i}", (1, 0, z), (144, 208, 3), finish, 1)
        detail("title", (4, 49, 26.9), (94, 26, 0.2), BRASS)
        for i in range(3):
            detail(f"rule_{i}", (4, 17 - 7 * i, 26.9), (68 - 11 * i, 2, 0.2), IVORY)
    elif kind == "remote":
        detail("case", (0, 0, 8.5), (46, 166, 17), finish, 7)
        detail("pad", (0, 17, 18), (17, 4), INK, 1)
        detail("select", (0, 17, 20), (8, 2), STEEL, 0.5)
        for i in range(12):
            detail(f"key_{i}", (12 * (i % 3 - 1), -9 - 15 * (i // 3), 18), (9, 10, 5), IVORY, 1.6)
        for i in range(3):
            detail(f"switch_{i}", (12 * (i - 1), 59, 18), (5, 6), RED if i == 0 else INK, 1)
    elif kind == "phone":
        detail("case", (0, 0, 4.5), (74, 152, 9), finish, 4)
        detail("screen", (0, 0, 9.15), (68, 145, 1.3), Finish((24, 32, 44), 0.16, 0.2), 0.6)
        detail("speaker", (0, 66, 9.8), (18, 2, 0.4), STEEL)
        detail("camera", (16, 66, 9.8), (2, 0.4), TEAL)
    elif kind == "sponge":
        detail("foam", (0, 0, 15), (106, 70, 30), Finish((242, 191, 61), 0.91), 5)
        detail("scour", (0, 0, 32.5), (105, 69, 7), finish, 2)
    elif kind == "parcel":
        detail("box", (0, 0, 50.5), (211, 153, 101), Finish((178, 131, 81), 0.85), 2)
        detail("tape", (0, 0, 101), (43, 153, 1), finish)
        detail("label", (56, -17, 101), (56, 82, 1.5), IVORY)
        for i in range(12):
            detail(f"bar_{i}", (36 + i * 3.6, -33, 101.8), (1 + i % 3 * 0.7, 19, 0.4), INK)
    elif kind == "cutting_board":
        detail("board", (0, 0, 9), (316, 204, 18), RAIL, 8)
        for i in range(3):
            detail(f"inlay_{i}", (18, 58 * (i - 1), 18), (256, 4, 2), finish, 0.8)
        detail("grip", (-125, 0, 18), (23, 76, 2), STONE, 0.9)
    return Asset(kind, parts)
