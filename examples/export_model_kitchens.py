"""Map catalog models to full-size examples in Kitchen Designer."""

import json
from collections import Counter, defaultdict
from pathlib import Path
from zlib import crc32

from roboassets.fresh import slot_choices
from roboassets.kitchen_design import DENSITIES, HOUSEHOLDS, ORDER, plan_seed, slots
from roboassets.kitchen_stock import supports
from roboassets.object_types import object_type

DESTINATION = Path(__file__).resolve().parents[1] / "studio/data/model-kitchens.json"


def _example_cycle(offset, key, neighbors):
    """Prefer a household without the selected model elsewhere on this shelf or drawer."""
    first = offset % 1024
    for step in range(HOUSEHOLDS):
        cycle = (first + step) % 1024
        if all(s.pick(cycle % HOUSEHOLDS).asset.name != key for s in neighbors):
            return cycle
    return first


def examples():
    """Prefer an exposed placement shared by as many related models as possible."""
    best = {}
    result = {}
    for number, plan in enumerate(ORDER):
        inventory = slots(*plan)
        surfaces = supports(inventory)
        by_surface = defaultdict(list)
        for slot in inventory:
            if slot.swappable:
                by_surface[surfaces[slot.choices[0].name]].append(slot)
        for slot in inventory:
            if not slot.swappable:
                continue
            name = slot.choices[0].name
            surface = surfaces[name]
            _, part = surface
            level = max(DENSITIES.index("everyday"), slot.minimum)
            neighbors = [s for s in by_surface[surface] if s is not slot and s.minimum <= level]
            # Use the same camera context across the group. A slot's preferred
            # layout and palette are stable if unrelated alternatives appear.
            offset = crc32(name.encode())
            exposure = 0 if part in ("cap", "zone_0") else 1 if part == "top" else 2
            count = Counter(object_type(p.asset.name) for p in slot.choices)
            for p in slot.choices:
                key = p.asset.name
                if slot_choices(p.asset):
                    # A kitchen installs a whole specimen in these positions.
                    # Its example must identify that exact variety.
                    continue
                group = object_type(key)
                rank = (
                    exposure,
                    -count[group] if group else 0,
                    bool(slot.carrier),
                    slot.minimum,
                    name,
                    (number - offset) % len(ORDER),
                )
                if key not in best or rank < best[key]:
                    best[key] = rank
                    result[key] = {
                        "seed": plan_seed(number, _example_cycle(offset, key, neighbors)),
                        "slot": name,
                        "density": DENSITIES[level],
                    }
    return dict(sorted(result.items()))


if __name__ == "__main__":
    pages = examples()
    DESTINATION.write_text(json.dumps(pages, indent=2) + "\n")
    print(f"Saved {len(pages)} catalog model examples")
