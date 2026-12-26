"""Group archived parameter variations for review. Never change IDs or visibility."""

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src/roboassets/data"
GROUPS = ROOT / "studio/data/geometry-groups.json"

# Reviewed branches of collection/packaged.py, countertop.py, bench_tools.py
# and domestic.py. These group existing constructions, not supplier identities.
# For example, the wrong oven on a pizza maker still needs replacement.
FORMS = {
    "appliances160": (
        "waffle griddle",
        "kettle gooseneck",
        "blender bullet",
        "air dual",
        "ice bread",
        "grill fryer",
    ),
    "tools160": ("plier needle channel cutter stripper", "snips shears", "knife snap"),
    "groceries200": (
        "box bar pizza tea capsule",
        "bag pouch sachet",
        "jar shaker tub mill",
        "bottle oil sauce squeeze soda",
    ),
    "bath160": ("mirror tri", "bottle pump spray dropper", "jar balm"),
    "household160": ("bin pedal", "tray rack caddy", "tissue case"),
}
# Known size, colour or label options. Do not merge unrelated scans based
# on surface overlap (e.g. the external drive and a lavender storage cube).
SCAN_VARIANTS = {
    "ecoforms_gp16": (
        "scan_ecoforms_garden_pot_gp16aturquois",
        "scan_ecoforms_plant_container_gp16amocha",
    ),
    "twinlab_whey": tuple(
        "scan_twinlab_100_whey_protein_fuel_" + v
        for v in ("cookies_and_cream", "chocolate", "vanilla")
    ),
}


# The two packaging collections and two domestic collections dispatch some
# forms to the same code even though their product categories differ.
SHARED_FORMS = {
    "bath160/soap": "groceries200/box",
    "bath160/jar": "groceries200/jar",
    "bath160/dispenser": "household160/soap",
    "bath160/tray": "household160/tray",
    "bath160/pedal": "household160/bin",
}


SHARED_BUILDERS = {
    "sauce_pans",
    "box_graters",
    "clipboards",
    "file_sorters",
    "ring_binders",
    "tape_dispensers",
    "usb_hubs",
    "putty_knives",
    "ointment_tubes",
    "pump_bottles",
    "table_paddles",
}


def groups(products=False):
    with (ROOT / "docs/reviews/geometry-product.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["id"] == r["default_id"]]
    if products:
        with (ROOT / "docs/reviews/real-products.csv").open() as stream:
            rows = list(csv.DictReader(stream))
    daily = json.loads((DATA / "daily.json").read_text())
    consumer = {
        row[0]: g["shape"]
        for g in json.loads((DATA / "consumer.json").read_text())
        for row in g["rows"]
    }
    common = {
        (pack, form): forms.split()[0]
        for pack, options in FORMS.items()
        for forms in options
        for form in forms.split()
    }
    scans = {key: group for group, keys in SCAN_VARIANTS.items() for key in keys}
    result = defaultdict(list)
    for row in rows:
        key, source, family = row["id"], row.get("definition"), row["family"]
        if key in daily:
            pack, form = daily[key][:2]
            group = pack + "/" + common.get((pack, form), form)
            group = SHARED_FORMS.get(group, group)
            if group == "household160/brush" and "TOILET" in daily[key][9]:
                group = "bath160/brush"
        elif key in consumer:
            shape = consumer[key]
            group = ("stock/" if shape in SHARED_BUILDERS else "consumer/") + shape
        elif products and family in {
            "cartons",
            "dispensers",
            "jars",
            "pantry_boxes",
            "tins",
            "balls",
        }:
            group = "stock/" + family
        elif source in {"data/products.json", "presets.py", "data/retail.json"}:
            group = "stock/" + family
        elif key in scans:
            group = "scan/" + scans[key]
        elif family in {"roll_stock", "room_floors", "pallets"}:
            group = "stock/" + family
        else:
            continue
        result[group].append(key)
    return {group: sorted(keys) for group, keys in sorted(result.items()) if len(keys) > 1}


if __name__ == "__main__":
    GROUPS.with_name("product-groups.json").write_text(
        json.dumps(groups(products=True), indent=2) + "\n"
    )
    records = groups()
    GROUPS.write_text(json.dumps(records, indent=2) + "\n")
    print(len(records), "groups covering", sum(map(len, records.values())), "entries")
