"""Six packs of reference-based, portable products. Envelopes in mm, mass in g."""

import json
from importlib.resources import files
from typing import NamedTuple

from .parts import Model, fit_model


class Product(NamedTuple):
    pack: str
    form: str
    width: float
    depth: float
    height: float
    grams: int
    coat: str
    accent: str
    brand: str
    label: str
    variant: str = ""


GROUPS = {
    "appliances160": ("countertop_appliances", "kitchen"),
    "electronics160": ("personal_electronics", "office"),
    "groceries200": ("packaged_groceries", "kitchen"),
    "tools160": ("bench_tools", "workshop"),
    "bath160": ("bathroom_products", "home"),
    "household160": ("household_goods", "home"),
}
MODELS = {
    n: Product(*values)
    for n, values in json.loads(files("roboassets").joinpath("data/daily.json").read_text()).items()
}
PACKS = {pack: tuple(n for n, v in MODELS.items() if v.pack == pack) for pack in GROUPS}
DESIGNS = {n: (*GROUPS[v.pack], "daily", n) for n, v in MODELS.items()}


def recipe(name):
    from . import bench_tools, countertop, domestic, packaged, personal_tech

    v = MODELS[name]
    module = {
        "appliances160": countertop,
        "electronics160": personal_tech,
        "groceries200": packaged,
        "tools160": bench_tools,
        "bath160": packaged,
        "household160": domestic,
    }[v.pack]
    m = Model()
    module.build(m, v)
    return fit_model(m, (v.width, v.depth, v.height), v.grams)
