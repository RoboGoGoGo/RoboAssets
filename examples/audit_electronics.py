"""Join the Studio electronics screen to native simulation and visual review records."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from audit_functionality import check

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / "docs/reviews"


def report(path):
    shapes = json.loads((ROOT / "studio/data/electronics-shapes.json").read_text())
    reviews = json.loads((ROOT / "studio/data/electronics-review.json").read_text())
    with (REVIEWS / "electronics-photos.csv").open() as stream:
        pairs = {row["design"] for row in csv.DictReader(stream)}
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    index = {row["id"]: row for row in rows}
    designs = reviews["designs"]
    expected = [e for e in ra.search() if ra.design_for(e.name).default_id in designs]
    if (
        len(index) != len(rows)
        or set(index) != {e.name for e in expected}
        or not set(designs) <= set(index)
        or not pairs <= set(designs)
    ):
        raise ValueError("Incomplete electronics screen or stale design review")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "design",
            "family",
            "status",
            "native",
            "error",
            "operation",
            "actions",
            "boundParts",
            "display",
            "emitters",
            "rotorBlades",
            "triangles",
            "materials",
            "colorMaps",
            "normalMaps",
            "visual",
            "referenceCompared",
            "finding",
            "nextStep",
            "product",
            "source",
            "previewSha256",
            "glbSha256",
            "nativeSha256",
        ]
    )
    with ProcessPoolExecutor(5) as pool:
        for name, design, family, _, _, _, native, error in pool.map(check, expected, chunksize=8):
            item = index[name]
            device = item.get("device", {})
            status = item["status"]
            visual = designs[design]
            if visual == "package" and device:
                raise ValueError(f"Boxed product {name} cannot be operated")
            if native != "pass":
                step = "check physics"
            elif name in shapes:
                if item["glb"] != shapes[name]["glbSha256"] or not item["operation"]:
                    raise ValueError(f"Recheck the shape and controls for {name}")
                step = "repair grasp"
            elif visual == "package":
                step = "packaging only"
            elif visual in {"detail", "reference", "texture", "globe"}:
                step = {
                    "grasp": "repair grasp",
                    "preview": "compare peers",
                    "review": "resolve product review",
                    "active": "inspect close-up",
                }[status]
            elif visual == "original":
                step = "verify task in scene"
            elif visual == "template":
                step = "consolidate variants"
            else:
                step = "review appearance"
            writer.writerow(
                [
                    name,
                    design,
                    family,
                    status,
                    native,
                    error,
                    item["operation"],
                    item["actions"],
                    item["boundParts"],
                    device.get("display", ""),
                    len(device.get("emitters", [])) or int("emitter" in device),
                    len(device.get("rotor", {}).get("blades", [])),
                    item["triangles"],
                    item["materials"],
                    item["colorMaps"],
                    item["normalMaps"],
                    visual,
                    int(design in pairs),
                    reviews["issues"][visual],
                    step,
                    item["product"],
                    item["source"],
                    item["preview"],
                    item["glb"],
                    item["nativeFile"],
                ]
            )


if __name__ == "__main__":
    report(Path(sys.argv[1]))
