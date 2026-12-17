"""Individually pickable supermarket stock with printed faces and synthetic Code 128 IDs."""

from dataclasses import replace

from . import construction as c
from .construction import Block as B
from .construction import rim, rod, row
from .displays import Display
from .model import Finish, Marking


def _paper(tone):
    """Use the pigment only. All card stock has the same matte finish."""
    return c.Stock("paper", Finish(tone.finish.rgb, 0.72), 0.55)


_FILM = c.Stock("polymer", Finish(c.glass.finish.rgb, 0.18), 0.42)


def _package(group, name, sku, grams, body, *details, style="carton"):
    # Reinforced base and lid project past both printed faces.
    if name not in {
        "cheddar_block",
        "tofu_pack",
        "fresh_ravioli",
        "yogurt_four_pack",
        "ice_cream_tub",
    }:
        body = replace(body, stock=_paper(body.stock))
    w, d, h = body.width, body.depth, body.height
    group.product(
        name,
        grams,
        replace(body, name="pack", z=4),
        B(body.stock, w + 1, d + 2, 4),
        B(body.stock, w + 1, d + 2, 4, z=h + 4),
        *details,
        target=("scan", 0, (0, 1, 0)),
    )
    group.items[name] = replace(
        group.items[name],
        markings=(
            Marking(
                "front",
                "pack",
                name.replace("_", " ").upper(),
                size=(0.88, 0.68),
                style=style,
                language="en",
            ),
            Marking(
                "code",
                "pack",
                f"RA{sku}",
                "back",
                size=(0.88, min(0.52, w * 0.38 / h)),
                style="barcode",
            ),
        ),
    )


def _pantry():
    g = Display("dry_groceries", "supermarket")
    _package(
        g,
        "corn_flakes",
        101,
        450,
        B(c.yellow, 197, 67, 285),
        B(_paper(c.orange), 137, 24, 6, z=293),
    )
    _package(
        g,
        "bran_clusters",
        102,
        515,
        B(c.purple, 182, 74, 256),
        *row(2, 25, B(_paper(c.linen), 156, 9, 6, z=264), "y"),
    )
    _package(
        g,
        "basmati_rice",
        103,
        1030,
        B(c.linen, 152, 92, 172),
        B(_paper(c.wood), 152, 70, 22, z=180),
        B(_paper(c.linen), 150, 10, 18, z=202),
    )
    _package(
        g,
        "brown_sugar",
        104,
        520,
        B(c.leather, 99, 72, 146),
        B(_paper(c.linen), 99, 56, 19, z=154),
        B(_paper(c.white), 90, 34, 7, z=173),
        style="paper",
    )
    _package(
        g,
        "cake_flour",
        105,
        1020,
        B(c.white, 135, 82, 187),
        *row(2, 35, B(_paper(c.red), 128, 27, 12, z=195), "y"),
        B(_paper(c.red), 126, 70, 4, z=207),
    )
    _package(
        g,
        "penne",
        106,
        465,
        B(c.blue, 127, 65, 203),
        B(_FILM, 91, 1, 18, y=-33, z=8),
        style="badge",
    )
    _package(
        g,
        "spaghetti",
        107,
        520,
        B(c.teal, 309, 52, 63),
        B(c.white, 26, 50, 3, x=121, z=71),
        style="badge",
    )
    _package(
        g, "baking_soda", 108, 246, B(c.orange, 73, 49, 121), rod(c.white, "z", 9, 35, x=12, z=129)
    )
    _package(
        g,
        "table_salt",
        109,
        650,
        B(c.blue, 90, 65, 170),
        B(c.white, 86, 60, 18, z=178),
        B(c.red, 29, 36, 9, x=22, z=196),
    )
    _package(
        g,
        "instant_yeast",
        110,
        74,
        B(c.red, 72, 28, 105),
        *row(5, 5, B(c.white, 64, 4, 13, z=113), "y"),
        style="badge",
    )
    _package(
        g,
        "espresso_beans",
        111,
        351,
        B(c.iron, 118, 79, 154),
        B(_paper(c.iron), 110, 41, 23, z=162),
        B(_paper(c.brass), 128, 18, 11, z=185),
        style="warning",
    )
    _package(
        g,
        "breakfast_tea",
        112,
        140,
        B(c.green, 149, 77, 98),
        B(_paper(c.wood), 150, 79, 12, z=106),
        B(_paper(c.brass), 19, 6, 9, y=-42.5, z=107),
    )
    return g.arrange()


def _chilled():
    g = Display("chilled_groceries", "supermarket")
    for i, (name, color, w, d, h, grams, cap) in enumerate(
        (
            ("almond_drink", c.linen, 74, 72, 195, 1030, 34),
            ("pineapple_juice", c.yellow, 85, 78, 174, 1020, 28),
            ("kefir", c.blue, 72, 70, 145, 530, 39),
            ("heavy_cream", c.purple, 68, 64, 92, 255, 0),
        )
    ):
        z = h + 8
        top = [B(_paper(color), w, d - 15, 18, z=z)]
        if cap:
            top.extend(
                (
                    B(c.white, w, d - 25, 9, z=z + 18),
                    rod(c.white, "z", 15, cap, x=(w - cap) / 3, z=z + 27),
                )
            )
        else:
            top.append(B(_paper(color), w, 10, 20, z=z + 18))
        _package(g, name, 201 + i, grams, B(color, w, d, h), *top)
    _package(
        g,
        "cheddar_block",
        205,
        482,
        B(c.yellow, 172, 87, 54),
        B(c.orange, 95, 87, 3, z=62),
        style="badge",
    )
    _package(
        g,
        "tofu_pack",
        206,
        413,
        B(c.white, 134, 104, 56),
        B(c.mint, 149, 117, 5, z=64),
        B(c.white, 118, 92, 6, z=69),
    )
    _package(
        g,
        "fresh_ravioli",
        207,
        299,
        B(c.teal, 192, 148, 39),
        B(_FILM, 205, 159, 8, z=47),
        *rim(c.green, 205, 159, 6, 8, z=55),
        style="paper",
    )
    _package(
        g,
        "egg_dozen",
        208,
        761,
        B(c.linen, 292, 102, 51),
        *[b for y in (-24, 24) for b in row(6, 47, rod(_paper(c.linen), "z", 14, 41, y=y, z=59))],
        style="paper",
    )
    _package(
        g,
        "yogurt_four_pack",
        209,
        511,
        B(c.blue, 132, 132, 65),
        *row(2, 66, rod(c.white, "z", 8, 62, y=33, z=73)),
        *row(2, 66, rod(c.white, "z", 8, 62, y=-33, z=73)),
    )
    _package(
        g,
        "frozen_pizza",
        210,
        478,
        B(c.red, 286, 286, 39),
        B(c.white, 230, 230, 2, z=47),
        rod(c.orange, "z", 3, 212, z=49),
        style="badge",
    )
    _package(
        g,
        "ice_cream_tub",
        211,
        720,
        B(c.mint, 203, 128, 106),
        B(c.white, 214, 137, 12, z=114),
        *rim(c.teal, 214, 137, 8, 7, z=126),
    )
    _package(
        g,
        "sorbet_bars",
        212,
        452,
        B(c.orange, 193, 93, 136),
        *row(6, 29, B(c.white, 18, 67, 6, z=144)),
        style="badge",
    )
    return g.arrange()


def _beverages():
    g = Display("beverage_packs", "supermarket")
    for i, (name, stock, n, m, diam, h, handle) in enumerate(
        (
            ("sparkling_water", c.mint, 3, 2, 66, 122, False),
            ("lemon_soda", c.yellow, 4, 3, 65, 118, False),
            ("tonic_water", c.iron, 4, 1, 57, 138, True),
            ("iced_coffee", c.leather, 2, 2, 62, 107, False),
            ("ginger_ale", c.green, 3, 2, 61, 187, True),
            ("root_beer", c.red, 2, 2, 69, 212, True),
            ("spring_water_pack", c.blue, 4, 2, 78, 247, True),
            ("apple_cider", c.orange, 3, 1, 85, 271, True),
            ("fruit_seltzer", c.purple, 2, 1, 65, 153, False),
            ("energy_drink", c.teal, 4, 2, 51, 162, False),
        )
    ):
        pitch = diam + 4
        w = n * pitch
        d = m * pitch
        bottle = handle and h > 150
        container = c.Stock(
            "glass" if bottle else "steel",
            Finish(stock.finish.rgb, 0.28, 0.05 if bottle else 0.55),
            0.34,
        )
        parts = []
        for j in range(m):
            y = pitch * (j - (m - 1) / 2)
            parts.extend(row(n, pitch, rod(container, "z", h * 0.32, diam, y=y, z=h * 0.68 + 8)))
            if bottle:
                parts.extend(row(n, pitch, rod(c.glass, "z", 40, 32, y=y, z=h + 8)))
                parts.extend(row(n, pitch, rod(c.white, "z", 14, 36, y=y, z=h + 48)))
            else:
                parts.extend(row(n, pitch, rod(c.steel, "z", 4, diam - 4, y=y, z=h + 8)))
        if handle:
            at = h + (62 if h > 150 else 12)
            parts.extend(row(2, w + 10, B(_paper(stock), 8, 39, at + 24 - 4, z=4)))
            parts.extend(row(2, w + 1, B(_paper(stock), 1, 39, 20, z=4)))
            parts.append(B(_paper(stock), w + 18, 39, 9, z=at + 24))
        _package(
            g,
            name,
            301 + i,
            round(n * m * diam**2 * h * 0.00066),
            B(stock, w, d, h * 0.68),
            *parts,
            style="badge",
        )
    return g.arrange()


GROUPS = (_pantry(), _chilled(), _beverages())
