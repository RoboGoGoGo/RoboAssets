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
from .parts import Model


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
            fixtures[name] = family, room, spec
        else:
            rigid[name] = v.family, v.setting, "ikea", name


def fit(v, base):
    """Resize both mesh envelopes and contact geometry, preserving trim materials."""
    if base is None:
        m = Model()
        if v.basis.startswith("detail_"):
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
    centers = np.array([s.center for s in m.shapes])
    half = np.array([s.size for s in m.shapes]) / 2
    extent = (centers + half).max(axis=0) - (centers - half).min(axis=0)
    scale = np.array([v.width, v.depth, v.height]) / extent

    def resize(shape):
        data = shape.data
        size = tuple(shape.size * scale)
        if shape.kind == "box":
            data = (min(data[0] * min(scale), 0.499 * min(size)), *data[1:])
        mat = v.finish if shape.material == primary else shape.material
        return replace(
            shape, size=size, center=tuple(shape.center * scale), material=mat, data=data
        )

    m.shapes = [resize(s) for s in m.shapes]
    m.mass = v.grams
    return m


def fixture(name, cls, spec):
    """Add stationary accessories outside the standard cabinet footprint."""
    from .housewares import board

    model = cls(spec)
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
