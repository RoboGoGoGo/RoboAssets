"""Cutaway room floors. A continuous physical surface under the panel artwork."""

from dataclasses import replace

from . import construction as c
from .construction import Block as B
from .model import Finish, Site

THICKNESS = 72
_concrete = c.Stock("stone", Finish((142, 148, 149), 0.79), 0.63)
_grout = c.Stock("stone", Finish((157, 156, 151), 0.77), 0.61)
_mark = c.Stock("polymer", Finish((239, 169, 62), 0.51), 0.58)


def _stock(rgb, material, pattern="plain"):
    return c.Stock(material, Finish(rgb, 0.62, pattern=pattern), 0.59)


class _Slab(c.Design):
    def build(self, name, finish=None):
        # A robot moving across a seam should never hit an edge between two tiles.
        asset = super().build(name, finish)
        base = asset.parts[0]
        proxy = replace(
            base,
            center=(0, 0, THICKNESS / 2000),
            size=(*base.size[:2], THICKNESS / 1000),
            bevel=0,
            visible=False,
        )
        parts = tuple(
            replace(p, name=p.name if i else "foundation", collision=False, material=None)
            for i, p in enumerate(asset.parts)
        )
        return replace(asset, parts=(proxy, *parts))


def _floor(w, d, substrate, tiles, room):
    return _Slab(
        "room_floors",
        room,
        ("support",),
        0,
        (B(substrate, w, d, 54, name="top"), *tiles),
        (),
        None,
        (Site("surface", "top", ("support",), (0, 0, 1)),),
    )


def _boards(w=6000, d=4800):
    wood = tuple(
        _stock(rgb, "wood", "oak")
        for rgb in ((204, 164, 117), (200, 157, 110), (217, 175, 126), (211, 165, 117))
    )
    for j in range(d // 200):
        start = -w / 2
        i = 0
        while start < w / 2:
            end = min(w / 2, start + (2000 if i else 2000 - 500 * (j % 3)))
            stock = wood[(j * 7 + i * 3 + j // 3) % 4]
            yield B(stock, end - start, 200, 18, (start + end) / 2, -d / 2 + 100 + j * 200, 54)
            start = end
            i += 1


def _tiles(nx, ny, palette, index):
    for i in range(nx):
        for j in range(ny):
            x, y = (2 * i + 1 - nx) * 300, (2 * j + 1 - ny) * 300
            yield B(palette[index(i, j)], 596, 596, 18, x, y, 54)


def _ward_vinyl():
    """Sheet vinyl with a perimeter band and a 1.04 m route to the instrument counter."""
    sheet = _stock((220, 229, 223), "polymer")
    path = _stock((170, 204, 198), "polymer")
    edge = _stock((80, 143, 149), "polymer")
    center = 488
    yield from c.rim(path, 6000, 4800, 18, 176, z=54)
    for side in (-1, 1):
        limit = center + side * 566
        wall = side * 2824
        yield B(sheet, abs(wall - limit), 4448, 18, (limit + wall) / 2, 0, 54)
        yield B(edge, 46, 4448, 18, center + side * 543, 0, 54)
    # Flush transverse strips mark the two ends of the cart route.
    for low, high, stock in (
        (-2224, -1340, sheet),
        (-1340, -1294, edge),
        (-1294, 1256, path),
        (1256, 1302, edge),
        (1302, 2224, sheet),
    ):
        yield B(stock, 1040, high - low, 18, center, (low + high) / 2, 54)


def _lanes(w, d, centers, stock):
    start = -w / 2
    for x in centers:
        yield B(stock, x - 30 - start, d, 18, x=(x - 30 + start) / 2, z=54)
        yield B(_mark, 60, d, 18, x=x, z=54)
        start = x + 30
    yield B(stock, w / 2 - start, d, 18, x=(w / 2 + start) / 2, z=54)


FLOORS = {
    "utility_floor": _floor(
        5400,
        4200,
        _concrete,
        _lanes(5400, 4200, (-713, 713), _stock((140, 163, 156), "stone")),
        "infrastructure",
    ),
    "flat_roof": _floor(
        5600,
        4400,
        _grout,
        (
            B(
                _stock((171, 173, 170), "stone"),
                695,
                1094,
                18,
                (i - 3.5) * 700,
                (j - 1.5) * 1100,
                54,
            )
            for i in range(8)
            for j in range(4)
        ),
        "infrastructure",
    ),
    "ward_vinyl_floor": _floor(
        6000,
        4800,
        _stock((193, 212, 210), "polymer"),
        _ward_vinyl(),
        "clinic",
    ),
    "oak_apartment_floor": _floor(6000, 4800, c.wood, _boards(), "home"),
    "cafe_tile_floor": _floor(
        7200,
        6000,
        _grout,
        _tiles(
            12,
            10,
            (_stock((236, 220, 199), "ceramic"), _stock((188, 208, 202), "ceramic")),
            lambda i, j: (i + j) % 2,
        ),
        "restaurant",
    ),
    "terrazzo_lobby_floor": _floor(
        8400,
        6000,
        _grout,
        _tiles(
            14,
            10,
            (_stock((225, 225, 217), "stone", "stone"), _stock((134, 162, 166), "stone")),
            lambda i, j: int(i in (1, 12) or j in (1, 8)),
        ),
        "lobby",
    ),
    "office_carpet_floor": _floor(
        6000,
        4800,
        c.fabric,
        _tiles(
            10,
            8,
            (_stock((141, 157, 168), "textile"), _stock((133, 147, 158), "textile")),
            lambda i, j: (i // 2 + j) % 2,
        ),
        "office",
    ),
    "workshop_floor": _floor(
        7200,
        6000,
        _concrete,
        _lanes(7200, 6000, (-810, 810), _stock((185, 191, 191), "stone")),
        "workshop",
    ),
    "warehouse_floor": _floor(
        9600,
        7200,
        _concrete,
        _lanes(9600, 7200, (-3220, -1480, 1480, 3220), _stock((165, 176, 183), "stone")),
        "warehouse",
    ),
}


def _parquet():
    stocks = tuple(
        _stock(rgb, "wood", "oak")
        for rgb in ((167, 112, 76), (185, 134, 91), (191, 145, 106), (173, 126, 91))
    )
    for i in range(8):
        for j in range(6):
            for k in range(4):
                offset = (k - 1.5) * 150
                x, y = i * 600 - 2100, j * 600 - 1500
                stock = stocks[(i + j * 3 + k) % 4]
                if (i + j) % 2:
                    yield B(stock, 600, 150, 18, x, y + offset, 54)
                else:
                    yield B(stock, 150, 600, 18, x + offset, y, 54)


def _stone(w, d, size, colors, border):
    stocks = tuple(_stock(rgb, "stone", "stone") for rgb in colors)
    nx, ny = w // size, d // size
    for i in range(nx):
        for j in range(ny):
            edge = min(i, j, nx - i - 1, ny - j - 1)
            index = 2 if edge == border else ((i + 2 * j) % 5 == 1)
            yield B(
                stocks[index],
                size - 3,
                size - 3,
                18,
                (i + 0.5) * size - w / 2,
                (j + 0.5) * size - d / 2,
                54,
            )


_asphalt = _stock((81, 90, 99), "stone", "stone")
_traffic = _stock((239, 239, 224), "polymer")


def _pavement(w, d, stock, marks, room):
    """Cut flush road markings into the top layer, leaving a continuous contact slab."""
    # Coordinates are the four edges of each nonoverlapping marking.
    strips = []
    levels = sorted({-d / 2, d / 2, *(v for _, _, _, low, high in marks for v in (low, high))})
    for lo, hi in zip(levels, levels[1:], strict=False):
        spans = sorted(
            (left, right, paint) for paint, left, right, b, t in marks if b <= lo and hi <= t
        )
        x = -w / 2
        for a, b, paint in [*spans, (w / 2, w / 2, None)]:
            if not (-d / 2 <= lo < hi <= d / 2 and x <= a <= b <= w / 2):
                raise ValueError("Overlapping road markings")
            if a > x:
                strips.append(B(stock, a - x, hi - lo, 18, (a + x) / 2, (hi + lo) / 2, 54))
            if paint:
                strips.append(B(paint, b - a, hi - lo, 18, (a + b) / 2, (hi + lo) / 2, 54))
            x = b
    return _floor(w, d, _concrete, strips, room)


FLOORS.update(
    {
        "studio_oak_floor": _floor(7600, 5600, c.wood, _boards(7600, 5600), "home"),
        "walnut_parquet_floor": _floor(4800, 3600, c.wood, _parquet(), "home"),
        "foyer_stone_floor": _floor(
            3800,
            3000,
            _grout,
            _stone(3800, 3000, 200, ((220, 217, 201), (205, 203, 188), (107, 133, 126)), 1),
            "home",
        ),
        "marine_service_deck": _pavement(
            5400,
            4200,
            _stock((102, 131, 143), "steel"),
            (
                (_mark, -1910, 936, -1600, -1536),
                (_mark, -1910, 936, 463, 527),
                (_mark, -1910, -1846, -1536, 463),
                (_mark, 872, 936, -1536, 463),
                *((_traffic, x, x + 228, -1983, -1799) for x in range(-2440, 2450, 447)),
            ),
            "marine",
        ),
        "reading_room_floor": _floor(
            4800,
            3000,
            c.fabric,
            _tiles(
                8,
                5,
                (_stock((143, 160, 146), "textile"), _stock((159, 177, 158), "textile")),
                lambda i, j: (i + j) % 2,
            ),
            "home",
        ),
        "quarry_kitchen_floor": _floor(
            6000,
            4200,
            _grout,
            _stone(6000, 4200, 300, ((190, 153, 129), (181, 139, 114), (142, 116, 102)), 0),
            "restaurant",
        ),
        "market_tile_floor": _floor(
            7200,
            6000,
            _grout,
            _stone(7200, 6000, 600, ((217, 220, 216), (207, 210, 206), (184, 194, 195)), 0),
            "retail",
        ),
        "aisle_floor": _floor(
            4800,
            3600,
            _grout,
            _stone(4800, 3600, 600, ((224, 223, 210), (215, 213, 200), (136, 169, 165)), 1),
            "retail",
        ),
        "technical_floor": _floor(
            4200,
            3600,
            _grout,
            _tiles(
                7,
                6,
                (_stock((181, 199, 200), "stone"), _stock((167, 183, 184), "stone")),
                lambda i, j: int(i in (0, 6)),
            ),
            "workshop",
        ),
        "transit_paving": _pavement(
            14400,
            10800,
            _asphalt,
            (
                (_stock((187, 177, 164), "stone", "stone"), -7200, 7200, 1810, 5400),
                (_mark, -7200, 7200, 1620, 1780),
                *((_traffic, x, x + 740, -1910, -1780) for x in range(-7040, 5600, 1780)),
                *((_traffic, 6180, 7050, y, y + 261) for y in range(-4850, 1290, 500)),
                (_traffic, -7200, 7200, -5110, -4990),
            ),
            "transport",
        ),
        "dispatch_apron": _pavement(
            14400,
            12000,
            _asphalt,
            (
                *((_traffic, -5350, 2560, y, y + 93) for y in (-3920, -615, 2480, 5490)),
                *((_mark, 3030, 3160, y, y + 802) for y in range(-5230, 5250, 1440)),
                *((_traffic, x, x + 254, -5510, -4520) for x in range(-4970, 2580, 505)),
            ),
            "transport",
        ),
        "freight_apron": _pavement(
            21600,
            13200,
            _concrete,
            (
                *((_mark, x, x + 100, -6600, 6600) for x in (-1506, 750)),
                *((_traffic, 1800, 7130, y, y + 107) for y in (-4430, -1130, 1910, 5180)),
                *((_traffic, x, x + 256, -660, -12) for x in range(-9880, -2030, 505)),
                (_mark, -10500, -2400, -5280, -5160),
                (_mark, -10500, -2400, -1400, -1280),
            ),
            "warehouse",
        ),
    }
)


def _glasshouse():
    # Pavers fall visually between two slotted drainage runs. The support
    # collider stays flat and continuous across the aisles.
    stone = (_stock((187, 181, 162), "stone", "stone"), _stock((194, 187, 170), "stone", "stone"))
    for left, right in ((-3400, -1560), (-1440, 1440), (1560, 3400)):
        n = round((right - left) / 510)
        dx = (right - left) / n
        for i in range(n):
            for j in range(10):
                yield B(
                    stone[(i + j) % 2], dx - 5, 554, 18, left + (i + 0.5) * dx, j * 560 - 2520, 54
                )
    for x in (-1500, 1500):
        yield B(c.iron, 120, 5600, 12, x, 0, 54)
        yield from c.row(80, 70, B(c.steel, 113, 44, 6, x, 0, 66), "y")


FLOORS["glasshouse_floor"] = _floor(6800, 5600, _grout, _glasshouse(), "horticulture")


FLOORS["turning_cell_floor"] = _pavement(
    5600,
    4200,
    _stock((151, 158, 154), "stone", "stone"),
    (
        (_mark, -1890, 935, 755, 813),
        (_mark, 877, 935, -1495, 755),
        (_mark, -711, 877, -1495, -1437),
        (_mark, -711, -653, -1437, -650),
        (_mark, -1890, -653, -650, -592),
        (_mark, -1890, -1832, -592, 755),
        *((_traffic, 1090, 1290, y, y + 54) for y in range(-1740, 962, 333)),
    ),
    "manufacturing",
)
