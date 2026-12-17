"""Countertop merchandise and packaging. Solid display models with estimated masses."""

from . import construction as c
from .construction import Block, Stock, rod, row
from .displays import Display
from .model import Finish

_BREAD = Stock("food", Finish((212, 143, 65), 0.89), 0.58)
_CRUMB = Stock("food", Finish((246, 206, 142), 0.87), 0.56)
_CHOC = Stock("food", Finish((98, 49, 33), 0.46), 0.51)
_CREAM = Stock("food", Finish((255, 237, 204), 0.70), 0.56)
_BERRY = Stock("food", Finish((175, 36, 59), 0.49), 0.58)
_SALAD = Stock("food", Finish((104, 159, 56), 0.82), 0.46)
_CHEESE = Stock("food", Finish((254, 186, 48), 0.47), 0.51)
_SALMON = Stock("food", Finish((239, 131, 84), 0.52), 0.48)
_PAPER = Stock("paper", Finish((196, 152, 104), 0.8), 0.53)


def _bakery():
    group = Display("bakery_counter", "bakery")
    add = group.product
    add(
        "chocolate_bar",
        112,
        Block(_CHOC, 147, 72, 5),
        *(b for y in (-23, 0, 23) for b in row(6, 24, Block(_CHOC, 22, 21, 6, y=y, z=5))),
    )
    add(
        "butter_waffle",
        88,
        Block(_BREAD, 104, 104, 11),
        *row(6, 20, Block(_BREAD, 4, 104, 6, z=11)),
        *(
            b
            for x in range(-40, 41, 20)
            for b in row(6, 20, Block(_BREAD, 16, 4, 6, x=x, z=11), "y")
        ),
    )
    add(
        "jam_cookie",
        32,
        rod(_BREAD, "z", 12, 71),
        rod(_CRUMB, "z", 4, 61, z=12),
        rod(_BERRY, "z", 3, 31, z=16),
    )
    add(
        "sandwich_cookie",
        18,
        *row(2, 10, rod(_CHOC, "z", 6, 48, z=5), "z"),
        rod(_CREAM, "z", 4, 44, z=6),
    )
    add(
        "braided_loaf", 430, Block(_BREAD, 234, 89, 41), *row(5, 46, rod(_BREAD, "y", 88, 46, z=41))
    )
    add(
        "chocolate_eclair",
        105,
        Block(_BREAD, 157, 46, 20),
        Block(_CREAM, 150, 44, 10, z=20),
        Block(_BREAD, 154, 46, 18, z=30),
        Block(_CHOC, 144, 40, 5, z=48),
    )
    add(
        "iced_cupcake",
        90,
        rod(_PAPER, "z", 40, 59),
        rod(_BREAD, "z", 12, 70, z=40),
        rod(_CREAM, "z", 14, 59, z=52),
        rod(_CREAM, "z", 12, 41, z=66),
        rod(_BERRY, "z", 13, 19, z=78),
    )
    add(
        "berry_tart",
        202,
        rod(_BREAD, "z", 18, 132),
        rod(_CREAM, "z", 8, 112, z=18),
        *row(3, 30, rod(_BERRY, "z", 16, 23, z=26)),
        *(b for y in (-30, 30) for b in row(2, 31, rod(_BERRY, "z", 16, 23, y=y, z=26))),
    )
    add(
        "raspberry_mousse",
        133,
        rod(_CRUMB, "z", 11, 84),
        rod(_BERRY, "z", 37, 81, z=11),
        rod(_CREAM, "z", 6, 81, z=48),
        *row(3, 19, rod(_BERRY, "z", 12, 16, z=54)),
    )
    add(
        "marble_pound_cake",
        512,
        Block(_BREAD, 205, 100, 52),
        Block(_CRUMB, 190, 90, 16, z=52),
        *row(7, 25, Block(_CHOC, 8, 80, 4, z=68)),
    )
    add(
        "breadstick_bundle",
        150,
        *row(6, 14, rod(_BREAD, "y", 216, 14)),
        *row(5, 14, rod(_BREAD, "y", 210, 14, z=14)),
        Block(_PAPER, 82, 45, 2, z=28),
    )
    add(
        "layer_cake",
        1250,
        rod(_BREAD, "z", 29, 226),
        rod(_BERRY, "z", 11, 224, z=29),
        rod(_BREAD, "z", 31, 226, z=40),
        rod(_CREAM, "z", 17, 236, z=71),
        *row(5, 34, rod(_CHOC, "z", 12, 19, z=88)),
    )
    return group.arrange()


def _lunch():
    g = Display("deli_counter", "cafe")
    add = g.product
    add(
        "cheeseburger",
        240,
        rod(_BREAD, "z", 20, 111),
        rod(_CHOC, "z", 17, 115, z=20),
        Block(_CHEESE, 104, 104, 4, z=37),
        rod(_SALAD, "z", 6, 123, z=41),
        rod(_BREAD, "z", 26, 112, z=47),
        rod(_BREAD, "z", 7, 91, z=73),
    )
    add(
        "tofu_rice_stack",
        179,
        Block(_CREAM, 92, 57, 30),
        Block(_BREAD, 96, 58, 14, z=30),
        Block(_SALAD, 27, 58, 3, z=44),
        *row(2, 56, Block(_SALMON, 21, 36, 4, z=44)),
    )
    add(
        "sushi_roll",
        38,
        rod(_SALAD, "z", 34, 42),
        rod(_CREAM, "z", 3, 39, z=34),
        Block(_BERRY, 14, 12, 2, z=37),
        Block(_SALAD, 6, 9, 2, x=10, z=37),
    )
    add(
        "salmon_nigiri",
        44,
        Block(_CREAM, 61, 30, 24),
        Block(_SALMON, 76, 35, 9, z=24),
        *row(4, 17, Block(_CREAM, 2, 35, 1, z=33)),
    )
    add(
        "fries_carton",
        147,
        Block(c.red, 89, 44, 79),
        *(
            Block(_CHEESE, 10, 10, h, x=i * 12 - 36, y=y, z=79)
            for y in (-13, 0, 13)
            for i, h in enumerate((30, 44, 21, 52, 37, 29, 45))
        ),
        Block(c.yellow, 29, 2, 22, y=-23, z=29),
    )
    add(
        "hot_dog",
        174,
        *row(2, 37, Block(_BREAD, 164, 36, 47), "y"),
        Block(_BREAD, 160, 1, 26),
        rod(_BERRY, "x", 188, 24, z=47),
        Block(_CHEESE, 146, 4, 3, z=71),
    )
    add(
        "burrito_wrap",
        253,
        rod(_CRUMB, "x", 184, 60),
        rod(_PAPER, "x", 87, 60, x=-135.5),
        rod(_SALAD, "x", 5, 44, x=94.5, z=8),
    )
    add(
        "pancake_stack",
        277,
        *row(4, 15, rod(_BREAD, "z", 13, 121, z=22.5), "z"),
        *row(3, 15, rod(_CHOC, "z", 2, 111, z=28), "z"),
        Block(_CHEESE, 31, 31, 9, z=58),
    )
    add(
        "pepperoni_pizza",
        572,
        rod(_BREAD, "z", 16, 291),
        rod(_CHEESE, "z", 6, 265, z=16),
        *row(4, 56, rod(_BERRY, "z", 4, 36, z=22)),
        *(b for y in (-65, 65) for b in row(3, 62, rod(_BERRY, "z", 4, 36, y=y, z=22))),
    )
    add(
        "avocado_toast",
        126,
        Block(_BREAD, 129, 93, 18),
        Block(_SALAD, 113, 79, 8, z=18),
        *row(6, 17, Block(_SALAD, 15, 65, 7, z=26)),
    )
    return g.arrange()


def _beauty():
    g = Display("cosmetics", "beauty_salon")
    for name, m, d, h, base, top, cap, kind in [
        ("lipstick", 31, 21, 56, 13, 25, 14, "stick"),
        ("mascara_tube", 35, 19, 84, 12, 52, 18, "cap"),
        ("perfume_flacon", 226, 61, 77, 18, 22, 31, "spray"),
        ("nail_polish", 64, 34, 38, 20, 39, 23, "cap"),
        ("cream_foundation", 161, 43, 106, 26, 29, 33, "pump"),
        ("eye_serum", 83, 32, 63, 19, 21, 25, "dropper"),
        ("concealer", 27, 17, 70, 13, 30, 17, "cap"),
        ("roll_on_deodorant", 110, 44, 79, 26, 22, 34, "ball"),
        ("hand_sanitizer", 161, 49, 101, 23, 23, 31, "pump"),
        ("facial_mist", 138, 41, 117, 18, 22, 23, "spray"),
    ]:
        stock = {
            "stick": c.iron,
            "cap": c.purple,
            "pump": c.white,
            "dropper": c.teal,
            "ball": c.mint,
            "spray": c.glass,
        }[kind]
        parts = [
            rod(stock, "z", h, d),
            rod(c.brass, "z", 6, base, z=h),
            Block(c.iron, cap, cap, top, z=h + 6, round_axis="z", name="neck"),
        ]
        z = h + 6 + top
        if kind == "pump":
            parts.extend([rod(c.steel, "z", 10, 9, z=z), Block(c.white, 32, 11, 7, x=8, z=z + 10)])
        elif kind == "dropper":
            parts.append(rod(c.rubber, "z", 25, 12, z=z))
        elif kind == "spray":
            parts.extend([rod(c.steel, "z", 13, 14, z=z), rod(c.iron, "y", 3, 4, y=-8.5, z=z + 5)])
        elif kind == "ball":
            parts.append(rod(c.white, "z", 8, 24, z=z))
        elif kind == "stick":
            parts.append(rod(c.red, "z", 19, 11, z=z))
        else:
            parts.extend(row(2, 4, rod(c.brass, "z", 1, cap, z=z + 2), "z"))
            parts.append(rod(c.iron, "z", 3, cap - 1, z=z + 1))
        g.product(name, m, *parts, target=("align", 2, (0, 0, 1)))
    return g.arrange()


def _packaging():
    g = Display("counter_packages", "retail")
    for name, m, s, w, d, h, kind in [
        ("cereal_bar", 44, c.orange, 145, 41, 20, "wrap"),
        ("chocolate_packet", 95, c.purple, 165, 76, 12, "wrap"),
        ("tea_sachet", 7, c.green, 61, 72, 6, "wrap"),
        ("instant_coffee", 12, c.red, 25, 131, 9, "wrap"),
        ("truffle_box", 272, c.iron, 181, 111, 46, "bow"),
        ("cake_box", 760, c.white, 287, 287, 150, "bow"),
        ("juice_pouch", 219, c.mint, 103, 45, 141, "spout"),
        ("refill_pouch", 587, c.teal, 137, 63, 196, "spout"),
        ("breakfast_takeout", 401, _PAPER, 192, 148, 58, "hinge"),
        ("sandwich_carton", 215, c.white, 162, 118, 64, "hinge"),
    ]:
        parts = [Block(s, w, d, h), Block(c.linen, w * 0.64, d * 0.58, 1, z=h, name="label")]
        if kind == "wrap":
            parts.extend(row(2, w + 10, Block(s, 10, d + 6, 3, z=h / 2 - 1.5)))
            parts.extend(row(3, 3, Block(c.iron, 1, d * 0.42, 1, x=w * 0.16, z=h + 1)))
        elif kind == "bow":
            parts.extend(
                [
                    Block(c.red, 16, d, 2, z=h + 1),
                    Block(c.red, w, 16, 2, z=h + 3),
                    *row(2, 24, rod(c.red, "y", 15, 24, z=h + 5)),
                ]
            )
        elif kind == "spout":
            parts.extend(
                [
                    Block(s, w, 7, 8, z=h + 1),
                    rod(c.white, "z", 17, 23, x=-w * 0.28, z=h + 9),
                    rod(c.orange, "z", 13, 29, x=-w * 0.28, z=h + 26),
                ]
            )
        else:
            parts.extend(
                [
                    Block(s, w + 8, d + 8, 7, z=h + 1),
                    Block(c.teal, 31, 6, 16, y=-d / 2 - 3, z=h - 15),
                ]
            )
        if kind in ("hinge", "bow"):
            # The raised lid or ribbon sits over the top panel.
            parts[1] = Block(c.linen, w, d, 1, z=h, name="panel")
        g.product(name, m, *parts)
    return g.arrange()


def _writing_tools():
    g = Display("artists_tools", "art_studio")
    for name, m, s, width, length, end, tip, kind in [
        ("fan_brush", 22, c.wood, 9, 183, 54, 43, "flat"),
        ("flat_wash_brush", 38, c.red, 16, 171, 44, 38, "flat"),
        ("calligraphy_brush", 27, c.iron, 13, 193, 11, 56, "round"),
        ("detail_liner", 8, c.blue, 6, 127, 3, 28, "round"),
        ("stencil_brush", 24, c.wood, 18, 103, 23, 21, "round"),
        ("paint_spatula", 41, c.leather, 19, 115, 38, 81, "steel"),
        ("clay_shaper", 19, c.purple, 11, 145, 19, 28, "silicone"),
        ("canvas_roller", 78, c.green, 21, 112, 98, 31, "roller"),
        ("ink_brayer", 137, c.iron, 24, 128, 122, 44, "roller"),
        ("gesso_spreader", 63, c.orange, 21, 132, 92, 43, "steel"),
    ]:
        parts = [rod(s, "y", length, width), rod(c.steel, "y", 20, width + 2, y=length / 2 + 10)]
        start = length / 2 + 20
        if kind == "roller":
            parts.append(rod(c.rubber, "x", end, tip, y=start + tip / 2))
        elif kind == "round":
            parts.append(rod(c.fabric, "y", tip, end, y=start + tip / 2))
        else:
            stock = {"steel": c.steel, "silicone": c.mint, "flat": c.linen}[kind]
            parts.append(
                Block(stock, end, tip, 4 if kind == "steel" else width * 0.6, y=start + tip / 2)
            )
        g.product(name, m, *parts)
    return g.arrange()


def _stationery():
    g = Display("stationery_shop", "office")
    add = g.product
    add(
        "desktop_stapler",
        302,
        Block(c.iron, 43, 151, 10),
        Block(c.steel, 35, 33, 28, y=57, z=10),
        Block(c.red, 39, 148, 17, z=38),
        Block(c.steel, 22, 33, 3, y=-46, z=10),
        grip=2,
    )
    add(
        "two_hole_punch",
        510,
        Block(c.iron, 137, 92, 19),
        *row(2, 84, rod(c.steel, "z", 25, 16, y=21, z=19)),
        Block(c.blue, 133, 82, 19, y=5, z=44),
        grip=-1,
    )
    add(
        "date_stamp",
        124,
        Block(c.teal, 72, 49, 18),
        *row(2, 56, Block(c.iron, 10, 46, 33, z=18)),
        Block(c.teal, 74, 49, 18, z=51),
        grip=-1,
    )
    add("ink_pad", 89, Block(c.rubber, 104, 74, 16), Block(c.blue, 94, 64, 4, z=16))
    add(
        "paper_clip_box",
        84,
        Block(c.white, 80, 47, 31),
        Block(c.red, 83, 49, 8, z=31),
        Block(_PAPER, 41, 20, 1, z=39),
    )
    add(
        "desk_tape_roll",
        37,
        rod(c.white, "z", 17, 57),
        rod(c.blue, "z", 3, 27, z=17),
        Block(c.white, 23, 12, 1, x=40),
    )
    add(
        "spiral_pad",
        212,
        Block(_PAPER, 146, 205, 3),
        Block(c.linen, 142, 201, 11, z=3),
        Block(c.mint, 146, 205, 2, z=14),
        *row(13, 15, rod(c.iron, "y", 5, 20, x=-83), "y"),
    )
    add(
        "document_folder",
        95,
        Block(c.yellow, 247, 315, 2),
        Block(c.linen, 232, 302, 6, z=2),
        Block(c.yellow, 247, 315, 2, z=8),
        Block(c.yellow, 61, 13, 2, x=-77, y=164, z=8),
    )
    add(
        "paper_ream",
        2495,
        Block(c.linen, 212, 298, 53),
        Block(c.blue, 213, 301, 3, z=53),
        Block(c.white, 163, 74, 1, z=56),
    )
    add(
        "whiteboard_eraser",
        86,
        Block(c.fabric, 139, 51, 14),
        Block(c.blue, 144, 55, 19, z=14),
        *row(5, 18, Block(c.rubber, 8, 38, 4, z=33)),
    )
    return g.arrange()


GROUPS = (_bakery(), _lunch(), _beauty(), _packaging(), _writing_tools(), _stationery())
