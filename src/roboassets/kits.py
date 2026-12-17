"""Compatible components are indexed by name. Build the selected geometry on demand."""

import json
from dataclasses import dataclass, replace
from functools import lru_cache
from importlib.resources import files
from math import prod

from . import construction as c
from . import fleet, guides, mounts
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


_KEYS = data("keys")


def _grid(i):
    return (i % 4 - 1.5) * 20, (i // 4 - 1) * 20


def _socket(code, z):
    # Each cell is either a blind socket with 2 mm side clearance or a closed land.
    slots = set(_KEYS[code])
    blocks = [c.Block(c.blue, 84, 64, 8, 0, 0, z, name="shoulder")]
    blocks.extend(c.row(4, 20, c.Block(c.teal, 84, 4, 18, 0, 0, z + 8), "y"))
    for i in range(12):
        x, y = _grid(i)
        if i not in slots:
            blocks.append(c.Block(c.teal, 16, 16, 18, x, y, z + 8))
        blocks.append(c.Block(c.teal, 4, 16, 18, x - 10, y, z + 8))
        if i % 4 == 3:
            blocks.append(c.Block(c.teal, 4, 16, 18, x + 10, y, z + 8))
    return blocks


def _adapter(name, kit, finish):
    plug, socket = kit.components
    posts = [c.Block(c.brass, 12, 12, 16, *_grid(i), name=f"pin_{i}") for i in _KEYS[plug]]
    sites = (
        Site("grip", "shoulder", ("grasp", "lift")),
        Site("plug", "pin_0", ("align", "insert"), (0, 0, -1)),
        Site("socket", "shoulder", ("receive",), (-30 / 42, -20 / 32, 1)),
    )
    return free(name, kit, posts + _socket(socket, 16), sites, finish, c.teal)


def dock(key):
    """Stationary reference receiver with the same interface as the free adapters."""
    if key not in _KEYS:
        raise ValueError("Unknown key")
    blocks = tuple(_socket(key, 0))
    model = c.Design("receivers", "assembly", ("receive",), 0, blocks, (), None).build(
        key + "_dock"
    )
    return replace(
        model, sites=(Site("socket", "shoulder", ("receive",), (-30 / 42, -20 / 32, 1)),)
    )


def _more():
    from functools import partial

    from .cases import _support, case

    yield from mounts.kits(Kit)
    yield from guides.kits(Kit)
    yield from fleet.kits(Kit)

    for insert, record in data("inserts").items():
        for base in ("feet", "sled", "pallet", "trestle", "pedestal", "skirt", "rack", "arch"):
            for access in ("hatch", "wings", "fold", "bypass", "pullout"):
                parts = (insert, base, access)
                mechanism = "slide" if access in ("pullout", "bypass") else "hinge"
                materials = tuple(
                    sorted(
                        {b.stock.material for b in _support(base)}
                        | {"polymer", "steel", "wood"}
                        | ({"brass"} if access != "bypass" else set())
                    )
                )
                yield (
                    "_".join(parts),
                    Kit(
                        record[0] + "_cases",
                        record[0],
                        ("grasp", "open", "close", "store", "sort"),
                        parts,
                        materials,
                        partial(case, record=record),
                        "articulated",
                        (mechanism,),
                    ),
                )
    for plug in _KEYS:
        for socket in _KEYS:
            yield (
                plug + "_to_" + socket,
                Kit(
                    plug + "_adapters",
                    "assembly",
                    ("grasp", "lift", "align", "insert", "receive"),
                    (plug, socket),
                    ("brass", "polymer"),
                    _adapter,
                ),
            )


for _name, _kit in _more():
    if _name in KITS:
        raise ValueError(f"Duplicate kit name {_name!r}")
    KITS[_name] = _kit
