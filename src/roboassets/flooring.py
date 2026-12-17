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


def _boards():
    wood = tuple(
        _stock(rgb, "wood", "oak")
        for rgb in ((204, 164, 117), (200, 157, 110), (217, 175, 126), (211, 165, 117))
    )
    for j in range(24):
        start = -3000
        i = 0
        while start < 3000:
            end = min(3000, start + (2000 if i else 2000 - 500 * (j % 3)))
            stock = wood[(j * 7 + i * 3 + j // 3) % 4]
            yield B(stock, end - start, 200, 18, (start + end) / 2, -2300 + j * 200, 54)
            start = end
            i += 1


def _tiles(nx, ny, palette, index):
    for i in range(nx):
        for j in range(ny):
            x, y = (2 * i + 1 - nx) * 300, (2 * j + 1 - ny) * 300
            yield B(palette[index(i, j)], 596, 596, 18, x, y, 54)


def _lanes(w, d, centers, stock):
    start = -w / 2
    for x in centers:
        yield B(stock, x - 30 - start, d, 18, x=(x - 30 + start) / 2, z=54)
        yield B(_mark, 60, d, 18, x=x, z=54)
        start = x + 30
    yield B(stock, w / 2 - start, d, 18, x=(w / 2 + start) / 2, z=54)


FLOORS = {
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
