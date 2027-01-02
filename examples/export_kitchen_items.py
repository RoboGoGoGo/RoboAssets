"""Publish full-size model metadata. Keep the kitchen stock index usable on its own."""

import json
from pathlib import Path

from roboassets.collection.tool_contact import TOOLS, contact_mesh
from roboassets.flatware import PRESSED, contact_strips
from roboassets.kitchen_design import ORDER, slots
from roboassets.library import load
from roboassets.model_info import item_info, model_info
from roboassets.object_types import DETAILED_MODELS

DESTINATION = Path(__file__).resolve().parents[1] / "studio/data/kitchen-items.json"
OTHER_MODELS = DESTINATION.with_name("catalog-items.json")
FLATWARE = DESTINATION.with_name("flatware.json")


def flatware():
    """Use the same contact geometry for Studio, native contact and MJCF."""
    result = {}
    for name in PRESSED:
        strips = contact_strips(load(name, fidelity="L1"))
        # Each section lies in a plane perpendicular to the handle.
        # Store just the lower left and upper right corners and their common y.
        result[name] = {
            "strips_mm": [
                (strip[:, [0, 0, 0, 2, 2], [0, 1, 2, 0, 2]] * 1000).round(6).tolist()
                for strip in strips
            ]
        }
    for name in sorted(TOOLS):
        vertices, faces = contact_mesh(name)
        result[name] = {
            "vertices_mm": (vertices * 1000).round(6).ravel().tolist(),
            "faces": faces.ravel().tolist(),
        }
    return result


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
    """Detailed sheets for grouped models outside kitchens. Each ID is published once."""
    return {key: model_info(key) for key in sorted(DETAILED_MODELS - stock.keys())}


if __name__ == "__main__":
    FLATWARE.write_text(json.dumps(flatware(), separators=(",", ":")) + "\n", encoding="utf-8")
    stock = kitchen_items()
    for path, items in ((DESTINATION, stock), (OTHER_MODELS, catalog_items(stock))):
        path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{len(items)} models in {path}")
