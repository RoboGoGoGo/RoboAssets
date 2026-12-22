"""Find missing products and packaging in a list of object labels."""

import argparse
import re
import unicodedata
from pathlib import Path

import roboassets as ra
from roboassets.collection import daily

FAMILIES = {
    "bottles": "bottle",
    "lab_bottles": "lab bottle",
    "pump_bottles": "pump bottle",
    "jars": "jar",
    "tins": "tin",
    "pantry_boxes": "box",
    "cartons": "carton",
}
PACKAGING = set(
    "bottle squeeze oval flip cap pump trigger spray jar tin box carton pouch bag tube".split()
)
ALIASES = {"can": "tin", "crackers": "cracker", "sprayer": "spray"}


def words(text):
    text = text.casefold().replace("_", " ").replace("cleaning liquid", "cleaner")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c) and c not in "'’")
    return {ALIASES.get(w, w) for w in re.findall(r"[a-z0-9]+", text)} - {"of", "a", "the"}


DAILY_PACKAGING = {
    "squeeze": "squeeze bottle",
    "sauce": "bottle",
    "soda": "tin",
    "can": "tin",
    "oil": "bottle",
    "tub": "jar",
    "dropper": "bottle",
    "pump": "pump bottle",
    "spray": "spray bottle",
    "sachet": "pouch",
    "bar": "box",
    "pizza": "box",
    "tea": "box",
    "capsule": "box",
    "soap": "box",
}


def inventory():
    for design in ra.designs():
        spec = daily.MODELS.get(design.default_id)
        if spec and spec.pack in ("groceries200", "bath160"):
            package = DAILY_PACKAGING.get(spec.form, spec.form)
            if set(package.split()) & PACKAGING:
                yield design.default_id, words(package) | (words(design.product.name) - PACKAGING)
            continue
        if design.family not in FAMILIES:
            continue
        name = design.default_id
        tags = words(name) | words(FAMILIES[design.family])
        if design.product:
            tags.update(words(design.product.name) - PACKAGING)
        if design.family == "bottles" and any(p.name == "trigger" for p in ra.load(name).parts):
            tags.update(("spray", "trigger"))
        yield name, tags


def audit(labels):
    products = dict(inventory())
    for label in labels:
        required = words(label)
        product = required - PACKAGING
        if not product:
            raise ValueError(f"Include the product name in {label!r}")
        related = [name for name, tags in products.items() if product <= tags]
        matches = [name for name in related if required <= products[name]]
        status = "candidate" if matches else "missing package" if related else "missing product"
        yield label, status, matches or related


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", nargs="*")
    parser.add_argument("--file", type=Path, help="One label per line")
    args = parser.parse_args()
    labels = args.labels
    if args.file:
        labels.extend(s.strip() for s in args.file.read_text().splitlines() if s.strip())
    if not labels:
        parser.error("Supply labels or --file")
    try:
        for label, status, names in audit(dict.fromkeys(labels)):
            print(status, label, ", ".join(names), sep="\t")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
