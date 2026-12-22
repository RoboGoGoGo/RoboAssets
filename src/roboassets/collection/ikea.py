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
            fixtures[name] = family, room, spec
        else:
            rigid[name] = v.family, v.setting, "ikea", name


def fit(v, base):
    """Resize both mesh envelopes and contact geometry, preserving trim materials."""
    if base is None:
        m = Model()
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
