"""Stage release packs from verified local GLBs or an existing release."""

import argparse
import csv
import io
import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import roboassets as ra
from roboassets import captures

ROOT = Path(__file__).resolve().parents[1]


def stage(pack, folder=None):
    release = version("roboassets")
    entries = {item.name: item for item in ra.search()}
    inventory = io.StringIO()
    writer = csv.writer(inventory, lineterminator="\n")
    writer.writerow(
        "id family title author source license x_mm y_mm z_mm estimated_g faces sha256".split()
    )
    rows = []
    dest = ROOT / f"studio/generated/{pack}.zip"
    dest.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(dest, "w") as archive:

        def write(path, data):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)

        for name in captures.PACKS[pack]:
            meta = captures.MODELS[name]
            entry = entries[name]
            asset = ra.load(name)
            native = ra.ggg.dumps(asset, inline=True)
            if ra.ggg.loads(native) != asset:
                raise ValueError(name)
            data = (
                captures.checked(name, (folder / (name + ".glb")).read_bytes())
                if folder
                else captures.visual(name)
            )
            stem = entry.family + "/" + name
            write(stem + ".glb", data)
            write(stem + ".ggg", native)
            size = [round(v * 1000, 3) for v in meta["size"]]
            rows.append(dict(asdict(entry), size=size))
            writer.writerow(
                [
                    name,
                    entry.family,
                    meta["name"],
                    meta["credit"],
                    meta["source"],
                    "CC BY 4.0" if entry.product else "CC0 1.0",
                    *size,
                    meta["grams"],
                    meta["faces"],
                    meta["sha256"],
                ]
            )
        write(
            "index.json", json.dumps({"version": release, "units": "mm", "models": rows}, indent=2)
        )
        write("inventory.csv", inventory.getvalue())
        write("README.txt", (ROOT / "src/roboassets/data/captures.NOTICE.txt").read_bytes())
        write("LICENSE-CONTENT", (ROOT / "LICENSE-CONTENT").read_bytes())
    print(f"Staged {len(rows)} models in {dest}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, help="Local directory containing <id>.glb")
    parser.add_argument("packs", nargs="*", help="Pack IDs, default all")
    args = parser.parse_args()
    for pack in args.packs or captures.PACKS:
        if pack not in captures.PACKS:
            parser.error(f"Unknown pack {pack}")
        stage(pack, args.folder)
