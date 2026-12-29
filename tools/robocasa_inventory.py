"""List source files for license review using the installed RoboCasa registry."""

import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

REVISION = "e1e5355827e76b937255d252d053017e9a225bbd"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
PILOT = {
    Path(f"objects/lightwheel/wooden_spoon/WoodenSpoon{i:03d}/model.xml") for i in range(1, 13)
}
ORIGINS = {
    "aigen_objs": ("RoboCasa / Luma AI generation", "Check generation provenance"),
    "objaverse": ("Objaverse 1.0", "Verify original artist and individual license"),
    "lightwheel": ("Lightwheel AI", "Check asset notices"),
}


def inventory(root, categories):
    files = defaultdict(set)
    for name, registries in categories.items():
        for entry in registries.values():
            for path in entry.mjcf_paths:
                files[Path(path).relative_to(root)].add(name)
    for path in (root / "fixtures").rglob("model.xml"):
        relative = path.relative_to(root)
        files[relative].add(relative.parts[1])
    for path in (root / "scenes").glob("kitchen_*/*/*.yaml"):
        files[path.relative_to(root)].add(path.parent.name)

    for path, groups in sorted(files.items()):
        area, collection = path.parts[:2]
        status = "Inventory only"
        if area == "objects":
            kind = "object"
            origin, review = ORIGINS[collection]
            if path in PILOT:
                status = "Visual pilot"
        elif area == "fixtures":
            kind = "fixture"
            origin, review = "RoboCasa / Lightwheel fixture pack", "Check asset notices"
        else:
            kind = {"kitchen_layouts": "layout", "kitchen_styles": "style"}[collection]
            origin, review = "RoboCasa team", "Check referenced assets separately"
        yield {
            "source_file": path.as_posix(),
            "kind": kind,
            "categories_or_split": "|".join(sorted(groups)),
            "collection": "RoboCasa365",
            "origin": origin,
            "collection_license": "CC BY 4.0",
            "collection_license_url": LICENSE_URL,
            "item_review": review,
            "status": status,
        }


def main(destination):
    import robocasa
    from robocasa.models.objects.kitchen_object_utils import OBJ_CATEGORIES

    root = Path(robocasa.models.assets_root)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True)
    if revision.strip() != REVISION:
        raise ValueError(f"Expected RoboCasa checkout {REVISION}")
    rows = list(inventory(root, OBJ_CATEGORIES))
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
