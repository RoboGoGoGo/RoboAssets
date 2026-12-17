"""Full-height interior modules. Origin on the wall centerline, room on the -Y side."""

from . import construction as c
from .construction import Block as B
from .construction import Motion, rod, row


def _wall(w=1200):
    return [
        B(c.white, w, 120, 2560, z=80),
        B(c.wood, w, 132, 80),
        B(c.white, w, 142, 60, z=2640, name="top"),
    ]


def _partitions():
    models = {}
    add = c.register(models, "building", "wall_sections")
    for style in (
        "plain",
        "wainscot",
        "acoustic",
        "batten",
        "tile",
        "feature",
        "utility",
        "radiator",
        "gallery",
        "peg",
        "mirror",
        "notice",
    ):
        parts = _wall()
        if style == "wainscot":
            parts.extend(
                [
                    B(c.wood, 1200, 20, 810, y=-70, z=80),
                    B(c.wood, 1200, 48, 55, y=-84, z=890),
                    *row(5, 240, B(c.linen, 210, 12, 735, y=-86, z=118)),
                ]
            )
        elif style == "acoustic":
            for z in (380, 960, 1540):
                parts.extend(row(2, 558, B(c.fabric, 535, 68, 559, y=-94, z=z)))
        elif style == "batten":
            parts.extend(row(16, 75, B(c.wood, 38, 44, 2560, y=-82, z=80)))
        elif style == "tile":
            for z in range(80, 2480, 400):
                parts.extend(row(3, 400, B(c.porcelain, 396, 14, 396, y=-67, z=z)))
        elif style == "feature":
            parts.extend(
                [
                    B(c.leather, 1200, 30, 2450, y=-75, z=110),
                    *row(4, 300, B(c.brass, 12, 10, 2450, y=-95, z=110)),
                ]
            )
        elif style == "utility":
            parts.extend(
                [
                    B(c.steel, 460, 160, 660, y=-140, z=1150),
                    B(c.iron, 365, 14, 484, y=-227, z=1220),
                    *row(3, 93, B(c.yellow, 62, 28, 94, y=-248, z=1570)),
                    *row(4, 82, rod(c.steel, "z", 830, 32, y=-91, z=1810)),
                ]
            )
        elif style == "radiator":
            parts.extend(
                [
                    *row(2, 740, B(c.iron, 52, 84, 435, y=-102, z=245)),
                    B(c.white, 1020, 42, 468, y=-165, z=231),
                    *row(18, 55, B(c.white, 31, 52, 459, y=-212, z=235)),
                ]
            )
        elif style == "gallery":
            for z in (800, 1380, 1960):
                parts.extend(
                    [
                        B(c.wood, 1090, 190, 26, y=-155, z=z),
                        B(c.wood, 1090, 15, 33, y=-242.5, z=z + 26),
                    ]
                )
        elif style == "peg":
            parts.extend(
                [
                    B(c.wood, 1090, 30, 185, y=-75, z=1510),
                    *row(6, 165, rod(c.iron, "y", 106, 24, y=-143, z=1595)),
                    *row(6, 165, rod(c.brass, "y", 24, 50, y=-208, z=1582)),
                ]
            )
        elif style == "mirror":
            parts.extend(
                [B(c.iron, 925, 32, 2050, y=-76, z=325), B(c.glass, 870, 14, 1990, y=-99, z=355)]
            )
        elif style == "notice":
            parts.extend(
                [
                    B(c.wood, 1090, 40, 940, y=-80, z=965),
                    B(c.linen, 1040, 16, 890, y=-108, z=990),
                    *row(3, 305, B(c.white, 245, 4, 345, y=-118, z=1350)),
                    *row(3, 305, rod(c.red, "y", 8, 24, y=-124, z=1650)),
                ]
            )
        add(style + "_wall", 0, "partition", *parts)
    return models


def _windows():
    designs = {}
    add = c.register(designs, "building", "window_bays")
    for kind, w, sill, cols, rows in (
        ("picture", 1800, 650, 1, 1),
        ("mullion", 1800, 700, 3, 2),
        ("clerestory", 1800, 1880, 4, 1),
        ("studio", 2400, 330, 4, 4),
        ("storefront", 2400, 120, 3, 1),
        ("transom", 1200, 1840, 2, 2),
        ("french", 1500, 165, 2, 4),
        ("pass_through", 1500, 990, 0, 0),
        ("louver", 1200, 760, 1, 1),
        ("curtained", 2100, 780, 2, 2),
    ):
        h = 2380 - sill
        parts = [
            B(c.white, w, 120, sill),
            B(c.white, w, 120, 320, z=2380, name="top"),
            *row(2, w - 84, B(c.white, 84, 120, h, z=sill)),
            B(c.wood, w - 168, 232, 40, y=-56, z=sill),
        ]
        if cols:
            span = w - 168
            parts.extend(
                (
                    B(c.iron, span, 55, h - 40, z=sill + 40),
                    B(c.glass, span - 56, 16, h - 96, y=-35.5, z=sill + 68),
                )
            )
            if cols > 1:
                parts.extend(
                    row(
                        cols - 1,
                        (span - 56) / cols,
                        B(c.iron, 32, 22, h - 96, y=-54.5, z=sill + 68),
                    )
                )
            if rows > 1:
                parts.extend(
                    row(
                        rows - 1,
                        (h - 96) / rows,
                        B(c.iron, span - 56, 16, 27, y=-73.5, z=sill + 54 + (h - 96) / 2),
                        "z",
                    )
                )
        if kind == "louver":
            parts.extend(row(12, 124, B(c.wood, 970, 74, 45, y=-80.5, z=1560), "z"))
        elif kind == "curtained":
            parts.extend(
                [
                    *row(2, 2020, B(c.brass, 34, 186, 42, y=-153, z=2440)),
                    rod(c.brass, "x", 2040, 36, y=-228, z=2482),
                ]
            )
            for x in (-720, 720):
                parts.extend(row(7, 78, B(c.linen, 76, 66, 2370, x, -228, 112)))
        add(kind + "_bay", 0, "partition", *parts)
    return designs


def _doors():
    models = {}
    add = c.register(models, "building", "swing_doors")
    for kind, w, stock in (
        ("panel_door", 900, c.wood),
        ("flush_door", 840, c.white),
        ("office_door", 960, c.iron),
        ("louver_door", 790, c.wood),
        ("half_glass_door", 890, c.teal),
        ("panic_exit", 1040, c.red),
        ("service_door", 940, c.steel),
        ("screen_door", 820, c.wood),
    ):
        frame = [*row(2, w + 90, B(c.white, 90, 140, 2110)), B(c.white, w + 180, 140, 590, z=2110)]
        x = w / 2 - 103
        leaf = [rod(c.brass, "y", 76, 44, x, -60, 976), B(stock, w - 12, 44, 2090, z=10)]
        if kind == "panel_door":
            for z in (166, 1110):
                leaf.extend(row(2, 380, B(c.wood, 322, 18, 782, y=-31, z=z)))
        elif kind == "office_door":
            leaf.extend(
                [
                    B(c.glass, w - 260, 14, 1450, y=-29, z=550),
                    B(c.iron, w - 260, 18, 60, y=-45, z=1280),
                ]
            )
        elif kind == "louver_door":
            leaf.extend(row(14, 86, B(c.wood, w - 270, 24, 49, y=-34, z=1170), "z"))
        elif kind == "half_glass_door":
            leaf.append(B(c.glass, w - 160, 22, 852, y=-33, z=1145))
        elif kind == "panic_exit":
            leaf = [
                B(c.iron, w - 175, 88, 84, y=-66, z=962),
                leaf[1],
                B(c.glass, 200, 16, 450, y=-30, z=1360),
            ]
        elif kind == "service_door":
            leaf.append(B(c.iron, w - 110, 12, 385, y=-28, z=30))
            leaf.extend(row(3, 122, B(c.glass, 92, 12, 375, y=-28, z=1350)))
        elif kind == "screen_door":
            leaf.extend(
                [
                    B(c.fabric, w - 270, 11, 1810, y=-27.5, z=155),
                    *row(3, 420, B(c.wood, w - 270, 18, 32, y=-42, z=1040), "z"),
                ]
            )
        add(
            kind,
            0,
            "open close",
            *frame,
            Motion("leaf", (0, 0, -1), 1.54, 7800, tuple(leaf), 0.45, (-w / 2 + 6, -22, 0)),
        )
    add = c.register(models, "building", "sliding_doors")
    for kind, w, material in (
        ("barn_slider", 980, c.wood),
        ("glass_slider", 1120, c.glass),
        ("shoji_slider", 825, c.linen),
        ("wardrobe_slider", 750, c.white),
        ("cleanroom_slider", 950, c.steel),
        ("shutter_slider", 1050, c.iron),
    ):
        x = -w / 2
        frame = [
            B(c.white, w + 160, 126, 2180, x=w / 2 + 80),
            B(c.white, 160, 126, 2180, x=-w - 80),
            B(c.white, 2 * w + 320, 126, 520, z=2180),
            B(c.iron, 2 * w + 165, 116, 80, y=-121, z=2180),
        ]
        leaf = [
            B(c.iron, 38, 76, 280, x=-w + 75, y=-161, z=875),
            B(material, w, 50, 2140, x, -98, 30),
        ]
        if kind == "barn_slider":
            leaf.extend(row(3, 865, B(c.iron, w - 224, 25, 66, x, -135.5, 1050), "z"))
        elif kind == "glass_slider":
            leaf.extend(row(2, w - 48, B(c.steel, 48, 18, 2140, x, -132, 30)))
        elif kind == "shoji_slider":
            leaf.extend(row(4, 156, B(c.wood, 17, 16, 2140, x, -131, 30)))
            leaf.extend(row(9, 221, B(c.wood, w - 206, 14, 16, x, -146, 1100), "z"))
        elif kind == "wardrobe_slider":
            leaf.append(B(c.glass, w - 230, 14, 1820, x + 35, -130, 190))
        elif kind == "cleanroom_slider":
            leaf.extend(
                [B(c.glass, 465, 25, 455, x, -135.5, 1300), B(c.iron, w - 10, 12, 185, x, -129, 34)]
            )
        else:
            leaf.extend(row(21, 97, B(c.steel, w - 198, 16, 48, x + 45, -131, 1050), "z"))
        add(kind, 0, "open close", *frame, Motion("panel", (1, 0, 0), w, 6900, tuple(leaf), 0.5))
    return models


FIXTURES = {**_partitions(), **_windows(), **_doors()}
