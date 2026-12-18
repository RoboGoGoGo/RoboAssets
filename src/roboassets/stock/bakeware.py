"""Open pans and laminated boards. Contact follows the separated rails and slats."""

from ..construction import Block as B
from ..construction import Stock, rim, rod, row, steel, wood
from ..model import Finish
from .parts import grip, rounded, shaped

_walnut = Stock("wood", Finish((111, 65, 43), 0.49, pattern="oak_cross"), 0.54)


def _slats(coat, n, w, d, h, x=0, z=0, *, gap=0):
    step = w / n
    for i in range(n):
        grain = coat if i % 2 == 0 or coat != wood else _walnut
        yield B(grain, step - gap, d, h, x + step * (i + 0.5 - n / 2), 0, z)


def boards(w, d, h, coat, n, line):
    if line in ("cutting_board", "carving_board"):
        # Leave a channel on all four sides between the rim and the block.
        yield from grip(rounded(coat, w, d, 0.747 * h, corner=0.043))
        yield from rim(_walnut, w, d, 0.253 * h, 0.026 * d, z=0.747 * h)
        yield from _slats(coat, n, w - 0.125 * d, 0.875 * d, 0.253 * h, z=0.747 * h)
        if line == "carving_board":
            # A row of meat stops at each end.
            for sign in (-1, 1):
                yield from row(
                    4,
                    0.138 * d,
                    rod(
                        _walnut, "z", 0.281 * h, 0.053 * d, sign * (w / 2 - 0.048 * d), 0, 0.719 * h
                    ),
                    "y",
                )
    elif line in ("cheese_board", "bar_board"):
        # A paddle with a real slot between the shoulders and the end grip.
        reach = 0.227 if line == "cheese_board" else 0.157
        plate = (1 - reach) * w
        yield rounded(
            coat,
            plate,
            d,
            0.829 * h,
            -reach * w / 2,
            corner=0.182 if line == "cheese_board" else 0.055,
        )
        yield from _slats(coat, n, 0.922 * plate, 0.911 * d, 0.171 * h, -reach * w / 2, 0.829 * h)
        for sign in (-1, 1):
            yield B(
                coat,
                (reach + 0.029) * w,
                0.088 * d,
                0.83 * h,
                (0.474 - reach / 2) * w,
                sign * 0.117 * d,
                0.063 * h,
            )
        yield from grip(B(_walnut, 0.06 * w, 0.323 * d, 0.83 * h, 0.47 * w, 0, 0.063 * h))
    elif line == "bread_board":
        yield from grip(rounded(_walnut, w, d, 0.23 * h, corner=0.031))
        yield from rim(coat, w, d, 0.77 * h, 0.061 * d, z=0.23 * h)
        # Lift the slats off the bottom of the crumb tray.
        yield from row(
            2, 0.826 * d, B(_walnut, w - 0.087 * d, 0.061 * d, 0.24 * h, z=0.23 * h), "y"
        )
        yield from _slats(coat, n, w - 0.133 * d, 0.862 * d, 0.53 * h, z=0.47 * h, gap=0.014 * d)
    elif line == "pastry_board":
        # Reversed cleats register against the edge of a counter.
        yield from grip(B(coat, w, d, 0.58 * h, z=0.21 * h))
        yield B(_walnut, w, 0.079 * d, 0.21 * h, 0, -0.46 * d)
        yield B(_walnut, w, 0.079 * d, 0.21 * h, 0, 0.46 * d, 0.79 * h)
        for i in range(1, n):
            yield B(_walnut, 1.5, 0.786 * d, 0.06 * h, w * (i / n - 0.5), 0, 0.745 * h)
    elif line == "sushi_board":
        yield from row(2, 0.677 * w, B(_walnut, 0.086 * w, 0.928 * d, 0.386 * h))
        yield from grip(B(coat, w, d, 0.374 * h, z=0.386 * h))
        yield from _slats(coat, n, w, d, 0.24 * h, z=0.76 * h)
    elif line == "serving_board":
        yield from grip(B(coat, w, d, 0.564 * h))
        yield from _slats(coat, n, 0.846 * w, d, 0.236 * h, z=0.564 * h)
        for sign in (-1, 1):
            yield B(_walnut, 0.077 * w, d, 0.436 * h, sign * 0.4615 * w, 0, 0.564 * h)
    else:
        # Flat slicing board with end stops or a prep board with a hanging slot.
        plate = 0.866 * w if line == "prep_board" else w
        yield from grip(rounded(coat, plate, d, 0.818 * h, (plate - w) / 2, corner=0.084))
        yield from _slats(
            coat, n, plate - 0.111 * d, 0.946 * d, 0.182 * h, (plate - w) / 2, 0.818 * h
        )
        if line == "prep_board":
            yield B(_walnut, 0.056 * w, 0.856 * d, 0.854 * h, 0.472 * w)
            yield from row(2, 0.684 * d, B(coat, 0.107 * w, 0.179 * d, 0.854 * h, 0.405 * w), "y")
        else:
            yield from row(
                2, w - 0.069 * d, B(_walnut, 0.036 * d, 0.803 * d, 0.228 * h, z=0.772 * h)
            )


def baking_trays(w, d, h, coat, n, line):
    ears = line in ("roasting_tray", "lasagna_pan")
    span = 0.804 * w if ears else w
    lip = min(0.158 * h, 0.033 * d)
    wall = 0.573 * lip
    stepped = line in ("sheet_pan", "cookie_tray")
    floor = 0.114 * h if stepped else 0
    foot = 0.106 * h
    if stepped:
        yield from row(n, 0.588 * w, B(steel, 0.144 * w, 0.892 * d, floor))
    yield rounded(coat, span, d, foot, 0, 0, floor, corner=0.028)

    def rail(side):
        return B(
            coat, span - wall, wall, h - floor - 0.47 * lip, 0, side * (d / 2 - 0.5 * lip), floor
        )

    if line == "cookie_tray":
        # The near side has a low lip to slide cookies off the sheet.
        yield from grip(rail(1))
        yield rod(steel, "x", span, lip, 0, -(d - lip) / 2, floor + foot * 0.7)
    else:
        yield from grip(rail(-1), opposite=rail(1))
    for sign in (-1, 1):
        if line != "cookie_tray" or sign > 0:
            yield rod(steel, "x", span, lip, 0, sign * (d - lip) / 2, h - lip)
        if line == "bread_pan":
            # The flange of a deep loaf pan flares out toward its rolled rim.
            yield shaped(
                coat,
                3 * lip,
                d - lip,
                h - 0.4 * lip,
                ((0, 0.318, 1, 0.069, -sign * 0.331, 0), (1, 0.318, 1, 0.069, sign * 0.331, 0)),
                sign * (span / 2 - 1.5 * lip),
            )
        else:
            yield B(coat, wall, d - lip, h - floor - 0.47 * lip, sign * (span - lip) / 2, 0, floor)
        yield rod(steel, "y", d - lip, lip, sign * (span - lip) / 2, 0, h - lip)
        if ears:
            if line == "roasting_tray":
                yield from row(
                    2, 0.331 * d, B(steel, 0.108 * w, lip, lip, sign * 0.441 * w, 0, h - lip), "y"
                )
                yield rod(steel, "y", 0.36 * d, lip, sign * (w - lip) / 2, 0, h - lip)
            else:
                yield rounded(
                    coat,
                    0.119 * w,
                    0.537 * d,
                    0.167 * h,
                    sign * 0.4405 * w,
                    0,
                    0.833 * h,
                    corner=0.356,
                )
        if line == "cake_pan":
            yield rod(steel, "y", 0.933 * d, 0.831 * lip, sign * (w - lip) / 2, 0, 0.254 * h)
    if line in ("grill_pan", "bread_pan", "oven_tray", "roasting_tray"):
        pitch = 0.783 * span / n
        yield from row(
            n, pitch, B(coat, min(0.437 * pitch, lip * 1.85), 0.842 * d, 0.132 * h, z=0.087 * h)
        )
    elif line == "drip_tray":
        for sign in (-1, 1):
            yield B(steel, 0.947 * span, 0.074 * d, 0.46 * h, 0, sign * 0.386 * d, 0.103 * h)
        yield from row(
            n, 0.882 * span / n, B(steel, 0.091 * span, 0.837 * d, 0.124 * h, z=0.561 * h)
        )
    elif line == "brownie_pan":
        yield from row(n, 0.246 * w, B(steel, wall, 0.964 * d, 0.736 * h, z=0.091 * h))
        yield B(steel, 0.976 * w, wall, 0.735 * h, z=0.091 * h)
