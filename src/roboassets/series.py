"""One definition per product. Legacy size IDs are views of these definitions."""

from collections.abc import Mapping
from dataclasses import dataclass

from .model import Finish
from .presets import FACETS, Recipe, facets, records
from .presets import RECIPES as _BASE


@dataclass(frozen=True)
class Module:
    family: str
    motion: str
    size: tuple
    finish: Finish
    count: int
    width_scale: float = 1.0
    product: str = ""


@dataclass(frozen=True)
class Line:
    name: str
    family: str
    motion: str
    widths: tuple[int, ...]
    dimensions: tuple[int, ...]
    grams: int | None
    finish: Finish
    detail: int

    @property
    def middle(self):
        return self.widths[len(self.widths) // 2]

    def at(self, width):
        if type(width) is not int or not self.widths[0] <= width <= self.widths[-1]:
            raise ValueError(
                f"{self.name} requires an integer width in {self.widths[0]}..{self.widths[-1]} mm"
            )
        if self.grams is None:
            # Hardware and rail spacing depend on the fixture family.
            return Module(
                self.family,
                self.motion,
                (width, *self.dimensions),
                self.finish,
                self.detail,
                width / self.middle,
                self.name,
            )
        scale = width / self.middle
        size = (width, *(round(mm * (0.55 + 0.45 * scale)) for mm in self.dimensions))
        volume = scale ** (3 - len(self.dimensions))
        for new, old in zip(size[1:], self.dimensions, strict=True):
            volume *= new / old
        return Recipe(
            self.family,
            size,
            max(1, round(self.grams * volume)),
            self.finish,
            self.detail,
            self.name,
            adjustable=True,
        )


class Series(Mapping):
    """Keep only rows and small ID references until a particular recipe is requested."""

    def __init__(self, collection, base=None, tags=None):
        self.base = base or {}
        self.lines = {}
        self.aliases = {}
        self.facets = dict(tags or {})
        self.vessels = set()
        for name, group, values, finish, feature in records(collection):
            free = collection == "products"
            family = group["family"]
            if "facets" in group and family not in self.facets:
                self.facets[family] = facets(group)
            if group.get("vessel"):
                self.vessels.add(family)
            widths = tuple(group["widths_mm"])
            if (
                not widths
                or any(type(w) is not int or w <= 0 for w in widths)
                or widths != tuple(sorted(set(widths)))
            ):
                raise ValueError(f"Invalid widths for {name}")
            line = Line(
                name,
                family,
                group.get("motion", "free"),
                widths,
                values[:-1] if free else values,
                values[-1] if free else None,
                finish,
                feature,
            )
            self.lines[name] = line
            for w in widths:
                key = f"{name}_{w}mm"
                if key in self.base or key in self.aliases:
                    raise ValueError(f"Duplicate size ID {key}")
                self.aliases[key] = (line, w)

    def __iter__(self):
        yield from self.base
        yield from self.aliases

    def __len__(self):
        return len(self.base) + len(self.aliases)

    def __contains__(self, key):
        return key in self.base or key in self.aliases

    def __getitem__(self, key):
        if key in self.base:
            return self.base[key]
        line, width = self.aliases[key]
        return line.at(width)


RECIPES = Series("products", _BASE, FACETS)
MODULES = Series("modules")
OPEN = {"mixing_bowls", "ramekins", "planters", "beakers"} | RECIPES.vessels
