"""Interlocking store bays, counters, carts and baskets. Front aisle at -Y."""

from . import construction as c
from .construction import Block as B
from .construction import Motion, feet, rim, rod, row
from .displays import Display
from .everyday import _KRAFT


def _bays():
    designs = {}
    add = c.register(designs, "supermarket", "store_bays")
    for name, w, d, h, n in (
        ("gondola_bay", 1200, 530, 1960, 5),
        ("aisle_endcap", 900, 460, 1520, 4),
        ("bread_bay", 1200, 570, 1660, 4),
        ("drink_chiller", 1200, 680, 2090, 4),
        ("dairy_chiller", 1440, 730, 1990, 5),
        ("freezer_bay", 1480, 815, 2200, 4),
        ("produce_bay", 1250, 740, 1470, 3),
        ("confectionery_bay", 840, 395, 1300, 5),
        ("bulk_bay", 1470, 820, 1860, 3),
        ("island_gondola", 1180, 920, 1430, 4),
        ("promotion_bay", 1000, 520, 1260, 3),
        ("wine_bay", 960, 480, 1940, 6),
    ):
        island = name == "island_gondola"
        cold = name in ("drink_chiller", "dairy_chiller", "freezer_bay")
        stock = c.wood if name in ("wine_bay", "bread_bay", "produce_bay") else c.white
        edge = c.teal if cold else c.iron
        parts = [
            B(edge, w, d, 125),
            B(stock, w, 60, h - 125, y=0 if island else d / 2 - 30, z=125),
            B(
                edge,
                w,
                d if cold else 220,
                64,
                y=0 if island or cold else d / 2 - 110,
                z=h,
                name="" if cold else "top",
            ),
        ]
        depth = (d - 60) / (2 if island else 1)
        pitch = (h - 190) // n
        for i in range(n):
            z = 125 + pitch * i
            for direction in (-1, 1) if island else (-1,):
                y = direction * (((d + 60) / 4) if island else 30)
                parts.extend(
                    [
                        B(
                            stock,
                            w,
                            depth - 20,
                            35,
                            y=y - direction * 10,
                            z=z,
                            name=f"deck_{i}_{'front' if direction < 0 else 'rear'}",
                        ),
                        B(edge, w, 20, 35, y=direction * (d / 2 - 10), z=z),
                    ]
                )
                if name in ("wine_bay", "confectionery_bay"):
                    parts.extend(row(7, w / 8, B(c.wood, 12, depth - 24, 58, y=y + 10, z=z + 35)))
                if name in ("bread_bay", "produce_bay"):
                    parts.extend(
                        [
                            B(stock, w, 20, 78, y=-d / 2 + 10, z=z + 35),
                            *row(
                                4, (w - 24) / 3, B(stock, 22, depth - 20, 115, y=y + 10, z=z + 35)
                            ),
                        ]
                    )
        if cold:
            parts.extend(row(2, w + 30, B(c.glass, 30, d, h - 125, z=125)))
            parts.extend(
                [
                    B(c.iron, w, d, 182, z=h + 64, name="top"),
                    *row(6, 21, B(c.steel, w * 0.69, 12, 8, y=-d / 2 - 6, z=h + 148), "z"),
                ]
            )
        if name == "freezer_bay":
            for side in (-1, 1):
                x = side * w / 4
                y = -d / 2 - (89 if side < 0 else 28)
                parts.append(
                    Motion(
                        "left" if side < 0 else "right",
                        (-side, 0, 0),
                        w / 2 - 26,
                        5800,
                        (
                            B(c.iron, 38, 18, 720, x + side * 288, y - 24, 855),
                            B(c.glass, w / 2 - 8, 30, h - 135, x, y, 130),
                        ),
                        0.7,
                    )
                )
        if name == "promotion_bay":
            parts.extend([B(c.orange, w, 46, 235, y=d / 2 - 28, z=h + 64, name="sign")])

        add(name, 0, "display stock", *parts)
    return designs


def _checkout():
    designs = {}
    add = c.register(designs, "supermarket", "retail_counters")
    for name, w, d, h in (
        ("scanner_island", 760, 655, 870),
        ("register_stand", 985, 695, 905),
        ("produce_scale", 720, 650, 820),
        ("bag_rack", 750, 605, 705),
        ("checkout_belt", 1740, 705, 870),
        ("pickup_counter", 1560, 810, 930),
        ("cooler_island", 1950, 915, 792),
        ("sample_counter", 1110, 640, 898),
        ("returns_desk", 1400, 760, 920),
        ("express_kiosk", 640, 580, 870),
    ):
        parts = [
            B(c.iron, w - 80, d - 90, 95),
            B(c.teal, w - 40, d - 40, h - 150, z=95),
            B(c.steel, w, d, 55, z=h - 55, name="top"),
        ]
        if name in ("scanner_island", "express_kiosk"):
            parts.extend(
                [
                    B(c.iron, w * 0.62, d * 0.67, 16, z=h),
                    B(c.glass, w * 0.54, d * 0.56, 6, z=h + 16, name="glass"),
                ]
            )
            if name == "express_kiosk":
                parts.extend(
                    [
                        B(c.iron, 104, 70, 440, y=237, z=h),
                        B(c.steel, 420, 95, 315, y=231, z=h + 440),
                        B(c.glass, 370, 10, 248, y=178.5, z=h + 479),
                    ]
                )
        if name in ("register_stand", "returns_desk", "pickup_counter"):
            x = w * 0.285
            parts.extend(
                [
                    B(c.iron, 245, 190, 40, x, 125, h),
                    rod(c.steel, "z", 296, 63, x, 125, h + 40),
                    B(c.iron, 395, 64, 292, x, 125, h + 336),
                    B(c.glass, 357, 14, 256, x, 86, h + 354),
                ]
            )
            if name == "returns_desk":
                parts.append(B(c.white, 660, 120, 182, -284, 257, h))
            if name == "pickup_counter":
                parts.extend(row(3, 335, B(c.white, 18, 670, 167, -245, 0, h)))
        if name == "produce_scale":
            parts.extend(
                [
                    B(c.iron, 490, 410, 55, z=h),
                    B(c.white, 550, 445, 35, z=h + 55, name="platform"),
                    B(c.iron, 60, 49, 496, y=274, z=h),
                    B(c.glass, 365, 83, 164, y=272, z=h + 496),
                ]
            )
        if name == "bag_rack":
            parts.extend(
                [
                    *row(2, 512, B(c.iron, 39, 56, 510, y=227, z=h)),
                    *row(2, 512, rod(c.steel, "y", 515, 28, y=-2.5, z=h + 510)),
                ]
            )
        if name == "checkout_belt":
            parts.extend(
                [
                    B(c.rubber, w, 580, 14, z=h, name="belt"),
                    *row(2, 640, B(c.iron, w, 52, 64, z=h), "y"),
                ]
            )
        if name == "cooler_island":
            parts.extend(rim(c.glass, w, d, 218, 33, z=h))
        if name == "sample_counter":
            parts.extend(row(2, 925, B(c.iron, 40, 40, 625, y=132, z=h)))
            parts.append(B(c.white, w, 460, 40, y=73, z=h + 625, name="awning"))
        # Only an unobstructed surface can carry the default placement site.
        if name in (
            "scanner_island",
            "express_kiosk",
            "produce_scale",
            "checkout_belt",
            "sample_counter",
            "pickup_counter",
        ):
            parts[2] = B(c.steel, w, d, 55, z=h - 55)
        add(name, 0, "checkout place", *parts)
    return designs


def _carts():
    g = Display("shopping_equipment", "supermarket")
    for name, w, d, h, legs, stock in (
        ("store_trolley", 555, 859, 416, 435, c.steel),
        ("child_trolley", 355, 557, 265, 286, c.orange),
        ("double_basket_cart", 477, 675, 285, 604, c.teal),
        ("stocking_trolley", 625, 950, 155, 264, c.blue),
    ):
        blocks = [
            B(c.iron, w, d, 34, z=100),
            *feet(c.steel, w - 50, d - 50, legs - 134, 36, z=134),
            B(stock, w, d, 24, z=legs, name="deck"),
            *rim(stock, w, d, h, 20, z=legs + 24),
        ]
        for x in (-(w - 85) / 2, (w - 85) / 2):
            blocks.extend(row(2, d - 132, rod(c.rubber, "x", 48, 100, x=x), "y"))
        if name == "double_basket_cart":
            blocks.extend(
                [
                    B(c.teal, w - 122, d - 48, 16, z=194),
                    *rim(c.teal, w - 122, d - 48, 174, 16, z=210),
                ]
            )
        if name == "store_trolley":
            blocks.extend(row(4, 85, B(c.iron, w - 40, 18, 54, y=-d / 2 + 29, z=legs + 212), "z"))
        if name == "stocking_trolley":
            blocks.extend(row(2, w - 37, B(c.steel, 35, 35, 420, y=d / 2 - 20, z=legs + h + 24)))
        top = legs + h + 24 + (420 if name == "stocking_trolley" else 0)
        blocks.append(rod(c.red, "x", w + 18, 42, y=d / 2 - 15, z=top))
        g.product(name, round(w * d * 0.034), *blocks, grip=-1, target=("load", 5, (0, 0, 1)))
    for name, w, d, h, n, stock in (
        ("hand_basket", 417, 302, 212, 6, c.blue),
        ("produce_lug", 588, 394, 185, 9, c.green),
        ("shopping_tote", 365, 185, 352, 0, c.linen),
        ("paper_grocery_bag", 335, 193, 378, 0, _KRAFT),
    ):
        blocks = [B(stock, w, d, 8, name="floor"), *rim(stock, w, d, h - 8, 8, z=8)]
        if n:
            for y in (-d / 2 - 4, d / 2 + 4):
                blocks.extend(row(n, (w - 26) / (n - 1), B(stock, 18, 8, h, y=y)))
            blocks.extend(rim(stock, w + 12, d + 18, 15, 16, z=h))
        else:
            strap = _KRAFT if stock == _KRAFT else c.leather
            for y in (-d / 2 + 4, d / 2 - 4):
                blocks.extend(row(2, 155, B(strap, 22, 8, 123, y=y, z=h)))
                blocks.append(B(strap, 177, 8, 22, y=y, z=h + 123))
        g.product(name, round(w * d * 0.004), *blocks, grip=-1, target=("fill", 0, (0, 0, 1)))
    return g.arrange()


GROUPS = (_carts(),)
FIXTURES = {**_bays(), **_checkout()}
