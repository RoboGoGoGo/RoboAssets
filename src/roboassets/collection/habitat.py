"""Habitat 2000. Each portable assembly pairs ten forms with ten functional options."""

from importlib import import_module

from . import living
from .habitat_cases import FIXTURES, fixture
from .habitat_cases import PACKS as CABINETS
from .parts import Model

PACKS = dict(CABINETS)
DESIGNS = {}
BUILDERS = {}


def family(pack, group, setting, forms, options):
    def register(builder):
        names = []
        for i, form in enumerate(forms.split()):
            for j, option in enumerate(options.split()):
                name = f"{option}_{form}"
                if (
                    name in BUILDERS
                    or name in FIXTURES
                    or name in living.DESIGNS
                    or name in living.FIXTURES
                ):
                    raise ValueError(name)
                names.append(name)
                DESIGNS[name] = (group, setting, builder.__module__.split(".")[-1], name)
                BUILDERS[name] = (builder, i, j)
        if len(names) != 100 or pack in PACKS or pack in living.PACKS:
            raise ValueError(pack)
        PACKS[pack] = tuple(names)
        return builder

    return register


def recipe(name):
    if name in FIXTURES:
        return fixture(name)
    m = Model()
    builder, i, j = BUILDERS[name]
    builder(m, i, j)
    return m


# Register all portable designs in gallery order.
for module in ("habitat_kitchen", "habitat_electronics", "habitat_work", "habitat_play"):
    import_module(f".{module}", __package__)
