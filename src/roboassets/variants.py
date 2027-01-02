"""Design-level browsing and immutable, on-demand variants."""

from dataclasses import dataclass, replace
from math import isfinite
from random import Random

from . import catalog, imported
from .library import (
    _INDEX,
    ENTRIES,
    _imports,
    _include_imports,
    _matches_product,
    _normalize,
    _scope_ids,
    _sources,
    _validate_collection,
    load,
    product,
    search,
)
from .model import Finish
from .modules import build_module
from .objects import build_item
from .presets import PALETTE
from .products import vessel
from .series import MODULES, OPEN, RECIPES
from .solids import detailed


@dataclass(frozen=True)
class Template:
    key: str
    family: str
    motion: str
    default_id: str
    widths_mm: tuple[int, ...] = ()
    components: tuple[str, ...] = ()
    heads: tuple[str, ...] = ()

    @property
    def product(self):
        """Real product associated with the default preset, if available."""
        return product(self.default_id)

    @property
    def preset_ids(self):
        """Published IDs in ascending width order, or just the standalone ID."""
        if not self.widths_mm:
            return (self.default_id,)
        lines = self.heads or (self.key.split("/")[1],)
        return tuple(f"{line}_{w}mm" for line in lines for w in self.widths_mm)


_LINES = {
    line.family + "/" + line.name: line
    for source in (RECIPES, MODULES)
    for line in source.lines.values()
}


def _templates():
    for entry in ENTRIES:
        alias = RECIPES.aliases.get(entry.name) or MODULES.aliases.get(entry.name)
        if alias:
            line, width = alias
            if width != line.middle:
                continue
            yield Template(
                f"{line.family}/{line.name}", entry.family, entry.motion, entry.name, line.widths
            )
        else:
            key = f"{entry.family}/{entry.name}"
            if key in _LINES:
                key += "@stock"
            yield Template(key, entry.family, entry.motion, entry.name, components=entry.components)


_TEMPLATES = {t.key: t for t in _templates()}
_BY_NAME = {name: t for t in _TEMPLATES.values() for name in t.preset_ids}
_SHORT = {line.name: key for key, line in _LINES.items()}


def design_for(name):
    """Resolve a published asset ID to its design without building the model."""
    if name not in _BY_NAME and name in _imports():
        entry = _imports()[name]
        return Template(f"{entry.family}/{name}", entry.family, entry.motion, name)
    return _BY_NAME[name]


def designs(
    query="",
    *,
    family=None,
    object_type=None,
    motion=None,
    component=None,
    width_mm=None,
    collection=None,
    scope="all",
    source=None,
):
    """One row per design. A width selects lines that can build that size, including
    intermediate widths. Collections here refer to the design’s default ID.
    Use search(width_mm=...) to look up stocked presets.
    Pass scope="active" for the default Studio library or "extended" for additional models.
    """
    included = _scope_ids("all" if scope == "installed" else scope)
    _validate_collection(collection)
    if width_mm is not None and (type(width_mm) is not int or width_mm < 1):
        raise ValueError("Select a positive integer series width in mm")
    terms = _normalize(query).split()
    if object_type is not None:
        object_type = "_".join(_normalize(object_type).split())
    matches = tuple(
        t
        for t in _TEMPLATES.values()
        if t.default_id in included
        and (source is None or source in _sources(t.default_id))
        and (family is None or t.family == family)
        and (object_type is None or _INDEX[t.default_id].object_type == object_type)
        and (collection is None or _INDEX[t.default_id].collection == collection)
        and (motion is None or t.motion == motion)
        and (component is None or component in t.components)
        and (width_mm is None or (t.widths_mm and t.widths_mm[0] <= width_mm <= t.widths_mm[-1]))
        and all(word in t.key or _matches_product(t.default_id, word) for word in terms)
    )

    if width_mm is None and _include_imports(scope, source, terms):
        entries = search(
            query,
            family=family,
            object_type=object_type,
            motion=motion,
            component=component,
            collection=collection,
            scope=scope,
            source=source,
        )
        # Use the same geometry groups as Studio while retaining individual IDs in search.
        groups = {}
        for entry in entries:
            if entry.name in _imports():
                group = imported.rows()[entry.name]["quality"]["group"]
                groups.setdefault(group, design_for(entry.name))
        matches += tuple(groups.values())

    if scope == "active":
        # Keep the historical lines addressable and expose all matching sizes
        # and head choices on the first matching tool in the default library.
        tools = [t for t in matches if t.family == "mallets"]
        if tools:
            heads = tuple(t.key.split("/")[1] for t in tools)
            return tuple(
                replace(t, heads=heads) if t is tools[0] else t
                for t in matches
                if t.family != "mallets" or t is tools[0]
            )
    return matches


def _positive(value):
    if type(value) not in (int, float) or not isfinite(value) or value <= 0:
        raise ValueError("Expected a positive finite scale")
    return value


def _scale(model, k):
    """Uniform scaling at constant bulk density. Do not inherit measured mass claims."""

    def vec(v):
        return tuple(a * k for a in v)

    parts = tuple(
        replace(
            p,
            center=vec(p.center),
            size=vec(p.size),
            bevel=p.bevel * k,
            profile=tuple(vec(v) for v in p.profile),
            mass=p.mass * k**3,
            mass_source=None,
        )
        for p in model.parts
    )
    joints = tuple(
        replace(
            j,
            handle=vec(j.handle),
            pivot=vec(j.pivot) if j.pivot else None,
            travel=j.travel if j.pivot else j.travel * k,
        )
        for j in model.joints
    )
    radial = model.radial
    if radial:
        radial = replace(
            radial, foot=radial.foot * k, sections=tuple(vec(v) for v in radial.sections)
        )
    return replace(model, parts=parts, joints=joints, radial=radial)


def _rgb(value):
    if isinstance(value, str):
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("Expected #RRGGBB")
        value = tuple(bytes.fromhex(value[1:]))
    return Finish(value).rgb


def customize(model, *, scale=1, color=None, finish=None, part=None):
    """Transform a copy. Appearance changes preserve contact and mass."""
    if _positive(scale) != 1:
        model = _scale(model, scale)
    if color is None and finish is None:
        if part is not None:
            raise ValueError("Select a finish or color")
        return model
    if isinstance(finish, str):
        if finish not in PALETTE:
            raise ValueError(f"Unknown finish {finish!r}")
        finish = PALETTE[finish]
    if finish is not None and not isinstance(finish, Finish):
        raise ValueError("Expected a palette name or Finish")
    visible = [p for p in model.parts if p.visible]
    if part is None:
        # Select the dominant surface by its enclosing box area.
        def area(p):
            x, y, z = p.half
            return x * y + x * z + y * z

        primary = max(visible, key=area).finish
        selected = {p.name for p in visible if p.finish == primary}
    else:
        selected = {p.name for p in visible if p.name == part}
        if not selected:
            raise ValueError(f"Unknown visible part {part!r}")
    rgb = None if color is None else _rgb(color)

    def paint(p):
        surface = finish or p.finish
        return replace(p, finish=surface if rgb is None else replace(surface, rgb=rgb))

    return replace(model, parts=tuple(paint(p) if p.name in selected else p for p in model.parts))


def _product(line, width, fidelity):
    spec = line.at(width)
    name = f"{line.name}_{width}mm"
    if width in line.widths:
        return load(name, fidelity=fidelity)
    if line.grams is None:
        return build_module(name, spec=spec, fidelity=fidelity)
    model = build_item(name, spec=spec)
    if fidelity == "L0":
        return model
    if line.family in OPEN and fidelity == "L3":
        return replace(model, radial=vessel(spec), behavior="liquid")
    if fidelity == "L1":
        return detailed(model, recipe=spec)
    raise ValueError(f"Unsupported fidelity {fidelity!r}")


def create(
    name, *, width_mm=None, scale=1, color=None, finish=None, part=None, fidelity="L0", **dimensions
):
    """Build a design or preset. width_mm overrides a preset within its product line."""
    if name in _SHORT:
        if name not in _BY_NAME:
            name = _SHORT[name]
        elif width_mm is not None:
            raise ValueError(f"Ambiguous stock ID. Use {_SHORT[name]} for this series")
    if width_mm is not None and name in _BY_NAME:
        name = design_for(name).key
    template = _TEMPLATES.get(name)
    key = template.default_id if template else name
    if not template and "/robocasa_" in name:
        _, _, candidate = name.partition("/")
        if candidate in _imports() and design_for(candidate).key == name:
            key = candidate
    if width_mm is not None:
        if name not in _LINES or dimensions or scale != 1:
            raise ValueError("Use width_mm with a product design and no additional scaling")
        model = _product(_LINES[name], width_mm, fidelity)
    elif dimensions:
        if key not in ("refrigerator", "cabinet", "drawers") or dimensions.keys() - {
            "width",
            "depth",
            "height",
            "shelves",
            "hinge",
            "pull_height",
            "drawers",
        }:
            raise ValueError("Unknown dimensions for this design")
        fridge = key == "refrigerator"
        if "drawers" in dimensions and key != "drawers":
            raise ValueError("Choose the drawers design for a drawer bank")
        if key == "drawers":
            dimensions.setdefault("drawers", 3)
            if not dimensions["drawers"]:
                raise ValueError("A drawer bank needs drawers")
        if fridge:
            dimensions.setdefault("height", 1.96)
        model = catalog.storage(
            **dimensions, appliance=fridge, finish=catalog.STEEL if fridge else catalog.TEAL
        )
        if fridge and fidelity == "L2":
            model = replace(model, behavior=key)
        elif fidelity != "L0":
            raise ValueError("Unsupported fixture fidelity")
    else:
        model = load(key, fidelity=fidelity)
    return customize(model, scale=scale, color=color, finish=finish, part=part)


def sample(name, *, count, seed, colors=(), **options):
    """Yield a reproducible stream. Numeric (min,max) options sample uniformly."""
    if type(count) is not int or count < 0 or type(seed) is not int:
        raise ValueError("Expected nonnegative count and integer seed")
    if colors and ("color" in options or isinstance(colors, str)):
        raise ValueError("Choose a color or a palette of colors")
    rng = Random(seed)
    for _ in range(count):
        kw = options.copy()
        for key in sorted(kw):
            if key in (
                "width_mm",
                "drawers",
                "shelves",
                "scale",
                "width",
                "height",
                "depth",
            ) and isinstance(kw[key], tuple):
                low, high = kw[key]
                if low > high:
                    raise ValueError("Invalid sample range")
                kw[key] = (
                    rng.randint(low, high)
                    if key in ("width_mm", "drawers", "shelves")
                    else rng.uniform(low, high)
                )
        if colors:
            kw["color"] = rng.choice(colors)
        yield create(name, **kw)
