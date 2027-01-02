"""Evidence for the published presets, independent of simulation fidelity."""

import json
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files

from . import flatware
from . import library as lib
from .collection.ladles import LADLES
from .consumer import CONSUMER
from .glassware import PICARDIE
from .library import Product, product
from .variants import design_for, designs

_DATA = files("roboassets").joinpath("data")
_COMPARISONS = json.loads(_DATA.joinpath("comparisons.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Reference:
    scope: str
    name: str
    source: str


@dataclass(frozen=True)
class Origin:
    """Authorship of the 3D model, independent of reference products and Q grades."""

    kind: str
    creator: str
    source: str
    license: str
    note: str = ""


def _origin(name):
    if name in lib.catalog.captures.MODELS:
        row = lib.catalog.captures.MODELS[name]
        if name.startswith("scan_"):
            return Origin(
                "adapted",
                "Google Research",
                row["source"],
                "CC BY 4.0",
                "© 2020 Google LLC. Converted scan, compressed textures and added a rigid proxy.",
            )
        if name.startswith("prop_"):
            return Origin(
                "adapted",
                "Poly Haven",
                row["source"],
                "CC0 1.0",
                f"Artist credits — {row['credit']}. Repacked mesh and material maps, added a rigid proxy.",
            )
        raise ValueError(f"Missing upstream credit for {name}")
    if name == "rg_mobile_duo":
        return Origin(
            "adapted",
            "RoboGoGoGo",
            "https://github.com/RoboGoGoGo/RoboGoGoGo/blob/5a5dca336cb24af9f3d6c317f37e7f6faa220224/examples/robots/mobile_dual_arm.urdf",
            "Apache-2.0",
            "Adapted robot design and joint coordinates. Exterior geometry by RoboAssets.",
        )
    note = {
        "oven": "Two sliding wire racks with solid support proxies, temperature and timer dials and four hob controls. Gas conversion in furnished kitchens.",
        "sink": "Two quarter-turn valves, swivel spout and strainer. Estimated inlet temperatures and hydraulic flow. No spray or splashing.",
        "microwave": "Screened door, glass tray and physical keypad. Simplified timer and heat load. No food simulation.",
        "dishwasher": "Drop front, two sliding wire racks, spray arm and physical keys. Guided rack loading, rotating spray and accelerated wash, rinse and dry estimates. Continuous rack supports. No detergent or fluid solver.",
    }.get(name, "")
    if name == "refrigerator" or name in lib.refrigerators.DESIGNS:
        note = "Glass shelves with molded supports. Component comparisons only. Fixed shelf positions and simplified cooling."
    if name == "espresso_machine":
        note = "Representative machine with a 1 L slide-out tank, captive twist-lock portafilter and pivoting wand. Metered 40 mL shots with cup and tank interlocks. Guided tank travel. No steam or extraction chemistry."
    if name in ("panda_arm", "mobile_panda"):
        note = "Original geometry. Joint and inertial data adapted from RoboPhysics and robosuite (MIT)."
    return Origin(
        "created", "RoboAssets", "https://github.com/RoboGoGoGo/RoboAssets", "CC BY 4.0", note
    )


@dataclass(frozen=True)
class Quality:
    """Only a direct reference establishes Q1. A similar item never does."""

    grade: str
    kind: str
    group: str
    definition: str
    collection: str
    product_variants: tuple[str, ...]
    references: tuple[Reference, ...]
    origin: Origin


def _group(template):
    daily = lib.catalog.collection.daily.MODELS.get(template.default_id)
    if daily:
        return daily.pack + "/" + daily.form
    variant = lib.catalog.collection.ikea.MODELS.get(template.default_id)
    if variant:
        if variant.basis in lib.catalog.collection.VISUALS:
            return design_for(variant.basis).key
        return "ikea/" + variant.basis
    if template.components:
        # Handles, supports, payloads and interfaces can be exchanged without
        # changing the head, insert, chassis or first mating profile.
        return template.family + "/" + template.components[0]
    return template.key


@lru_cache(maxsize=1)
def _configurations():
    groups = defaultdict(list)
    for t in designs():
        groups[_group(t)].extend(t.preset_ids)
    return {key: tuple(ids) for key, ids in groups.items()}


def configurations(name):
    """Return compatible catalog alternatives, including the input ID."""
    if name not in lib._INDEX and name in lib.imported.rows():
        group = lib.imported.rows()[name]["quality"]["group"]
        return tuple(k for k, v in lib.imported.rows().items() if v["quality"]["group"] == group)
    return _configurations()[_group(design_for(name))]


def _definition(t):
    """Package-relative entry point for the catalog recipe, independent of any retailer."""
    name = t.default_id
    from .collection.scoops import IDEALISK, UPPFYLLD

    if name in lib.TONGS:
        return "collection/" + lib.TONGS[name].__name__.rsplit(".", 1)[1] + ".py"
    if name == lib.OXO_PRESS:
        return "collection/oxo_press.py"
    if name == lib.GARLIC_PRESS:
        return "collection/koncis_press.py"
    if name == lib.TEA_INFUSER:
        return "collection/infuser.py"
    if name in lib.PEELERS:
        return "collection/" + lib.PEELERS[name].__name__.rsplit(".", 1)[-1] + ".py"
    if name in lib.WHISKS:
        return "collection/whisks.py"
    if name == lib.DOUGH_WHISK:
        return "collection/dough_whisk.py"
    if name in lib.WHEELS:
        return "collection/pizza_wheels.py"
    if name in lib.PLANES:
        return "collection/cheese_planes.py"
    if name in PICARDIE:
        return "glassware.py"
    if name == UPPFYLLD:
        return "collection/uppfylld.py"
    if name == IDEALISK:
        return "collection/scoops.py"
    if name in LADLES:
        return "collection/ladles.py"
    if name in lib.workbench.DESIGNS:
        return "workbench.py"
    if name in lib.catalog.captures.MODELS:
        return "data/captures.json"
    if name in lib.catalog.collection.daily.MODELS:
        return "data/daily.json"
    if name in lib.catalog.collection.ikea.MODELS:
        return "data/ikea.json"
    if name in lib.catalog.collection.operate.FIXTURES:
        return "collection/operate.py"
    if name in lib.catalog.collection.craft.FIXTURES:
        return "collection/craft_cases.py"
    if name in lib.catalog.collection.habitat.FIXTURES:
        return "collection/habitat_cases.py"
    if name in lib.catalog.collection.living.FIXTURES:
        return "collection/living_cases.py"
    if name in lib.catalog.collection.originals.FIXTURES:
        return "collection/originals.py"
    if name in lib.catalog.collection.ACCESS200:
        return "collection/access200.py"
    if name in lib.catalog.collection.MOTION200:
        return "collection/motion200.py"
    if name in lib.catalog.collection.DESIGNS:
        return "collection/" + lib.catalog.collection.DESIGNS[name][2] + ".py"
    if name in lib.catalog.KNIVES:
        return "kitchen_knives.py"
    if name in lib.catalog.TEXTURED:
        return "textured_goods.py"
    if name in lib.catalog.PRODUCE:
        return "produce.py"
    if name == "egg":
        return "household.py"
    if name == "salad_tomato":
        return "data/items.json"
    if t.family == "lab_bottles":
        return "data/lab_bottles.json"
    if name in CONSUMER:
        return "data/consumer.json"
    if name in lib.RETAIL:
        return "data/retail.json"
    if t.family == "refrigerators":
        return "refrigerators.py"
    if name in lib.KITS:
        for suffix, path in (
            ("_fleet", "fleet.py"),
            ("_mounts", "mounts.py"),
            ("_slides", "guides.py"),
            ("_adapters", "data/keys.json"),
            ("_heads", "data/heads.json"),
        ):
            if t.family.endswith(suffix):
                return path
        return "data/inserts.json"
    if t.widths_mm:
        return "data/modules.json" if name in lib.MODULES else "data/products.json"
    if name in flatware.PRESSED:
        return "flatware.py"
    if name in lib.DESIGNS:
        return "inventory.py"
    if name in lib.powered.POWERED:
        return "data/powered.json"
    if name in lib.softgoods.SOFT:
        return "data/food.json" if name in lib.softgoods.FOOD else "data/clothing.json"
    if name in lib.FIXTURES:
        return "data/fixtures.json"
    if name in lib.RECIPES:
        return "presets.py"
    return "library.py"


def quality(name):
    """Describe the scope of the evidence, retaining component and variant boundaries."""
    if name not in lib._INDEX and name in lib.imported.rows():
        row = lib.imported.rows()[name]["quality"]
        return Quality(
            row["grade"],
            row["kind"],
            row["group"],
            row["definition"],
            row["collection"],
            (),
            (),
            Origin(**row["origin"]),
        )
    t = design_for(name)
    group = _group(t)
    direct = product(name)
    refs = []

    def add(scope, p):
        if p is not None:
            refs.append(Reference(scope, p.name, p.source))

    def related(scope, key):
        row = _COMPARISONS.get(scope, {}).get(key)
        if row:
            add(scope, Product(**row))

    if t.family in {"produce", "fresh_produce", "soft_food"} or name == "fruit":
        kind = "specimen"
    elif t.components:
        kind = "assembly"
    elif t.widths_mm:
        kind = "adjustable"
    elif t.family in {"room_floors", "wall_sections", "window_bays"}:
        kind = "architecture"
    elif t.family.endswith("_robots") or t.family in {
        "robot_arms",
        "robot_hands",
        "mobile_manipulators",
    }:
        kind = "robot"
    else:
        kind = "model"

    if direct:
        add("product", direct)
    elif name in lib.catalog.captures.MODELS:
        source = lib.catalog.captures.MODELS[name]
        refs.append(Reference("asset", source["name"], source["source"]))
    elif t.default_id != name and t.product:
        add("default size", t.product)
    elif t.family.endswith("_fleet"):
        for scope, key in zip(("chassis", "body"), t.components, strict=True):
            add(scope, product(key))
    else:
        related("specimen", name)
        related("design", t.default_id)
        if name == "sink":
            add(
                "component",
                Product(
                    "Delta Windemere 21996LF two-handle kitchen faucet",
                    "https://s1.img-b.com/faucet.com/mediabase/specifications/delta/120009/delta-21996lf-specification-sheet.pdf",
                ),
            )
        if t.components:
            related("component", t.components[0])
        if not refs:
            related("family", t.family)

    return Quality(
        "Q1" if direct else "Q0",
        kind,
        group,
        _definition(t),
        lib._INDEX[name].collection,
        lib.product_variants(name),
        tuple(refs),
        _origin(name),
    )
