"""Kitchen sets with removable parts. Dimensions in mm, estimated masses in grams."""

from dataclasses import replace

from .construction import (
    Block,
    Design,
    Stock,
    mint,
    porcelain,
    rim,
    row,
    steel,
    teal,
    white,
    wood,
)
from .model import Finish, Site

_BUTTER = Stock("food", Finish((255, 222, 123), 0.66), 0.42)
_ENAMEL = Stock("steel", Finish((38, 82, 112), 0.29), 0.38)
_GRIP = ("grasp", "lift")
_TOP = (0, 0, 1)


def _piece(grams, members, *sites):
    actions = tuple(dict.fromkeys(a for site in sites for a in site.actions))
    return Design("food_storage", "kitchen", actions, grams, tuple(members), (), None, sites)


def _pair(pitch, block, left, right):
    a, b = row(2, pitch, block)
    return replace(a, name=left), replace(b, name=right)


def _bridge(stock, z):
    """Raised pull with a 46 by 22 mm opening."""
    return (
        *row(2, 56, Block(stock, 10, 18, 22, z=z)),
        Block(stock, 66, 18, 12, z=z + 22, name="pull"),
    )


def _butter():
    # The hood lands outside the raised fence with 3 mm clearance on each side.
    yield (
        "butter_dish",
        _piece(
            285,
            [
                Block(porcelain, 184, 98, 8, name="plate"),
                *rim(porcelain, 156, 72, 5, 4, z=8),
                *_pair(194, Block(porcelain, 10, 52, 8), "left", "right"),
            ],
            Site("center", "plate", ("place",), _TOP),
            Site("left", "left", _GRIP),
            Site("right", "right", _GRIP),
        ),
    )
    yield (
        "butter_stick",
        _piece(
            113,
            [
                Block(_BUTTER, 122, 36, 30, name="stick"),
                *row(8, 15, Block(_BUTTER, 14, 36, 2, z=30)),
            ],
            Site("middle", "stick", _GRIP),
        ),
    )
    yield (
        "butter_hood",
        _piece(
            365,
            [
                *rim(porcelain, 172, 88, 44, 5),
                Block(porcelain, 172, 88, 5, z=44, name="roof"),
                Block(wood, 18, 18, 12, z=49, round_axis="z"),
                Block(wood, 32, 32, 14, z=61, name="knob", round_axis="z"),
            ],
            Site("knob", "knob", _GRIP),
            Site("ceiling", "roof", ("cover",), (0, 0, -1)),
        ),
    )


def _lunch():
    # A 4 mm divider leaves a 73 x 124 mm pocket to its right.
    yield (
        "divided_bento",
        _piece(
            215,
            [
                Block(teal, 198, 132, 4, name="floor"),
                *rim(teal, 198, 132, 52, 4, z=4),
                *rim(mint, 198, 132, 6, 4, z=56),
                Block(teal, 4, 124, 46, x=20, z=4, name="divider"),
            ],
            Site("main", "floor", ("fill",), (-38.5 / 99, 0, 1)),
            Site("pocket", "floor", ("insert",), (58.5 / 99, 0, 1)),
            Site("divider", "divider", _GRIP, _TOP),
        ),
    )
    yield (
        "bento_cup",
        _piece(
            54,
            [
                Block(mint, 66, 116, 3, name="floor"),
                *rim(mint, 66, 116, 36, 3, z=3),
                *rim(white, 66, 116, 4, 3, z=39),
                Block(mint, 60, 6, 10, z=39, name="tab"),
            ],
            Site("tab", "tab", _GRIP),
            Site("floor", "floor", ("fill",), (0, -0.5, 1)),
        ),
    )
    yield (
        "bento_lid",
        _piece(
            116,
            [
                *rim(mint, 184, 118, 7, 4),
                Block(white, 202, 136, 4, z=7, name="panel"),
                *row(2, 214, Block(teal, 12, 46, 6, z=7)),
                Block(teal, 52, 16, 14, z=11, name="ridge"),
            ],
            Site("ridge", "ridge", _GRIP),
            Site("seat", "panel", ("cover",), (0, 0, -1)),
        ),
    )


def _steamer():
    # The pot and each basket share the same rim, so more baskets can stack.
    yield (
        "steamer_pan",
        _piece(
            920,
            [
                Block(_ENAMEL, 220, 170, 5, name="floor"),
                *rim(_ENAMEL, 220, 170, 81, 5, z=5),
                *rim(steel, 220, 170, 4, 5, z=86),
                *row(2, 244, Block(_ENAMEL, 24, 68, 8, z=70)),
                *_pair(284, Block(wood, 16, 80, 16, z=66), "left", "right"),
            ],
            Site("left", "left", _GRIP),
            Site("right", "right", _GRIP),
            Site("well", "floor", ("fill",), _TOP),
        ),
    )
    foot = rim(wood, 204, 154, 10, 6)
    lip = rim(steel, 220, 170, 5, 5, z=65)
    slats = list(row(11, 19, Block(wood, 14, 160, 5, z=10)))
    slats[5] = replace(slats[5], name="center")
    yield (
        "steamer_basket",
        _piece(
            420,
            [
                replace(foot[0], name="foot"),
                *foot[1:],
                *rim(wood, 220, 170, 55, 5, z=10),
                *slats,
                replace(lip[0], name="lip"),
                *lip[1:],
            ],
            Site("rim", "lip", _GRIP),
            Site("slat", "center", ("place",), _TOP),
            Site("foot", "foot", ("stack",), (0, 0, -1)),
        ),
    )
    yield (
        "steamer_lid",
        _piece(
            310,
            [
                *rim(wood, 204, 154, 10, 6),
                Block(wood, 224, 174, 8, z=10, name="panel"),
                *row(2, 142, Block(wood, 14, 164, 6, z=18)),
                *_bridge(_ENAMEL, 18),
            ],
            Site("pull", "pull", _GRIP),
            Site("seat", "panel", ("cover",), (0, 0, -1)),
        ),
    )


def designs():
    return dict((*_butter(), *_lunch(), *_steamer()))
