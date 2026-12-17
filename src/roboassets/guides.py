"""Open linear ways. Separate rails and removable saddles, X along travel."""

from dataclasses import replace

from . import construction as c
from .construction import Block as B
from .construction import rim, rod, row
from .displays import Display
from .model import Site

# (center Y, width) in mm. Same total land width, different bearing surfaces.
WAYS = {
    "flat_way": ((0, 36),),
    "twin_way": ((-24, 18), (24, 18)),
    "triple_way": ((-29, 12), (0, 12), (29, 12)),
    "quad_way": ((-33, 9), (-11, 9), (11, 9), (33, 9)),
    "center_way": ((-35, 8), (0, 20), (35, 8)),
    "edge_way": ((-33, 14), (0, 8), (33, 14)),
}


def _tools():
    yield "anvil", "support", [B(c.steel, 72, 60, 28), B(c.iron, 82, 68, 8, z=28)]
    yield "cradle", "locate", [B(c.steel, 68, 86, 8), *row(2, 62, B(c.brass, 68, 14, 32, z=8), "y")]
    yield "fence", "stop", [B(c.iron, 32, 88, 72), *row(2, 44, B(c.orange, 12, 84, 48, z=20))]
    yield (
        "spindle",
        "rotate",
        [
            rod(c.iron, "z", 32, 75),
            rod(c.steel, "z", 69, 32, z=32),
            rod(c.brass, "z", 16, 20, z=101),
        ],
    )
    yield (
        "idler",
        "guide",
        [
            B(c.steel, 65, 80, 12),
            *row(2, 70, B(c.iron, 55, 10, 54, z=12), "y"),
            rod(c.orange, "y", 60, 44, z=18),
        ],
    )
    yield (
        "wire_guide",
        "route",
        [B(c.teal, 52, 94, 20), *row(6, 16, B(c.iron, 48, 6, 32, z=20), "y")],
    )
    yield (
        "sensor",
        "detect",
        [
            B(c.iron, 55, 78, 75),
            B(c.orange, 47, 63, 12, z=75),
            *row(2, 28, rod(c.glass, "z", 11, 19, z=87)),
        ],
    )
    yield (
        "nozzle",
        "dispense",
        [
            B(c.teal, 80, 80, 36),
            *row(2, 44, rod(c.steel, "z", 28, 32, z=36)),
            *row(2, 44, rod(c.brass, "z", 38, 12, z=64)),
        ],
    )
    yield (
        "turntable",
        "support",
        [
            rod(c.steel, "z", 18, 59),
            rod(c.iron, "z", 13, 124, z=18),
            rod(c.steel, "z", 4, 112, z=31),
        ],
    )
    yield "fork", "lift", [B(c.yellow, 75, 42, 48), *row(2, 58, B(c.yellow, 16, 152, 15, z=48))]
    yield (
        "vacuum_pad",
        "pick",
        [
            rod(c.brass, "z", 35, 26),
            rod(c.rubber, "z", 11, 58, z=35),
            rod(c.iron, "z", 15, 40, z=46),
            rod(c.rubber, "z", 7, 76, z=61),
        ],
    )
    yield "carrier", "store", [B(c.teal, 112, 105, 9), *rim(c.teal, 112, 105, 43, 6, z=9)]


def _range(key, lands):
    group = Display(key + "_slides", "machine_shop")
    group.product(
        key + "_rail",
        3360,
        B(c.iron, 420, 100, 8, name="bed"),
        *(B(c.steel, 420, w, 16, y=y, z=8) for y, w in lands),
        target=("guide", 0, (1, 0, 0)),
    )
    # One millimetre of lateral clearance. Skirts stop 4 mm above the bed.
    skirts = []
    edge = -48
    for y, w in (*lands, (49, 0)):
        stop = y - w / 2 - 1
        skirts.append(B(c.brass, 88, stop - edge, 12, y=(stop + edge) / 2))
        edge = y + w / 2 + 1
    for tool, action, head in _tools():
        index = 0 if tool in ("carrier", "cradle", "wire_guide") else -1
        head[index] = replace(head[index], name="working_face")
        parts = [
            B(c.teal, 96, 96, 12, z=12, name="saddle"),
            *skirts,
            *(replace(b, z=b.z + 24) for b in head),
        ]
        grams = round(
            sum(
                b.width
                * b.depth
                * b.height
                * {"steel": 0.0058, "brass": 0.008}.get(b.stock.material, 0.0012)
                for b in parts
            )
        )
        group.add(
            key + "_" + tool,
            grams,
            None,
            *parts,
            sites=(
                Site("slide", "saddle", ("slide",), (0, 0, -1)),
                Site("tool", "working_face", (action,), (0, 0, 1)),
            ),
        )
    return group.arrange()


GROUPS = tuple(_range(key, lands) for key, lands in WAYS.items())
_DESIGNS = {k: d for g in GROUPS for k, d in g.items.items()}


def _build(name, kit, finish):
    return _DESIGNS[name].build(name, finish)


def kits(kit_type):
    for name, d in _DESIGNS.items():
        key = d.family.removesuffix("_slides")
        part = name.removeprefix(key + "_")
        yield (
            name,
            kit_type(
                d.family, d.environment, d.actions, (key, "slide_" + part), d.materials, _build
            ),
        )
