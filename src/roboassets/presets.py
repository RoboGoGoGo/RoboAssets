"""Named stock in millimetres and grams. Dimensions and masses are illustrative.

Round goods use a diameter and height. Rectangular goods use width, depth and
height. The final number controls a family-specific feature, never the ID.
"""

import json
from dataclasses import dataclass
from importlib.resources import files

from . import finishes
from .model import Finish

BLUE = Finish((48, 94, 154), 0.38)
LEAF = Finish((89, 133, 62), 0.57)
PLUM = Finish((109, 51, 87), 0.44)
CLAY = Finish((185, 83, 47), 0.69)
GOLD = Finish((237, 184, 53), 0.44)
MINT = Finish((140, 191, 165), 0.43)
PINK = Finish((216, 141, 137), 0.56)
KRAFT = Finish((183, 140, 92), 0.79)


@dataclass(frozen=True)
class Recipe:
    family: str
    size: tuple
    grams: int
    material: Finish
    feature: int
    product: str
    adjustable: bool = False


PALETTE = {
    **{name.lower(): val for name, val in vars(finishes).items() if isinstance(val, Finish)},
    "blue": BLUE,
    "leaf": LEAF,
    "plum": PLUM,
    "clay": CLAY,
    "gold": GOLD,
    "mint": MINT,
    "pink": PINK,
    "kraft": KRAFT,
}


def records(collection):
    """Read packaged rows in author order, rejecting duplicate IDs before indexing."""
    path = files("roboassets").joinpath("data", collection + ".json")
    seen = set()
    for group in json.loads(path.read_text(encoding="utf-8")):
        for name, *values, finish, feature in group["rows"]:
            if not name.isidentifier() or name in seen:
                raise ValueError(f"Invalid or duplicate {collection} ID {name!r}")
            seen.add(name)
            if not all(type(n) is int and n > 0 for n in values):
                raise ValueError(f"Expected positive dimensions and masses for {name}")
            yield name, group, tuple(values), PALETTE[finish], feature


def facets(group):
    return {
        key: tuple(value) if isinstance(value, list) else value
        for key, value in group["facets"].items()
    }


def _items(collection):
    recipes, tags = {}, {}
    for name, group, values, finish, feature in records(collection):
        family = group["family"]
        recipes[name] = Recipe(family, values[:-1], values[-1], finish, feature, name)
        if "facets" in group and family not in tags:
            tags[family] = facets(group)
    return recipes, tags


RECIPES, FACETS = _items("items")
RETAIL, _ = _items("retail")


@dataclass(frozen=True)
class LabBottle:
    """Nominal catalog dimensions of a capped bottle. Empty mass is estimated."""

    capacity_ml: int
    material: str
    closure_mm: int
    bore_mm: int
    diameter_mm: int
    height_mm: int

    def recipe(self, name):
        # Approximate the empty shell as a thin cylinder with two ends and a lid.
        from math import pi

        d, h, c = self.diameter_mm, self.height_mm, self.closure_mm
        if not 0 < self.bore_mm < c < d or h <= c:
            raise ValueError(f"Invalid lab bottle dimensions for {name}")
        wall = 0.65 + d * 0.009
        density = {"FEP": 2.15, "HDPE": 0.95, "PPCO": 0.90}[self.material]
        grams = round(pi * (density * wall * d * (h + d / 2) + 0.85 * c**2) / 1000)
        color = {"FEP": (214, 225, 228), "HDPE": (236, 233, 214), "PPCO": (221, 227, 219)}[
            self.material
        ]
        return Recipe("lab_bottles", (d, h), grams, Finish(color, 0.38), c, name)


LAB_BOTTLES = {
    name: LabBottle(**values)
    for name, values in json.loads(
        files("roboassets").joinpath("data", "lab_bottles.json").read_text(encoding="utf8")
    ).items()
}
if RETAIL.keys() & LAB_BOTTLES.keys():
    raise ValueError("Duplicate lab bottle ID")
RETAIL.update({name: spec.recipe(name) for name, spec in LAB_BOTTLES.items()})
if RETAIL.keys() & RECIPES.keys():
    raise ValueError("Duplicate retail ID")
RECIPES.update(RETAIL)
