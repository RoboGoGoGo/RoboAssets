"""Inspect the released Real Products with individual holds, including retained findings."""

import base64
import csv
import io
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from audit_functionality import check
from audit_geometry_archive import ROOT, check_mesh, studio_data
from PIL import Image
from screen_catalog import EMPTY_DESIGNS, screening_results

import roboassets as ra

CATALOG = ROOT / "studio/public/catalog/0.21.0"


def inspect(args):
    entry, reason = args
    name = entry.name
    packet = json.loads((CATALOG / f"{name}.json").read_bytes())
    raw = base64.b64decode(packet["native"])
    visual = zlib.decompress(base64.b64decode(packet["file"]))
    preview = (CATALOG / f"{name}.webp").read_bytes()
    with Image.open(io.BytesIO(preview)) as image:
        image.load()
        if (
            image.size != (480, 360)
            or image.convert("L").getextrema()[0] == image.convert("L").getextrema()[1]
        ):
            raise ValueError(f"Check preview for {name}")
    model = ra.ggg.loads(raw)
    detailed = ra.simulation_asset(name)
    level = (
        "default" if model == ra.load(name) else "simulation" if model == detailed else "different"
    )
    status, error = check(entry)[-2:]
    return {
        "id": name,
        "family": entry.family,
        "product": entry.product.name,
        "source": entry.product.source,
        "reason": reason,
        "motion": entry.motion,
        "affordances": "|".join(detailed.affordances()),
        "native": status,
        "error": error,
        "packet": level,
        **check_mesh(visual, detailed),
        "glb_sha256": sha256(visual).hexdigest(),
        "native_sha256": sha256(raw).hexdigest(),
        "preview_sha256": sha256(preview).hexdigest(),
    }


def candidates():
    original = screening_results()
    # IKEA and individually reviewed electronic shapes were already Active.
    restored = json.loads((ROOT / "studio/data/electronics-shapes.json").read_text())
    for entry in ra.search(collection="products"):
        if (
            original[entry.name] in {"review", "grasp", "preview"}
            and not entry.product.name.startswith("IKEA ")
            and entry.name not in restored
            and entry.name not in EMPTY_DESIGNS
        ):
            yield entry, original[entry.name]


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(inspect, list(candidates()), chunksize=5))
        if "--studio" in sys.argv:
            path = ROOT / "studio/data/product-checks.json"
            path.write_text(
                json.dumps(studio_data(rows), sort_keys=True, separators=(",", ":")) + "\n"
            )
        for i, row in enumerate(rows):
            if not i:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(row), lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
