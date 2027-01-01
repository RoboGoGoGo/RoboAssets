"""Give each ingredient a full-size example in the kitchen designer."""

import json
from collections import Counter
from pathlib import Path

import roboassets as ra
from roboassets.fresh import _ITEMS
from roboassets.kitchen_design import ORDER, plan_seed

DESTINATION = Path(__file__).resolve().parents[1] / "studio/data/produce-kitchens.json"


def examples():
    # Use one room per ingredient so comparisons retain the same work surface
    # and surroundings. Vary layouts, sizes, finishes and households between foods.
    result = {}
    templates = Counter()
    plans = Counter()
    # First reserve layouts with a tall fridge shelf for the two largest foods.
    foods = dict.fromkeys(s.food for s in _ITEMS)
    for index, food in enumerate(
        sorted(foods, key=lambda f: f not in ("cantaloupe", "butternut_squash"))
    ):
        sample = next(s for s in _ITEMS if s.food == food)

        # Use each available template before returning to a layout. Once
        # the list of foods outgrows the layouts, prefer a different size.
        # The cyclic tie-break keeps existing links stable as foods append.
        def preference(number, start=17 * index):
            template, _ = ORDER[number]
            return templates[template], plans[number], (number - start) % len(ORDER)

        for number in sorted(range(len(ORDER)), key=preference):
            template, _ = ORDER[number]
            seed = plan_seed(number, 19 + 37 * index)
            recipe = ra.kitchen_recipe(seed, stock="produce", density="cluttered")
            slots = [m for m in ra.specimen_slots(recipe, sample.key) if m["model"] == sample.model]
            if slots:
                templates[template] += 1
                plans[number] += 1
                break
        else:
            raise ValueError(f"Missing kitchen placement for {food}")
        # Prefer an exposed surface when a food also fits in cold storage.
        place = min(slots, key=lambda m: m["support"][1] not in ("slab", "cap"))
        result[food] = {
            "seed": seed,
            "stock": recipe["stock"],
            "density": recipe["density"],
            "slot": place["slot"],
            "swap": place["installed"] != place["model"],
        }
    return result


if __name__ == "__main__":
    rooms = examples()
    DESTINATION.write_text(json.dumps(rooms, indent=2) + "\n")
    print(f"Saved {len(rooms)} kitchen examples")
