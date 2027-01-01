"""Publish metadata for the independent, full-size choices in the kitchen library."""

import json
from pathlib import Path

from roboassets.kitchen_design import ORDER, slots
from roboassets.kitchen_stock import item_info

DESTINATION = Path(__file__).resolve().parents[1] / "studio/data/kitchen-items.json"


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


if __name__ == "__main__":
    metadata = kitchen_items()
    DESTINATION.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"{len(metadata)} kitchen objects in {DESTINATION}")
