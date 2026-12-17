"""Freestanding furnishings and decor. Movable rigid assemblies with open spaces."""

from . import construction as c
from .construction import Block, feet, rim, rod, row
from .displays import Display

_TOP = (0, 0, 1)


def _seats():
    g = Display("seating", "home")
    for name, s, w, d, h, back, slats, arms, m in [
        ("kitchen_stool", c.wood, 335, 335, 425, 0, 0, False, 3100),
        ("counter_stool", c.iron, 380, 362, 641, 185, 1, False, 5800),
        ("spindle_chair", c.wood, 434, 436, 455, 446, 6, False, 5200),
        ("dining_armchair", c.teal, 536, 488, 463, 438, 4, True, 8600),
        ("nursery_chair", c.yellow, 297, 305, 270, 261, 3, False, 2200),
        ("piano_stool", c.leather, 560, 355, 494, 0, 0, False, 7800),
        ("garden_armchair", c.green, 604, 542, 409, 492, 7, True, 7400),
        ("classroom_chair", c.blue, 398, 383, 406, 361, 1, False, 4500),
        ("vanity_stool", c.linen, 461, 369, 445, 0, 0, False, 4100),
        ("reading_chair", c.fabric, 625, 586, 405, 550, 0, True, 14300),
    ]:
        thick = 62 if s in (c.leather, c.linen, c.fabric) else 28
        base = c.iron if s in (c.iron, c.blue) else c.wood
        parts = [
            Block(s, w, d, thick, z=h - thick, name="seat"),
            *feet(base, w - 35, d - 35, h - thick, 32),
            *row(2, w - 67, Block(base, 24, d - 99, 28, z=h * 0.27)),
        ]
        if back:
            parts.extend(row(2, w - 34, Block(base, 34, 34, back, y=d / 2 - 17, z=h)))
            parts.append(Block(s, w, 34, 52, y=d / 2 - 17, z=h + back))
            if slats > 1:
                parts.extend(
                    row(slats, (w - 68) / slats, Block(s, 25, 22, back, y=d / 2 - 17, z=h))
                )
            else:
                bh = back if not slats else round(back * 0.53)
                parts.append(Block(s, w - 68, 34, bh, y=d / 2 - 17, z=h + back - bh))
        if arms:
            parts.extend(row(2, w - 34, Block(base, 32, 34, 193, y=-d / 2 + 45, z=h)))
            parts.extend(row(2, w - 34, Block(s, 34, d - 34, 36, y=-17, z=h + 193)))
        g.product(name, m, *parts, grip=1, target=("sit", 0, _TOP))
    return g.arrange()


def _shelves():
    g = Display("open_shelving", "home")
    for name, s, w, d, h, m, levels, bays, back in [
        ("vinyl_cube", c.wood, 399, 361, 404, 5400, 1, 1, True),
        ("bedside_cubby", c.white, 429, 365, 552, 7300, 2, 1, True),
        ("shoe_bench", c.wood, 915, 334, 455, 13400, 2, 3, False),
        ("bathroom_etagere", c.mint, 380, 304, 930, 8600, 4, 1, False),
        ("library_bookcase", c.wood, 921, 309, 1810, 42600, 5, 2, True),
        ("entry_console", c.teal, 1033, 361, 760, 21900, 2, 2, False),
        ("record_collection_unit", c.iron, 1134, 385, 795, 33800, 2, 3, True),
        ("printer_stand", c.white, 612, 504, 656, 16400, 2, 1, False),
        ("display_partition", c.wood, 1520, 405, 1227, 48700, 3, 4, False),
        ("six_bay_toy_cubby", c.yellow, 965, 339, 616, 17900, 2, 3, True),
    ]:
        pitch = (h - 19) / levels
        parts = [
            Block(s, w, d, 19, z=h - 19, name="top"),
            *row(2, w - 19, Block(s, 19, d, h - 19)),
            *row(levels, pitch, Block(s, w - 38, d, 19, z=(levels - 1) * pitch / 2), "z"),
        ]
        for i in range(levels):
            parts.extend(
                row(bays - 1, (w - 19) / bays, Block(s, 19, d, pitch - 19, z=i * pitch + 19))
            )
        if back:
            parts.append(Block(c.wood, w, 7, h, y=d / 2 + 3.5))
        g.product(name, m, *parts, grip=1, target=("place", 0, _TOP))
    return g.arrange()


def _lighting():
    g = Display("portable_lighting", "home")
    for name, s, m, diam, height, shade, sh, style in [
        ("bedside_lamp", c.linen, 1300, 148, 231, 197, 133, "drum"),
        ("floor_reading_lamp", c.iron, 6910, 320, 1240, 386, 280, "drum"),
        ("mushroom_lamp", c.orange, 1240, 157, 171, 249, 75, "cap"),
        ("bankers_lamp", c.green, 2990, 211, 292, 285, 80, "bar"),
        ("paper_lantern", c.linen, 760, 173, 81, 230, 340, "ribbed"),
        ("pagoda_lamp", c.wood, 2110, 222, 117, 236, 243, "box"),
        ("night_light", c.mint, 310, 99, 45, 114, 84, "cap"),
        ("piano_light", c.brass, 1860, 160, 231, 416, 52, "bar"),
        ("standing_lantern", c.white, 3540, 278, 425, 315, 601, "ribbed"),
        ("porch_lantern", c.iron, 1800, 180, 91, 196, 264, "box"),
    ]:
        shaft = max(20, diam * 0.14)
        parts = [rod(c.iron, "z", 18, diam), rod(c.brass, "z", height, shaft, z=18)]
        z = 18 + height
        if style == "bar":
            parts.extend(
                [
                    Block(s, shade, sh * 1.4, sh, z=z, name="shade"),
                    Block(c.white, shade - 12, 4, sh * 0.59, y=-sh * 0.7 - 2, z=z + 5),
                ]
            )
        elif style == "box":
            parts.extend(
                [
                    Block(s, shade, shade, 14, z=z),
                    *feet(s, shade - 20, shade - 20, sh, 16, z + 14),
                    Block(c.linen, shade - 58, shade - 58, sh, z=z + 14, name="shade"),
                    Block(s, shade + 20, shade + 20, 14, z=z + 14 + sh),
                ]
            )
        else:
            parts.append(Block(s, shade, shade, sh, z=z, round_axis="z", name="shade"))
            if style == "cap":
                parts.append(rod(s, "z", sh * 0.42, shade * 0.76, z=z + sh))
            elif style == "ribbed":
                # Thin external square ribs frame the diffuser.
                parts.extend(
                    b
                    for i in range(5)
                    for b in rim(c.wood, shade + 10, shade + 10, 6, 5, z=z + i * (sh - 6) / 4)
                )
            else:
                parts.append(rod(c.brass, "z", 14, 19, z=z + sh))
        g.product(name, m, *parts, grip=1)
    return g.arrange()


def _frames():
    g = Display("tabletop_displays", "retail")
    for name, s, w, h, edge, foot, m, style in [
        ("family_photo", c.wood, 210, 162, 16, 72, 450, "print"),
        ("menu_holder", c.iron, 172, 286, 8, 81, 690, "menu"),
        ("price_sign", c.red, 182, 112, 6, 61, 320, "price"),
        ("vanity_mirror", c.brass, 290, 380, 15, 136, 2180, "mirror"),
        ("desk_calendar", c.blue, 248, 162, 8, 104, 345, "calendar"),
        ("portrait_frame", c.white, 176, 228, 13, 72, 410, "print"),
        ("counter_notice", c.teal, 234, 333, 11, 127, 985, "menu"),
        ("art_easel", c.wood, 366, 458, 18, 198, 1870, "art"),
        ("gallery_label", c.steel, 144, 73, 4, 58, 260, "price"),
        ("check_in_screen", c.iron, 282, 201, 16, 122, 1530, "screen"),
    ]:
        iw, ih = w - 2 * edge, h - 2 * edge
        parts = [
            Block(s, w + 12, foot, 12),
            *row(2, w - edge, Block(s, edge, 19, h, z=12)),
            *row(2, h - edge, Block(s, iw, 19, edge, z=12 + (h - edge) / 2), "z"),
            Block(
                c.glass if style in ("screen", "mirror") else c.linen,
                iw,
                9,
                ih,
                z=12 + edge,
                name="face",
            ),
        ]
        z = 12 + h / 2
        if style in ("price", "menu"):
            parts.append(Block(c.red, iw * 0.69, 1, ih * 0.16, y=-5, z=z + ih * 0.17))
            n = 6 if style == "menu" else 2
            parts.extend(
                row(
                    n,
                    ih * 0.52 / n,
                    Block(c.iron, iw * 0.63, 1, ih * 0.035, y=-5, z=z - ih * 0.14),
                    "z",
                )
            )
        elif style == "calendar":
            for i in range(4):
                parts.extend(
                    row(
                        7,
                        iw / 8,
                        Block(
                            c.red if i == 0 else c.teal,
                            iw / 13,
                            1,
                            ih * 0.12,
                            y=-5,
                            z=z - ih * 0.35 + i * ih * 0.2,
                        ),
                    )
                )
        elif style in ("art", "print"):
            parts.extend(
                [
                    Block(c.mint, iw * 0.87, 1, ih * 0.43, y=-5, z=z - ih * 0.43),
                    Block(c.blue, iw * 0.87, 1, ih * 0.43, y=-5, z=z),
                    rod(c.yellow, "y", 2, min(iw, ih) * 0.2, iw * 0.17, -6.5, z + ih * 0.1),
                ]
            )
        g.product(name, m, *parts, grip=1, target=("view", 5, (0, -1, 0)))
    return g.arrange()


def _clean():
    g = Display("cleaning_heads", "janitorial")
    for name, w, d, handle, stock, rows, bristles, length, m in [
        ("deck_brush", 250, 72, 1190, c.wood, 3, 11, 51, 790),
        ("push_broom", 604, 86, 1310, c.green, 4, 16, 79, 1290),
        ("floor_squeegee", 556, 45, 1240, c.steel, 1, 1, 45, 920),
        ("window_squeegee", 277, 34, 143, c.blue, 1, 1, 27, 192),
        ("counter_brush", 174, 56, 116, c.mint, 3, 8, 34, 204),
        ("grout_scrubber", 131, 38, 144, c.orange, 2, 6, 21, 155),
        ("snow_broom", 402, 90, 754, c.red, 3, 10, 77, 682),
        ("carpet_rake", 361, 65, 1115, c.yellow, 2, 13, 48, 920),
        ("tile_scrubber", 203, 88, 892, c.teal, 4, 7, 29, 662),
        ("rubber_sweeper", 340, 61, 935, c.purple, 3, 1, 32, 723),
    ]:
        shaft = min(26, d * 0.55)
        parts = [
            Block(stock, w, d, 21, z=length, name="head"),
            rod(c.wood, "z", handle, shaft, z=length + 21),
            rod(c.rubber, "z", min(112, handle * 0.62), shaft + 6, z=length + 21 + handle),
        ]
        for j in range(rows):
            parts.extend(
                row(
                    bristles,
                    w / bristles,
                    Block(
                        c.rubber if bristles == 1 else c.fabric,
                        w / bristles * (1 if bristles == 1 else 0.84),
                        d / rows * 0.65,
                        length,
                        y=(j - (rows - 1) / 2) * d / rows,
                    ),
                )
            )
        g.product(name, m, *parts, grip=2, target=("sweep", 0, (0, 0, -1)))
    return g.arrange()


def _fitness():
    g = Display("free_weights", "gym")
    for name, grams, diameter, span, discs, thickness, material in [
        ("therapy_dumbbell", 500, 69, 104, 1, 22, c.mint),
        ("aerobic_dumbbell", 1000, 79, 117, 1, 37, c.red),
        ("training_dumbbell", 2500, 102, 127, 2, 20, c.blue),
        ("rubber_dumbbell", 5000, 135, 132, 1, 63, c.rubber),
        ("steel_dumbbell", 7500, 144, 146, 3, 21, c.steel),
        ("adjustable_dumbbell", 10000, 164, 159, 4, 22, c.iron),
        ("studio_barbell", 8000, 173, 943, 1, 55, c.purple),
        ("junior_barbell", 12000, 217, 1070, 2, 24, c.blue),
        ("training_barbell", 20000, 310, 1230, 2, 37, c.green),
        ("power_barbell", 60000, 449, 1450, 3, 41, c.rubber),
    ]:
        handle = 25 if grams < 2500 else 32
        parts = [rod(c.steel, "x", span, handle, z=(diameter - handle) / 2)]
        for side in (-1, 1):
            for i in range(discs):
                parts.append(
                    rod(
                        material,
                        "x",
                        thickness,
                        diameter,
                        side * (span / 2 + (i + 0.5) * thickness),
                    )
                )
            parts.append(
                rod(
                    c.iron,
                    "x",
                    11,
                    handle + 5,
                    side * (span / 2 + discs * thickness + 5.5),
                    0,
                    (diameter - handle - 5) / 2,
                )
            )
        g.product(name, grams, *parts)
    return g.arrange()


def _luggage():
    g = Display("travel_luggage", "hotel")
    for name, s, w, d, h, handle, grooves, pocket, m in [
        ("cabin_spinner", c.red, 361, 223, 491, 391, 5, False, 2860),
        ("checked_suitcase", c.blue, 466, 296, 668, 301, 7, False, 4560),
        ("pilot_bag", c.leather, 432, 246, 359, 484, 0, True, 3340),
        ("overnight_roller", c.fabric, 345, 218, 435, 430, 0, True, 2140),
        ("equipment_roller", c.iron, 510, 345, 701, 213, 4, False, 6920),
        ("child_suitcase", c.yellow, 275, 184, 348, 244, 3, False, 1550),
        ("document_trolley", c.teal, 411, 226, 387, 503, 3, True, 2730),
        ("trunk_spinner", c.purple, 418, 394, 765, 182, 6, False, 4930),
        ("garment_roller", c.fabric, 582, 240, 486, 411, 2, True, 3820),
        ("sample_trolley", c.green, 426, 316, 502, 335, 4, True, 5140),
    ]:
        parts = [Block(s, w, d, h, z=48)]
        for y in (-d / 2 + 37, d / 2 - 37):
            parts.extend(row(2, w - 74, rod(c.rubber, "x", 26, 48, y=y)))
        top = h + 48
        parts.extend(
            [
                *row(2, 135, Block(c.steel, 15, 18, handle, y=d / 2 - 30, z=top)),
                Block(c.rubber, 174, 31, 24, y=d / 2 - 30, z=top + handle),
                Block(c.leather, 140, 26, 20, z=top),
            ]
        )
        if pocket:
            parts.extend(
                [
                    Block(s, w * 0.78, 40, h * 0.43, y=-d / 2 - 20, z=87),
                    Block(c.iron, w * 0.78, 42, 12, y=-d / 2 - 21, z=87 + h * 0.43),
                ]
            )
        parts.extend(
            row(
                grooves,
                w / (grooves + 1),
                Block(
                    s,
                    14,
                    8,
                    h * (0.26 if pocket else 0.75),
                    y=-d / 2 - 4,
                    z=48 + h * (0.68 if pocket else 0.125),
                ),
            )
        )
        g.product(name, m, *parts, grip=7)
    return g.arrange()


GROUPS = (_seats(), _shelves(), _lighting(), _frames(), _clean(), _fitness(), _luggage())
