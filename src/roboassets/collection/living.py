"""Living 2000. Each portable assembly pairs ten forms with ten functional options."""

from importlib import import_module

from .living_cases import FIXTURES, fixture
from .living_cases import PACKS as CABINETS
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
                if name in BUILDERS or name in FIXTURES:
                    raise ValueError(name)
                names.append(name)
                DESIGNS[name] = (group, setting, builder.__module__.split(".")[-1], name)
                BUILDERS[name] = (builder, i, j)
        if len(names) != 100 or pack in PACKS:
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
for module in ("living_kitchen", "living_lab", "living_field", "living_home", "living_toys"):
    import_module(f".{module}", __package__)
