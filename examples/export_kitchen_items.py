"""Publish full-size model metadata. Keep the kitchen stock index usable on its own."""

import json
from pathlib import Path

from roboassets.kitchen_design import ORDER, slots
from roboassets.model_info import item_info, model_info
from roboassets.object_types import _BY_ID

DESTINATION = Path(__file__).resolve().parents[1] / "studio/data/kitchen-items.json"
OTHER_MODELS = DESTINATION.with_name("catalog-items.json")


def kitchen_items():
    items = {}
    for plan in ORDER:
        for slot in slots(*plan):
            if not slot.swappable:
                continue
            for place in slot.choices + slot.saved_only:
                name = place.asset.name
                if name in items and items[name] != place.asset:
                    raise ValueError(f"Expected one stock configuration for {name}")
                items[name] = place.asset
    return {name: item_info(asset) for name, asset in sorted(items.items())}


def catalog_items(stock):
    """Other grouped models available outside kitchens. Each ID is published once."""
    return {key: model_info(key) for key in sorted(_BY_ID.keys() - stock.keys())}


if __name__ == "__main__":
    stock = kitchen_items()
    for path, items in ((DESTINATION, stock), (OTHER_MODELS, catalog_items(stock))):
        path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(items)} models in {path}")
