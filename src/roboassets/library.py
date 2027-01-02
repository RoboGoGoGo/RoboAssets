"""Local, lazy asset lookup by stable ID. Searching never instantiates meshes."""

import json
import re
import unicodedata
from dataclasses import dataclass, replace
from functools import lru_cache, partial
from importlib.resources import files

from . import appliances, catalog, imported, powered, refrigerators, softgoods, workbench, workspace
from .collection.cheese_planes import PLANES
from .collection.dough_whisk import VARDAGEN as DOUGH_WHISK
from .collection.infuser import IDEALISK as TEA_INFUSER
from .collection.koncis_press import KONCIS as GARLIC_PRESS
from .collection.ladles import LADLES
from .collection.oxo_press import OXO as OXO_PRESS
from .collection.peelers import EYE_REMOVERS, PEELERS
from .collection.pizza_wheels import WHEELS
from .collection.scoops import IDEALISK as RELEASE_SCOOP
from .collection.scoops import SCOOPS
from .collection.tongs import TONGS
from .collection.whisks import WHISKS
from .furniture import FIXTURES, build_fixture
from .glassware import PICARDIE
from .inventory import DESIGNS
from .kits import KITS
from .modules import MODULES, build_module
from .object_types import object_type as _object_type
from .presets import RETAIL
from .selection import stock_filter
from .series import OPEN, RECIPES


@dataclass(frozen=True)
class Product:
    """Real-world reference for a model. Dimensions and markings may differ."""

    name: str
    source: str


def _normalize(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = re.sub(r"\b([0-9]+)\s*ml\b", r"\1ml", text)
    return (
        "".join(c for c in text if not unicodedata.combining(c) and c not in "'’")
        .replace("_", " ")
        .replace("-", " ")
    )


_PRODUCTS = {
    name: Product(**row)
    for name, row in json.loads(
        files("roboassets").joinpath("data", "product_names.json").read_text(encoding="utf-8")
    ).items()
}
_PRODUCT_TERMS = {key: _normalize(value.name) for key, value in _PRODUCTS.items()}


def _matches_product(name, term):
    text = _PRODUCT_TERMS.get(name, "")
    # An exact capacity prevents 500 mL queries from matching 1500 mL bottles.
    if term.endswith("ml") and term[:-2].isdigit():
        return term in text.split()
    return term in text


COLLECTIONS = {
    "products": "Real Products",
    "parametric": "Parametric Assets",
    "simulation": "Simulation Components",
}


def _validate_collection(value):
    if value is not None and value not in COLLECTIONS:
        raise ValueError(f"Unknown collection {value!r}. Choose from {tuple(COLLECTIONS)}")


# Reviewed alternate representations. Do not merge by URL (one data sheet can
# list many SKUs), shared components, approximate geometry or product type.
_PRODUCT_GROUPS = (
    ("ketchup_squeeze_bottle", "ketchup"),
    ("ginger_ale_bottle", "ginger_ale"),
    ("baking_soda_box", "baking_soda"),
    ("iced_cupcake", "cupcake"),
)
_ALTERNATES = {name: group for group in _PRODUCT_GROUPS for name in group}


def product_variants(name):
    """All direct examples of the same product line, including package alternatives."""
    if not product(name):
        return ()
    return _ALTERNATES.get(name, (name,))


@dataclass(frozen=True)
class Entry:
    name: str
    family: str
    motion: str
    environment: str | None = None
    interactions: tuple[str, ...] = ()
    materials: tuple[str, ...] = ()
    mechanisms: tuple[str, ...] = ()
    behavior: str | None = None
    components: tuple[str, ...] = ()
    product: Product | None = None

    @property
    def object_type(self) -> str | None:
        """Cross-family catalog label. It implies no physical compatibility."""
        return _object_type(self.name)

    @property
    def width_mm(self) -> int | None:
        """Nominal stocked width. Supplier IDs may also end with a length."""
        line = RECIPES.aliases.get(self.name) or MODULES.aliases.get(self.name)
        return line[1] if line else None

    @property
    def collection(self):
        """Group by construction and use. Keep retail references independently."""
        # Stock widths stay with the same design even at a referenced size.
        if self.width_mm is not None:
            return "parametric"
        if self.components and not self.family.endswith(("_adapters", "_mounts", "_slides")):
            return "parametric"
        # Functional training fixtures and generic instrument models are examples
        # of the mechanism. A comparison SKU does not make them retail replicas.
        if (
            self.behavior
            or self.name in {"keyboard", "mouse", "microwave", "oven", "sink", "lamp"}
            or self.family in _INSTRUMENT_FAMILIES
            and self.name in DESIGNS
            or self.family == "electronics"
            and self.name in RECIPES
        ):
            return "simulation"
        return "products" if self.product else "simulation"


_INSTRUMENT_FAMILIES = frozenset(
    "bench_instruments studio_audio field_meters portable_lighting controller_boards "
    "network_hardware components audio recording_equipment optics home_media "
    "coffee_equipment countertop_machines kitchen_line".split()
)


def _task(name, spec):
    mechanisms = tuple(sorted({"slide" if j.pivot is None else "hinge" for j in spec.drives}))
    return Entry(
        name,
        spec.family,
        spec.motion,
        spec.environment,
        spec.actions,
        spec.materials,
        mechanisms,
        spec.behavior,
    )


_BASE = {
    "cabinet": catalog.storage,
    "drawers": partial(catalog.storage, drawers=3),
    "refrigerator": partial(catalog.storage, appliance=True, height=1.96, finish=catalog.STEEL),
    "table": catalog.table,
    "organizer": catalog.organizer,
    "rack": catalog.rack,
    "sideboard": catalog.sideboard,
    "oven": appliances.oven,
    "microwave": appliances.microwave,
    "dishwasher": appliances.dishwasher,
    "sink": appliances.sink,
    "desk": workspace.desk,
    "lamp": workspace.lamp,
    "chair": workspace.chair,
    "monitor": workspace.monitor,
    "laptop": workspace.laptop,
    "chest": workspace.chest,
}


def _entries():
    for name in catalog.ITEM_KINDS:
        if name in KITS or name in softgoods.SOFT:
            continue
        if name in catalog.captures.MODELS:
            spec = catalog.captures.MODELS[name]
            yield Entry(name, spec["family"], "free", spec["setting"], ("grasp", "place"))
            continue
        if name in catalog.collection.DESIGNS:
            family, setting, _, _ = catalog.collection.DESIGNS[name]
            actions = ("grasp", "place")
            if name in TONGS:
                actions += ("unlock", "squeeze", "pinch", "lock")
            if name in LADLES:
                actions += ("fill", "pour")
            if name in SCOOPS:
                actions += ("scoop",)
                if name == RELEASE_SCOOP:
                    actions += ("eject",)
            if name in WHEELS:
                actions += ("roll",)
            if name in PLANES:
                actions += ("slide",)
            if name in WHISKS:
                actions += ("whisk",)
            if name in PEELERS:
                actions += ("peel",)
            if name in EYE_REMOVERS:
                actions += ("core",)
            if name == OXO_PRESS:
                actions += ("open", "press", "clean")
            if name == GARLIC_PRESS:
                actions += ("open", "press", "remove", "insert")
            if name == TEA_INFUSER:
                actions += ("squeeze", "strain", "dip")
            if name == DOUGH_WHISK:
                actions += ("mix",)
            yield Entry(name, family, "free", setting, actions)
            continue
        if name in catalog.KNIVES:
            yield Entry(name, "kitchen_essentials", "free", "kitchen", ("grasp", "place"))
            continue
        if name in catalog.TEXTURED:
            good = catalog.TEXTURED[name]
            yield Entry(name, good.family, "free", good.setting, ("grasp", "place"))
            continue
        if name in catalog.PRODUCE:
            yield Entry(name, "produce", "free", "kitchen", ("grasp", "place", "sort"))
            continue
        if name in catalog.TURNINGS:
            yield Entry(
                name,
                "turned_parts",
                "free",
                "assembly",
                ("align", "insert", "grasp"),
                (catalog.TURNINGS[name].material,),
            )
            continue
        if name in catalog.VESSELS:
            family, environment, _, stock = catalog.VESSELS[name]
            actions = ("grasp", "fill", "place")
            if name in PICARDIE:
                actions += ("pour",)
            yield Entry(name, family, "free", environment, actions, (stock.material,))
            continue
        if name in catalog.DRINKWARE:
            spec = catalog.DRINKWARE[name]
            yield Entry(
                name,
                "drinkware",
                "free",
                "cafe",
                ("grasp", "fill", "pour") + (("hook",) if spec.handle else ()),
                (spec.material,),
            )
            continue
        if name in DESIGNS:
            yield _task(name, DESIGNS[name])
            continue
        if name in RETAIL and RETAIL[name].family != "pantry_boxes":
            family = RETAIL[name].family
            if family == "lab_bottles":
                yield Entry(
                    name,
                    family,
                    "free",
                    "laboratory",
                    ("grasp", "place", "turn", "lift"),
                    ("polymer",),
                )
                continue
            material = {"bottles": "polymer", "tins": "steel", "jars": "glass"}[family]
            yield Entry(name, family, "free", "retail", ("grasp", "place"), (material,))
            continue
        if name in RECIPES.aliases:
            family = RECIPES.aliases[name][0].family
        else:
            family = RECIPES[name].family if name in RECIPES else "household"
        if family == "mallets":
            from .stock.striking import _design

            yield _task(name, _design(RECIPES[name]))
            continue
        if name in ("egg", "salad_tomato"):
            yield Entry(name, family, "free", interactions=("grasp",))
            continue
        yield Entry(name, family, "free", **RECIPES.facets.get(family, {}))
    for name, (family, room, design) in catalog.collection.ARTICULATED.items():
        yield Entry(
            name,
            family,
            "articulated",
            room,
            ("raise", "lower", "place")
            if getattr(design, "stroke", 0)
            else getattr(design, "interactions", ("open", "close", "pull", "place")),
            mechanisms=design.mechanisms,
        )
    for original in workbench.ORIGINALS:
        yield Entry(
            original.name,
            original.family,
            "articulated",
            original.environment,
            original.interactions,
            original.materials,
            original.mechanisms,
            behavior=original.behavior,
        )
    for name, recipe in refrigerators.DESIGNS.items():
        yield Entry(
            name,
            "refrigerators",
            "articulated",
            "kitchen",
            ("open", "close", "pull", "place"),
            ("steel", "polymer", "glass", "wood")
            if recipe.finish == refrigerators.OAK
            else ("steel", "polymer", "glass"),
            ("hinge", "slide") if recipe.drawers else ("hinge",),
            "refrigerator",
        )
    for name in _BASE:
        fixed = name in ("table", "organizer", "rack", "chair")
        yield Entry(name, "fixtures", "fixed" if fixed else "articulated")
    for name, spec in FIXTURES.items():
        yield Entry(name, spec.family, spec.motion)
    for name, (spec, _) in MODULES.aliases.items():
        yield Entry(name, spec.family, spec.motion, **MODULES.facets.get(spec.family, {}))

    for name, spec in DESIGNS.items():
        if not spec.grams:
            yield _task(name, spec)

    for name, spec in powered.POWERED.items():
        yield powered.entry(name, spec)
    for name, spec in KITS.items():
        yield Entry(
            name,
            spec.family,
            spec.motion,
            spec.environment,
            spec.actions,
            spec.materials,
            spec.mechanisms,
            components=spec.components,
        )

    for name in softgoods.SOFT:
        yield softgoods.entry(name)


ENTRIES = tuple(
    replace(e, product=_PRODUCTS[e.name]) if e.name in _PRODUCTS else e for e in _entries()
)
_INDEX = {}
_BY_TYPE: dict[str, list[Entry]] = {}
for _entry in ENTRIES:
    _INDEX[_entry.name] = _entry
    if _kind := _entry.object_type:
        _BY_TYPE.setdefault(_kind, []).append(_entry)
if len(ENTRIES) != len(_INDEX):
    raise ValueError(
        f"Duplicate catalog names {[e.name for e in ENTRIES if _INDEX[e.name] is not e]}"
    )


@lru_cache(maxsize=1)
def _catalog_statuses():
    return json.loads(files("roboassets").joinpath("data/catalog_status.json").read_text())


def catalog_status(name: str) -> str:
    """Return active or the primary review reason for an extended model."""
    if name not in _INDEX:
        if name in imported.rows():
            return "imported"
        raise KeyError(name)
    return _catalog_statuses().get(name, "unscreened")


@lru_cache(maxsize=1)
def _active_reviews():
    return json.loads(files("roboassets").joinpath("data/active_reviews.json").read_text())


def catalog_review(name: str) -> str | None:
    """Return the primary screening finding independently of catalog visibility."""
    status = catalog_status(name)
    return _active_reviews().get(name) if status == "active" else status


@lru_cache(maxsize=4)
def _scope_ids(scope):
    if scope == "all":
        return _INDEX
    if scope not in ("active", "extended", "archive"):
        raise ValueError("Choose active, extended or all")
    active = scope == "active"
    statuses = _catalog_statuses()
    return frozenset(name for name in _INDEX if (statuses.get(name) == "active") == active)


def product(name: str) -> Product | None:
    """Look up a real product reference by stable preset ID. Legacy IDs may lack one."""
    if name not in _INDEX and name in imported.rows():
        return None
    return _INDEX[name].product


@lru_cache(maxsize=1)
def _imports():
    result = {}
    for name, row in imported.rows().items():
        if name in _INDEX:
            raise ValueError(f"Duplicate catalog ID {name}")
        result[name] = Entry(
            name,
            row["family"],
            row["motion"],
            row["environment"],
            tuple(row["interactions"]),
            tuple(row["materials"]),
            tuple(row["mechanisms"]),
        )
    return result


def _include_imports(scope, source, terms):
    return scope != "active" and (
        scope == "installed"
        or source is not None
        or any(term in ("robocasa", "robocasa365") for term in terms)
    )


def _sources(name):
    if name in _imports():
        return imported.rows()[name]["sources"]
    if name in catalog.captures.MODELS:
        return ("google",) if name.startswith("scan_") else ("polyhaven",)
    return ("robogogogo",) if name == "rg_mobile_duo" else ("roboassets",)


def list_object_types(query="", **filters):
    """Type names present in a search, in alphabetical order. Accepts search() filters."""
    if not query and not filters:
        return tuple(sorted(_BY_TYPE))
    return tuple(sorted({t for e in search(query, **filters) if (t := e.object_type)}))


def search(
    query="",
    *,
    family=None,
    object_type=None,
    motion=None,
    width_mm=None,
    max_size_mm=None,
    grasp_mm=None,
    clear_pad_path=False,
    max_mass_g=None,
    environment=None,
    interaction=None,
    material=None,
    mechanism=None,
    behavior=None,
    component=None,
    collection=None,
    scope="all",
    source=None,
):
    """Filter catalog records before loading geometry. Object types include search-only matches.

    Use installed for release presets plus imports, or select a geometry source.
    Physical filters use stock dimensions in local XYZ, mass of the free body
    and the distance between named opposing grip points. Unmeasured entries
    cannot meet a requested limit. clear_pad_path requires a screened approach
    from above with the 85 mm gripper. Use variants_for() for whole foods.
    """
    fits = stock_filter(max_size_mm, grasp_mm, max_mass_g, interaction, clear_pad_path)
    if object_type is not None:
        object_type = "_".join(_normalize(object_type).split())
    terms = _normalize(query).split()
    installed = _include_imports(scope, source, terms)
    included = _scope_ids("all" if scope == "installed" else scope)
    entries = ENTRIES if object_type is None else _BY_TYPE.get(object_type, ())
    if installed:
        imports = _imports()
        extra = imports.values()
        if object_type is not None:
            extra = (e for e in extra if e.object_type == object_type)
        entries = (*entries, *extra)
        included = set(included).union(imports)

    _validate_collection(collection)
    if motion is not None and motion not in ("free", "fixed", "articulated"):
        raise ValueError("Choose free, fixed or articulated motion")
    if width_mm is not None and (type(width_mm) is not int or width_mm < 1):
        raise ValueError("Select a positive integer series width in mm")
    return tuple(
        e
        for e in entries
        if e.name in included
        and (source is None or source in _sources(e.name))
        and (family is None or e.family == family)
        and (collection is None or e.collection == collection)
        and (motion is None or e.motion == motion)
        and (environment is None or e.environment == environment)
        and (fits is None or fits(e))
        and (mechanism is None or mechanism in e.mechanisms)
        and (component is None or component in e.components)
        and (material is None or material in e.materials)
        and (behavior is None or behavior == e.behavior)
        and (width_mm is None or e.width_mm == width_mm)
        and all(
            term in e.name
            or term in e.family
            or (term in {"fridge", "fridges"} and e.family == "refrigerators")
            or _matches_product(e.name, term)
            or (
                installed
                and e.name in _imports()
                and (term == "robocasa365" or term in _normalize(imported.rows()[e.name]["title"]))
            )
            for term in terms
        )
    )


@lru_cache(maxsize=128)
def load(name, *, fidelity="L0"):
    """Construct a named default asset on demand, sharing recent immutable results."""
    if name not in _INDEX and name in imported.rows():
        if fidelity != "L0":
            raise ValueError("Imported assets have box proxies only")
        return imported.load(name)
    if fidelity == "L3":
        if (
            name in catalog.DRINKWARE
            or name in catalog.VESSELS
            or name in ("cup", "bowl", "tumbler")
            or (name in RECIPES and RECIPES[name].family in OPEN)
        ):
            return replace(load(name, fidelity="L1"), behavior="liquid")
        if name in (
            "washcloth",
            "hand_towel",
            "bath_towel",
            "kitchen_towel",
            "napkin",
            "pillowcase",
            "tea_cloth",
            "dishcloth",
            "bath_mat",
        ):
            return replace(load(name), behavior="sheet")
        if name in softgoods.CLOTHING:
            return replace(load(name), behavior="sheet")
        if name == "sponge" or name in softgoods.FOOD:
            return replace(load(name), behavior="foam")
        raise ValueError("No coupled model for this asset")
    if fidelity == "L2":
        from .collection.scoops import IDEALISK, release_rig

        if name in WHEELS:
            from .collection.pizza_wheels import rolling_rig

            return rolling_rig(name)
        if name in TONGS:
            return TONGS[name].squeeze_rig()
        if name == OXO_PRESS:
            from .collection.oxo_press import press_rig

            return press_rig()
        if name == GARLIC_PRESS:
            from .collection.koncis_press import press_rig

            return press_rig()
        if name == TEA_INFUSER:
            from .collection.infuser import squeeze_rig

            return squeeze_rig()
        if name in PEELERS:
            return PEELERS[name].swivel_rig()
        if name == IDEALISK:
            return release_rig()
        if name in workbench.INDEX:
            behavior = workbench.INDEX[name].behavior
            if not behavior:
                raise ValueError("No functional behavior for this asset")
            return replace(load(name), behavior=behavior)
        if name in refrigerators.DESIGNS:
            return replace(load(name), behavior="refrigerator")
        if name in MODULES:
            return build_module(name, fidelity=fidelity)
        if name in powered.POWERED:
            if name in ("slot_toaster", "espresso_machine"):
                from .dynamics import Drive

                return replace(load(name), behavior="powered", drive=Drive.from_catalog(name))
            return replace(load(name), behavior="powered")
        if name in DESIGNS:
            if not DESIGNS[name].behavior:
                raise ValueError("No functional behavior for this asset")
            return replace(load(name), behavior=DESIGNS[name].behavior)
        return replace(load(name), behavior=name)
    if fidelity == "L1":
        from .solids import detailed

        return detailed(load(name))
    if fidelity != "L0":
        raise ValueError("Unknown fidelity")
    if name not in _INDEX:
        from .robots.equipment import CONFIGURATIONS, equipped

        if name in CONFIGURATIONS:
            return equipped(name).design.build(name)
        raise KeyError(f"Unknown asset {name!r}")
    if name in DESIGNS:
        return DESIGNS[name].build(name)
    if name in KITS:
        return KITS[name].build(name)
    if name in powered.POWERED:
        return powered.build(name)
    if name in MODULES:
        return build_module(name)
    if name in FIXTURES:
        return replace(build_fixture(name), name=name)
    if name in catalog.collection.ARTICULATED:
        return catalog.collection.recipe(name).asset(name)
    if name in workbench.DESIGNS:
        return workbench.DESIGNS[name]()
    if name in refrigerators.DESIGNS:
        return refrigerators.build(name)
    if name in _BASE:
        model = _BASE[name]()
        return model if model.name == name else replace(model, name=name)
    return catalog.item(name)
