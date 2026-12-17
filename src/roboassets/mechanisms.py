"""Reusable generators for keyed sockets and latch enclosures."""

from .construction import Block as B
from .construction import (
    Motion,
    feet,
    iron,
    orange,
    row,
    rubber,
    steel,
)


def slide(name, axis, stroke, mass, *parts, resistance=0.04):
    return Motion(name, axis, stroke, mass, parts, resistance)


def hinge(name, axis, pivot, angle, mass, *parts, resistance=0.04):
    return Motion(name, axis, angle, mass, parts, resistance, pivot)


def socket(add, name, stock, depth, *slots):
    """Machine a plate around rectangular openings (x, y, width, depth).

    Adjacent slices share faces. Material is omitted even in overlapping cuts.
    The 10 mm backing plate stops the key. A contrasting pad stages loose parts.
    """
    cuts = {-68, 68}
    for x, _y, w, _d in slots:
        cuts.update((x - w / 2, x + w / 2))
    edges = sorted(cuts)
    plate = []
    for a, b in zip(edges[:-1], edges[1:], strict=True):
        x = (a + b) / 2
        start = -55
        for low, high in sorted(
            (y - d / 2, y + d / 2) for cx, y, w, d in slots if abs(cx - x) < w / 2
        ):
            if start < low:
                plate.append(B(stock, b - a, low - start, depth, x, (low + start) / 2, 10))
            start = max(start, high)
        if start < 55:
            plate.append(B(stock, b - a, 55 - start, depth, x, (55 + start) / 2, 10))
    add(
        name,
        0,
        "align insert remove",
        B(iron, 228, 130, 10, 39),
        *plate,
        B(rubber, 74, 97, 5, 111, 0, 10, "top"),
        *feet(steel, 128, 102, 2, 6, 10 + depth),
    )


def enclosure(add, name, w, d, h, stock, door, grams, *inside):
    x = w / 2
    y = -d / 2
    add(
        name,
        0,
        "press release swing store",
        *row(2, h - 18, B(stock, w, d, 18, 0, 0, (h - 18) / 2), "z"),
        B(stock, 18, d, h - 36, 18 / 2 - x, 0, 18),
        B(stock, 59, d, h - 36, x - 29.5, 0, 18),
        B(stock, w - 77, 18, h - 36, -20.5, -y - 9, 18),
        *inside,
        slide("release", (0, 1, 0), 9, 42, B(orange, 35, 24, 31, x - 30, y - 21, h / 2 - 15.5)),
        hinge(
            "door",
            (0, 0, -1),
            (-x + 22, y - 25, 0),
            1.46,
            grams,
            B(steel, 19, 23, 103, x - 109, y - 66, h / 2 - 51.5),
            *row(2, 83, B(steel, 19, 30, 16, x - 109, y - 40, h / 2 - 8), "z"),
            B(door, w - 86, 25, h - 44, -21, y - 12.5, 22),
        ),
        behavior="latched",
    )
