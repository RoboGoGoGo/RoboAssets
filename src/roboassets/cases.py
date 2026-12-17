"""Modular storage. Dimensions in mm, positive Y toward the back."""

from dataclasses import replace
from functools import lru_cache

from . import construction as c
from .construction import Block, Motion, feet, rim, row
from .model import Site


@lru_cache(maxsize=8)
def _support(base):
    """Fixed supports end at the underside of a common deck."""
    if base == "feet":
        return feet(c.rubber, 348, 240, 16, 30)
    if base == "sled":
        return (*row(2, 280, Block(c.wood, 32, 274, 26)), *row(2, 280, Block(c.rubber, 24, 241, 5)))
    if base == "pallet":
        return (
            *row(3, 142, Block(c.wood, 31, 263, 51)),
            *row(4, 75, Block(c.wood, 385, 44, 13, 0, 0, 51), "y"),
        )
    if base == "trestle":
        return (
            *feet(c.wood, 350, 239, 237, 27),
            *row(2, 323, Block(c.wood, 27, 187, 29, 0, 0, 45)),
            Block(c.wood, 300, 23, 26, 0, 0, 46),
        )
    if base == "pedestal":
        return (
            Block(c.iron, 316, 236, 19),
            Block(c.steel, 78, 78, 183, 0, 0, 19),
            Block(c.iron, 180, 152, 12, 0, 0, 202),
        )
    if base == "skirt":
        return (*rim(c.wood, 342, 235, 74, 13), *rim(c.iron, 342, 235, 9, 15))
    if base == "rack":
        return (
            *feet(c.iron, 340, 244, 185, 18),
            Block(c.steel, 344, 248, 9, 0, 0, 23),
            *row(2, 240, Block(c.iron, 344, 8, 24, 0, 0, 32), "y"),
        )
    if base == "arch":
        return (
            *row(2, 328, Block(c.wood, 23, 248, 146)),
            Block(c.wood, 306, 24, 62, 0, 85, 84),
            *row(2, 328, Block(c.rubber, 33, 255, 12)),
        )
    raise ValueError(base)


def _insert(record, z):
    _, axis, height, strips, *pins = record
    along = axis == "x"
    end, span = (170, 115) if along else (115, 170)
    start = -end
    for stop, *cuts in strips:
        if not start < stop <= end:
            raise ValueError("Invalid strip")
        if stop < end:
            yield (
                Block(c.white, 4, 230, height, stop, 0, z)
                if along
                else Block(c.white, 340, 4, height, 0, stop, z)
            )
        middle = (start + stop) / 2
        for cut in cuts:
            if not -span < cut < span:
                raise ValueError("Invalid partition")
            yield (
                Block(c.white, stop - start, 4, height, middle, cut, z)
                if along
                else Block(c.white, 4, stop - start, height, cut, middle, z)
            )
        start = stop
    if start != end:
        raise ValueError("Insert does not cover the tray")
    if pins:
        for nx, ny, dx, dy, x, y, d, h in pins[0]:
            for line in row(ny, dy, c.rod(c.teal, "z", h, d, x, y, z), "y"):
                yield from row(nx, dx, line)


def _cover(name, x, y, w, d, z, axis, pivot, grip):
    gx, gy = grip
    return Motion(
        name,
        axis,
        1.66,
        410 * w * d / (356 * 246),
        (
            Block(c.iron, 70, 13, 12, gx, gy, z + 25),
            *row(2, 59, Block(c.brass, 9, 13, 15, gx, gy, z + 10)),
            Block(c.wood, w, d, 10, x, y, z),
        ),
        0.045,
        pivot,
    )


def _doors(access, z):
    if access == "hatch":
        yield _cover("lid", 0, 0, 356, 246, z, (-1, 0, 0), (0, 123, z), (0, -93))
    elif access == "wings":
        for s, link in ((-1, "left"), (1, "right")):
            yield _cover(link, 89.5 * s, 0, 177, 246, z, (0, s, 0), (178 * s, 0, z), (50 * s, 0))
    elif access == "fold":
        for s, link in ((-1, "front"), (1, "back")):
            yield _cover(link, 0, 62 * s, 356, 122, z, (-s, 0, 0), (0, 123 * s, z), (0, 21 * s))
    elif access == "bypass":
        for s, link in ((-1, "left"), (1, "right")):
            x = 89.5 * s
            yield Motion(
                link,
                (s, 0, 0),
                139,
                250,
                (
                    Block(c.iron, 19, 74, 15, s * 31, 0, z + 10),
                    Block(c.wood, 177, 246, 10, x, 0, z),
                ),
                0.34,
            )
    else:
        raise ValueError(access)


@lru_cache(maxsize=32)
def _landing(obstacles):
    """Center of the largest clear square on a 5 mm grid, relative to the floor."""
    import numpy as np

    x, y = np.meshgrid(np.arange(-165, 166, 5), np.arange(-110, 111, 5))
    clearance = np.minimum(170 - abs(x), 115 - abs(y))
    for cx, cy, w, d in obstacles:
        clearance = np.minimum(clearance, np.maximum(abs(x - cx) - w / 2, abs(y - cy) - d / 2))
    i = clearance.argmax()
    return (float(x.flat[i]) / 178, float(y.flat[i]) / 123, 1)


def case(name, kit, finish, *, record):
    insert, base, access = kit.components
    support = _support(base)
    z = max(b.z + b.height for b in support)
    fixed = [*support, Block(c.iron, 380, 270, 12, 0, 0, z)]
    z += 12
    bottom = z + 2 if access == "pullout" else z
    tray = (
        Block(c.teal, 356, 246, 8, 0, 0, bottom, name="floor"),
        *rim(c.teal, 356, 246, 95, 8, z=bottom + 8),
        *_insert(record, bottom + 8),
    )
    if access == "pullout":
        fixed.extend(
            (
                *row(2, 370, Block(c.wood, 10, 264, 108, 0, 0, z)),
                Block(c.wood, 380, 264, 13, 0, 0, z + 108),
                *row(2, 359, Block(c.steel, 2, 238, 13, 0, 0, z + 30)),
                *row(2, 312, Block(c.steel, 8, 241, 2, 0, 0, z)),
            )
        )
        doors = (
            Motion(
                "drawer",
                (0, -1, 0),
                208,
                1450,
                (
                    Block(c.iron, 110, 13, 15, 0, -153, z + 51),
                    *row(2, 95, Block(c.brass, 11, 24, 15, 0, -135, z + 51)),
                    *tray,
                ),
                0.9,
            ),
        )
    else:
        fixed.extend(tray)
        doors = tuple(_doors(access, z + 104))
        if access == "bypass":
            fixed.extend(row(2, 238, Block(c.steel, 356, 8, 1, 0, 0, z + 103), "y"))
        else:
            # The barrel and mounting plates are below the lip so the cover
            # sweeps outward without colliding with the fixed supports.
            for door in doors:
                x, y, _ = door.pivot
                if x:
                    fixed.extend(row(2, 124, c.rod(c.steel, "y", 45, 8, x, 0, z + 96), "y"))
                else:
                    fixed.extend(row(2, 210, c.rod(c.steel, "x", 52, 8, 0, y, z + 96)))

    design = c.Design(kit.family, kit.environment, kit.actions, 0, tuple(fixed), doors, None)
    asset = design.build(name)
    sites = [
        Site(
            j.name,
            next(p.name for p in asset.parts if p.link == j.name),
            ("grasp", "open", "close"),
        )
        for j in doors
    ]
    point = _landing(tuple((b.x, b.y, b.width, b.depth) for b in tray[1:]))
    sites.append(Site("floor", "floor", ("store", "sort"), point))
    return replace(asset, sites=tuple(sites))
