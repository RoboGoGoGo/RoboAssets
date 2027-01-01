"""Calyx. Countertop dryer with two pivoting herb screens on a common post."""

from math import cos, pi, sin, sqrt

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Site
from ..surfaces import revolved
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def shells(asset):
    result = {}
    for p in asset.parts:
        if p.name not in {"upper_rim", "lower_rim"}:
            continue
        scale = p.size[0] / 274
        path = [
            (129, -21),
            (134, -21),
            (136, -20),
            (137, -17),
            (137, 17),
            (136, 20),
            (134, 21),
            (132, 21),
            (130, 19),
            (130, -12),
            (128, -14),
            (124, -14),
            (124, -20),
            (129, -21),
        ]
        result[p.name] = (*revolved(tuple((r * scale, z * scale) for r, z in path), 112), p.finish)
    return result


def build():
    d = Drawing()
    b = d.block
    clay = Finish((159, 62, 37), 0.28)
    saffron = Finish((244, 160, 57), 0.29)
    cream = Finish((234, 222, 184), 0.31)
    enamel = Finish((46, 61, 68), 0.33, 0.14)
    steel = Finish((141, 154, 160), 0.39, 0.73, "brushed")
    for i in range(3):
        a = i * 2 * pi / 3
        b(
            f"foot_{i}",
            RUBBER,
            (107 * sin(a), 107 * cos(a), 6),
            (32, 32, 12),
            3,
            axis="z",
            solid=True,
        )
    d.turn(
        "heater",
        clay,
        0,
        0,
        [
            (0, 10),
            (116, 10),
            (125, 12),
            (130, 16),
            (134, 27),
            (140, 64),
            (140, 71),
            (138, 74),
            (0, 74),
        ],
    )
    d.round_contact("fixed", clay, (0, 0, 42), 127, 64, 2, 0)
    d.turn(
        "trim",
        steel,
        0,
        0,
        [(133, 65), (140, 65), (141, 66), (141, 70), (140, 71), (133, 71), (133, 65)],
    )
    d.turn("liner", BLACK, 0, 0, [(0, 73), (133, 73), (133, 76), (0, 76)])
    for i in range(8):
        r = 11 + i * 15
        d.turn(f"grill_{i}", steel, 0, 0, [(r, 75), (r + 6, 75), (r + 6, 77), (r, 77), (r, 75)])
    b("pier", clay, (0, 144, 43), (65, 96, 63), 19, solid=True)
    b("spindle", NICKEL, (0, 172, 126), (17, 17, 133), 2, axis="z", solid=True)
    b("bridge", cream, (0, 146, 183), (53, 96, 23), 10, solid=True)
    joints = []
    sites = []
    marks = []
    for key, z, s in (("lower", 100, -1), ("upper", 144, 1)):

        def fit(part, finish, x, y, dz, size, edge, grams=0, axis=None, *, key=key, z=z):
            b(
                key + "_" + part,
                finish,
                (x, y, z + dz),
                size,
                edge,
                link=key,
                grams=grams,
                axis=axis,
            )

        fit("collar", enamel, 0, 172, 0, (31, 31, 41), 4, 0, "z")
        fit("lug", enamel, 0, 143, 0, (32, 32, 35), 6, 26)
        fit("rim", cream, 0, 0, 0, (274, 274, 42), 2, 0, "z")
        fit("grip", enamel, 0, -143, 0, (87, 34, 27), 11, 38)
        fit("tab", saffron, 0, -158, 0, (58, 9, 13), 4)
        marks.append(
            Marking(
                key + "_direction",
                key + "_tab",
                "<   1" if s < 0 else "2   >",
                size=(0.68, 0.76),
                style="key",
            )
        )
        for i in range(-14, 15):
            x = i * 8.5
            span = 2 * sqrt(127**2 - x * x)
            fit("warp_" + str(i + 14), steel, x, 0, -16, (1.92, span, 2), 0.75)
            fit("weft_" + str(i + 14), steel, 0, x, -17.9, (span, 1.92, 2), 0.75)
        d.round_contact(key, steel, (0, 0, z - 17), 129, 4, 2, 141)
        joints.append(
            Joint(
                key,
                (0, 0, s),
                2 * pi / 3,
                metres((0, -158, z)),
                metres((0, 172, z)),
                resistance=0.17,
                damping=0.035,
            )
        )
        sites.append(Site(key, key + "_grip", ("open", "close")))
    d.turn(
        "canopy",
        cream,
        0,
        0,
        [
            (0, 167),
            (135, 167),
            (138, 169),
            (139, 172),
            (139, 178),
            (136, 183),
            (126, 189),
            (98, 196),
            (62, 199),
            (0, 199),
        ],
    )
    b("cover", cream, (0, 0, 177), (243, 243, 18), 8, axis="z", solid=True)
    d.turn("exhaust", enamel, 0, 0, [(0, 198), (64, 198), (62, 200), (56, 203), (0, 203)])
    for i in range(8):
        y = -42 + i * 12
        b(f"slat_{i}", steel, (0, y, 203), (2 * sqrt(54**2 - y * y), 5, 4), 1.95)
    b("console", enamel, (0, -130, 42), (185, 53, 62), 16, solid=True)
    b("screen", BLACK, (0, -156, 39), (65, 8, 24), 3)
    b("label", enamel, (0, -156, 60), (62, 4, 11), 1.9)
    b("signal", saffron, (0, -157, 21), (38, 6, 5), 2.39)
    marks.extend(
        [
            Marking("brand", "label", "CALYX", style="key"),
            Marking("clock", "screen", "4 H", style="display"),
        ]
    )
    for key, x, title, finish in (("timer", -59, "TIME", cream), ("power", 59, "DRY", saffron)):
        b(key + "_seat", BLACK, (x, -156, 42), (41, 8, 41), 3, axis="y")
        b(key + "_button", finish, (x, -163, 42), (34, 13, 34), 4, axis="y", link=key, grams=18)
        marks.append(Marking(key + "_name", key + "_button", title, size=(0.78, 0.42), style="key"))
        joints.append(
            Joint(
                key,
                (0, 1, 0),
                0.004,
                metres((x, -169, 42)),
                spring=Spring(462, rest=-0.001),
                resistance=0.22,
                damping=1.1,
            )
        )
        sites.append(Site(key, key + "_button", ("press",), (0, -1, 0)))
    return Asset("calyx_food_dehydrator", d.parts, joints, sites=sites, markings=marks)


design = Original(
    "calyx_food_dehydrator",
    build,
    "electronics",
    "kitchen",
    ("open", "close", "time", "dry", "pause", "press"),
    ("polymer", "steel", "rubber"),
    ("hinge", "slide"),
    "Calyx food dehydrator. Swing the screened trays apart to load. Set the timer and start or pause drying. Studio cuts power when a tray opens. Native trays have disk floor contacts and visual rims. Fixed canopy, fan grille and vent. No heat transfer or moisture simulation.",
    mapped=True,
    coated_parts=("heater", "canopy"),
    shells=shells,
)
