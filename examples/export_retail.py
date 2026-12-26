"""Stage the retail supplement for Studio. Finish with npm run previews -- --retail."""

import argparse
import csv
import io
import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

import roboassets as ra
from roboassets import collection
from roboassets.consumer import CONSUMER
from roboassets.exchange import _glb
from roboassets.kitchen_knives import KNIVES
from roboassets.molded import MOLDED
from roboassets.presets import RETAIL
from roboassets.produce import PRODUCE
from roboassets.textured_goods import GOODS as TEXTURED

CREATED = {
    **collection.originals.PACKS,
    **collection.living.PACKS,
    **collection.habitat.PACKS,
    **collection.craft.PACKS,
    **collection.operate.PACKS,
}
PACKS = {**collection.ikea.PACKS, **collection.daily.PACKS, **CREATED}
ROOT = Path(__file__).resolve().parents[1]


def build(*, pack="retail"):
    if __package__:
        from .export_browser import joint
    else:
        from export_browser import joint

    dest = ROOT / f"studio/generated/{pack}.zip"
    dest.parent.mkdir(exist_ok=True)
    rows = []
    names = (
        RETAIL.keys()
        | MOLDED.keys()
        | CONSUMER
        | PRODUCE.keys()
        | TEXTURED.keys()
        | KNIVES.keys()
        | {"egg", "salad_tomato"}
    )
    if pack in PACKS:
        names = set(PACKS[pack])
    elif pack != "retail":
        names = {
            "home200": collection.HOME200.keys(),
            "studio200": collection.STUDIO200.keys() | KNIVES.keys(),
            "spaces200": collection.SPACES200.keys(),
            "objects200": collection.OBJECTS200.keys(),
            "access200": collection.ACCESS200.keys(),
            "motion200": collection.MOTION200.keys(),
        }[pack]
        if len(names) != 200:
            raise ValueError(f"{pack} requires 200 unique IDs")
    with ZipFile(dest, "w") as archive:

        def write(path, data):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)

        for filename in ("LICENSE", "LICENSE-CONTENT"):
            write(filename, (ROOT / filename).read_bytes())
        entries = {entry.name: entry for entry in ra.search()}
        for key in PACKS.get(pack, entries):
            entry = entries[key]
            if entry.name not in names:
                continue
            if not entry.product and pack not in CREATED:
                raise ValueError(f"Missing real product name and source for {entry.name}")
            model = ra.load(entry.name)
            native = ra.ggg.dumps(model, inline=True)
            articulated = entry.motion == "articulated"
            if (
                model.movable == articulated
                or bool(model.joints) != articulated
                or ra.ggg.loads(native) != model
            ):
                raise ValueError(entry.name)
            stem = f"{entry.family}/{entry.name}"
            write(stem + ".glb", _glb(model))
            write(stem + ".ggg", native)
            rows.append(
                dict(
                    **asdict(entry),
                    **({"joints": [joint(model, j) for j in model.joints]} if articulated else {}),
                    size=np.round(np.ptp(model.bounds, axis=0) * 1000, 1).tolist(),
                )
            )
        if names != {r["name"] for r in rows}:
            raise ValueError("Missing retail models")
        if pack != "retail":
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(
                (
                    "number",
                    "category",
                    "id",
                    "product",
                    "source",
                    "x_mm",
                    "y_mm",
                    "z_mm",
                    "estimated_g",
                    "glb",
                    "ggg",
                    "preview",
                )
            )
            for number, row in enumerate(rows, 1):
                label = row["name"]
                family = row["family"]
                stem = f"{family}/{label}"
                grams = round(1000 * sum(p.mass for p in ra.load(label).parts), 2)
                writer.writerow(
                    (
                        number,
                        family,
                        label,
                        row["product"]["name"] if row["product"] else "",
                        row["product"]["source"] if row["product"] else "",
                        *row["size"],
                        grams,
                        stem + ".glb",
                        stem + ".ggg",
                        "previews/" + label + ".webp",
                    )
                )
            write("inventory.csv", output.getvalue().encode())
        write(
            "index.json",
            json.dumps({"version": version("roboassets"), "units": "mm", "models": rows}, indent=2),
        )
        note = (
            "These fixtures have anchored frames and passive joints. Use GGG or the index joint definitions to move the GLB nodes. GLBs alone are at rest. Mass values cover moving links only. Appliance functions are visual."
            if pack
            in (
                "motion200",
                "access200",
                "consoles100",
                "towers100",
                *collection.living.CABINETS,
                *collection.habitat.CABINETS,
                *collection.craft.CABINETS,
            )
            else "All items are rigid. GGG uses simplified contact envelopes. Grasp sites are estimates."
        )
        if pack in collection.operate.PACKS:
            note = "Anchored base. Use GGG or index joint definitions for tool and storage travel. GLB is at rest. Estimated masses cover moving links. Workpieces travel with their carriers. Material changes are not simulated."
        if pack == "sewing100":
            note = "GGG includes separate machine controls, supply links and storage. Studio coordinates the needle, wheel and sample fabric. Parts prefixed machine_ move together during setup. Thread and flexible cloth physics are omitted."
        if pack in collection.ikea.PACKS:
            note = "Approximate family models. Sets may show a representative piece. Dimensions and finishes are fitted or estimated. Use GGG for motion where joints are listed. Mass for fixtures covers moving links only."
        if pack in collection.daily.PACKS:
            note = "Original procedural approximations. Product links are references. Labels, dimensions, masses and finishes are estimates. Sets may show a single item. One rigid collision proxy per item."
        origin = "index.json includes a real product name and source for each approximate model.\nPackaging, markings, mass and dimensions may differ from the named product."
        if pack in CREATED:
            origin = "Original RoboAssets geometry. No third-party meshes or branded product matches. Dimensions and masses are design estimates."
        write(
            "README.txt",
            f"RoboAssets {pack} by RoboGoGoGo and contributors. CC BY 4.0.\nhttps://github.com/RoboGoGoGo/RoboAssets\nGLB uses Y up. GGG uses Z up. Both use metres. Index dimensions are in mm.\n{origin} {note}\n",
        )
    print(f"Staged {len(rows)} products in {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    for pack in (
        "studio200",
        "home200",
        "spaces200",
        "objects200",
        "motion200",
        "access200",
        *PACKS,
    ):
        group.add_argument(
            "--" + pack, action="store_const", dest="pack", const=pack, default="retail"
        )
    build(**vars(parser.parse_args()))
