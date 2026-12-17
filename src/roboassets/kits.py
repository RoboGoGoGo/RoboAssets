"""Compatible components are indexed by name. Build the selected geometry on demand."""

import json
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from math import prod

from . import construction as c
from .model import Site

_STOCK = {k: v for k, v in vars(c).items() if isinstance(v, c.Stock)}
# Bulk estimates for a member, including voids and compliant brush bundles.
_DENSITY = {
    "steel": 5750,
    "brass": 7600,
    "polymer": 820,
    "wood": 590,
    "rubber": 980,
    "textile": 230,
    "leather": 770,
    "ceramic": 2200,
}


def data(key):
    return json.loads(
        files("roboassets").joinpath("data", key + ".json").read_text(encoding="utf8")
    )


@dataclass(frozen=True)
class Kit:
    family: str
    environment: str
    actions: tuple
    components: tuple
    materials: tuple
    builder: object
    motion: str = "free"
    mechanisms: tuple = ()

    def build(self, name, finish=None):
        return self.builder(name, self, finish)


def free(name, kit, blocks, sites, finish, grip_stock):
    """Compile a single free object and retain the component-local action targets."""
    grams = sum(prod(b.size) * _DENSITY[b.stock.material] * 1000 for b in blocks)
    design = c.Design(kit.family, kit.environment, kit.actions, grams, blocks, (), None)
    asset = design.build(name)
    if finish is not None:
        asset = replace(
            asset,
            parts=tuple(
                replace(p, finish=finish) if p.finish == grip_stock.finish else p
                for p in asset.parts
            ),
        )
    return replace(asset, sites=sites)


def _stock(token):
    return _STOCK[token.partition(":")[0]]


def _blocks(material, w, d, h, start=0, z=0, x=0, n=1, pitch=0):
    axis = material.partition(":")[2] or None
    b = c.Block(_stock(material), w, d, h, x, start + d / 2, z - h / 2, round_axis=axis)
    return c.row(n, pitch, b)


_HEADS = {}
_GRIPS = data("grips")


@lru_cache(maxsize=200)
def _segment(key, grip):
    record = _GRIPS[key] if grip else _HEADS[key]
    index = record[1]
    rows = record[2:] if grip else record[3:]
    groups = [_blocks(*row) for row in rows]
    target = groups[index][len(groups[index]) // 2]
    return tuple(
        replace(b, y=-b.y if grip else b.y, name=("grip" if grip else "tip") if b is target else "")
        for group in groups
        for b in group
    )


def _tool(name, kit, finish):
    head, grip = kit.components
    action, _, offset, *_ = _HEADS[head]
    # The two halves share a flush mounting face at y=0.
    blocks = (*_segment(grip, True), *_segment(head, False))
    sites = (Site("grip", "grip", ("grasp", "lift")), Site("tip", "tip", (action,), offset))
    return free(name, kit, blocks, sites, finish, _stock(_GRIPS[grip][0]))


def _tools():
    for group in data("heads"):
        for head, record in group["heads"].items():
            if head in _HEADS:
                raise ValueError(f"Repeated tool head {head}")
            _HEADS[head] = record
            for grip, handle in _GRIPS.items():
                materials = tuple(sorted({_stock(r[0]).material for r in record[3:] + handle[2:]}))
                yield (
                    head + "_" + grip,
                    Kit(
                        group["family"],
                        group["environment"],
                        tuple(dict.fromkeys(("grasp", "lift", record[0]))),
                        (head, grip),
                        materials,
                        _tool,
                    ),
                )


KITS = dict(_tools())
