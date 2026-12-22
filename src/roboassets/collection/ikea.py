"""Product variants fitted to the saved IKEA US assortment.

Dimensions in mm describe the recipe, before protruding handles on casework.
Rigid mass is estimated in grams. Casework derives its moving masses per link.
"""

import json
from copy import copy
from dataclasses import replace
from importlib.resources import files
from typing import NamedTuple

import numpy as np

from . import assortment
from .motion200 import Bay
from .parts import Model, fit_model


class Variant(NamedTuple):
    family: str
    setting: str
    basis: str
    width: float
    depth: float
    height: float
    grams: int
    finish: str


MODELS = {
    key: Variant(*values)
    for key, values in json.loads(
        files("roboassets").joinpath("data/ikea.json").read_text()
    ).items()
}
_names = tuple(MODELS)
PACKS = {f"ikea{i // 200 + 1:02}": _names[i : i + 200] for i in range(0, len(_names), 200)}


def inventory(rigid, fixtures):
    for name, v in MODELS.items():
        if v.basis in fixtures:
            family, room, design = fixtures[v.basis]
            spec = replace(design, width=v.width, depth=v.depth, height=v.height, finish=v.finish)
            if name == "ikea_40497376":  # RODULF is sold without the desktop.
                spec = replace(spec, style="underframe", stroke=470)
            if name in ("ikea_60574590", "ikea_00574588"):  # EKET
                spec = replace(spec, style="flat", hardware="touch")
            fixtures[name] = family, room, _layout(name, spec)
        else:
            rigid[name] = v.family, v.setting, "ikea", name


def _layout(name, spec):
    """Configure doors and drawer banks for the listed combination."""
    if name in ("ikea_s79555105", "ikea_s29555103", "ikea_s59555106", "ikea_s69442185"):
        small = name == "ikea_s79555105"
        wardrobe = Bay((("pair", 1),), share=3 if small else 2)
        drawers = Bay((("drawer", 1),) * 3, share=2 if small else 1, height=1010)
        bays = (wardrobe, drawers) if small else (wardrobe, drawers, drawers)
        if name == "ikea_s69442185":
            bays = bays[::-1]
        return replace(spec, bays=bays, hardware="edge" if name == "ikea_s69442185" else "knob")
    if name == "ikea_s19297138":
        return replace(spec, bays=(Bay((("mesh", 1),) * 7),))
    if name == "ikea_s29629463":
        return replace(spec, bays=(Bay((("drawer", 1),) * 2),) * 2, hardware="touch")
    if name in ("ikea_s89623401", "ikea_s99623373", "ikea_s59603602"):
        return replace(
            spec,
            bays=(Bay((("pair", 1),)),) * 2,
            base=100 if name == "ikea_s89623401" else 0,
            style="flat",
            hardware="edge" if name == "ikea_s89623401" else "touch",
        )
    if name in ("ikea_s99572745", "ikea_s09572735"):
        tower = Bay((("pair", 1),), share=2)
        media = Bay((("drawer", 1), ("open", 1)), share=2, height=460)
        if name == "ikea_s99572745":
            bays = (tower, media, media, tower)
        else:
            bays = (tower, media, media)
        return replace(spec, bays=bays)
    if name == "ikea_40529235":
        return replace(spec, bays=(Bay((("bypass", 1),)),), style="frame", hardware="knob")
    if name == "ikea_s49581554":
        return replace(spec, bays=(Bay((("glass", 1),)),) * 3, style="frame")
    if name == "ikea_s19581555":
        return replace(spec, style="frame", base=70)
    if name == "ikea_30439476":
        return replace(
            spec,
            bays=(Bay((("open", 1),)), Bay((("bypass", 1),), share=2)),
            base=171,
            style="slats",
        )
    return spec


def fit(v, base):
    """Resize both mesh envelopes and contact geometry, preserving trim materials."""
    if base is None:
        m = Model()
        if v.basis.startswith("device_"):
            from . import ikea_devices

            ikea_devices.build(m, v.basis.removeprefix("device_"), v.finish)
        elif v.basis.startswith("goods_"):
            from . import ikea_goods

            ikea_goods.build(m, v.basis.removeprefix("goods_"), v.finish)
        elif v.basis.startswith("item_"):
            from . import ikea_items

            ikea_items.build(m, v.basis.removeprefix("item_"), v.finish)
        elif v.basis.startswith("detail_"):
            from . import details

            details.build(m, v.basis.removeprefix("detail_"), v.finish)
        else:
            assortment.build(m, v.basis, v.finish)
        primary = None
    else:
        m = copy(base)
        primary = max(m.shapes, key=lambda s: np.prod(s.size)).material
        if primary in ("mirror", "screen", "glass", "leaf", "opal"):
            primary = None
    return fit_model(m, v[3:6], v.grams, primary, v.finish)


def fixture(name, cls, spec):
    """Add stationary accessories outside the standard cabinet footprint."""
    from .housewares import board

    model = cls(spec)
    if name == "ikea_s59417619":  # Center support between the two ALEX drawer units.
        model.cylinder(spec.finish, 0, model.d - 46, 351, 21, 702)
    if name == "ikea_s79548233":  # GRILLSKÄR back panel above the worktop
        for side in (-1, 1):
            board(model, spec.finish, side * 402, model.d - 24, 1337, 42, 42, 844)
        for i in range(6):
            board(model, spec.finish, 0, model.d - 48, 1002 + i * 138, 851, 21, 121)
    if name == "ikea_s69582543":  # Stationary representation of the corner carousel
        model.cylinder("steel", 0, 300, 438, 14, 851)
        for z in (97, 521):
            model.cylinder("white", 0, 300, z, 270, 17)
            model.cylinder("steel", 0, 300, z + 11, 43, 14)
    return model
