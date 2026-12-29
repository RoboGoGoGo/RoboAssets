"""Validate converted geometry and register native assets for Python and Studio."""

import argparse
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from robocasa_inventory import PILOT, PROCEDURAL, catalog_id

from roboassets import ggg

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build/casa"
DATA = ROOT / "src/roboassets/data/imported.json"
PACK = ROOT / "docs/imported-0.21.0.zip"
TITLES = (
    "Notched serving spoon",
    "Round serving spoon",
    "Small spoon with hanging hole",
    "Perforated mixing spoon",
    "Solid mixing spoon",
    "Slotted spoon with pale head",
    "Pasta server",
    "Deep ladle",
    "Flat paddle",
    "Long slotted spoon",
    "Three-tine server",
    "Slotted turner",
)


def entry(row, variants, local):
    name = row["name"]
    file = BUILD / "models" / name
    for ext in ("ggg", "glb", "webp"):
        data = file.with_suffix("." + ext).read_bytes()
        if sha256(data).hexdigest() != row[ext]:
            raise ValueError(f"Bad {ext} digest for {name}")
        if ext == "ggg":
            model = ggg.loads(data)
        if ext == "glb":
            gltf = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
            if any(
                gltf["asset"]["extras"][k] != row[k]
                for k in ("creator", "license", "source", "source_file", "changes")
            ):
                raise ValueError(f"Lost attribution for {name}")
            nodes = {node.get("name") for node in gltf["nodes"]}
    if model.name != name or not {p.name for p in model.parts} <= nodes:
        raise ValueError(f"Missing mesh nodes for {name}")
    np.testing.assert_allclose(np.ptp(model.bounds, axis=0), row["size"], atol=2e-6)
    motion = "free" if model.movable else "articulated" if model.joints else "fixed"
    actions = ["place"] if model.movable else []
    if model.sites:
        actions.append("grasp")
    mechanisms = sorted({"hinge" if j.pivot else "slide" for j in model.joints})
    note = f"RoboCasa365 · {row['source_file']}. {row['changes']}"
    if local:
        note += " Local import. Verify the original terms before sharing."
    if variants:
        note += " Same mesh geometry as " + ", ".join(x for x in variants if x != name) + "."
    provider = {"aigen_objs": "luma", "fixture": "lightwheel"}.get(row["provider"], row["provider"])
    title = row["title"]
    if Path(row["source_file"]) in PILOT:
        title = TITLES[int(row["original"][-3:]) - 1]

    return {
        "kind": "model",
        "name": name,
        "title": title,
        "family": row["family"],
        "category": row["category"],
        "supplement": "imported",
        "local": local,
        "sources": ["robocasa", provider],
        "motion": motion,
        "environment": "home",
        "size": [round(x * 1000, 4) for x in row["size"]],
        "materials": [],
        "mechanisms": mechanisms,
        "interactions": actions,
        "behavior": None,
        "components": [],
        "codes": [],
        "digests": {k: row[k] for k in ("glb", "ggg", "webp")},
        "quality": {
            "grade": "Q0",
            "kind": "model",
            "group": row["family"] + "/" + (variants[0] if variants else name),
            "definition": "build/casa/index.json" if local else "data/imported.json",
            "collection": "simulation",
            "product_variants": [],
            "references": [],
            "added_batch": 74,
            "status": "imported",
            "mass": sum(p.mass for p in model.parts) * 1000 or None,
            "colliders": len(model.parts),
            "sites": len(model.sites),
            "annotation": None,
            "origin": {
                "kind": "adapted",
                "creator": row["creator"],
                "source": row["source"],
                "license": row["license"],
                "note": note,
            },
        },
    }


def install(release=False):
    rows = [json.loads(line) for line in (BUILD / "report.jsonl").read_text().splitlines()]
    if len(rows) != 3786 or len({r["source_file"] for r in rows}) != len(rows):
        raise ValueError("Incomplete or duplicate source records")
    if {Path(r["source_file"]) for r in rows if "error" in r} != PROCEDURAL:
        raise ValueError("Unexpected conversion failures. Check report.jsonl")
    groups = defaultdict(list)
    for row in rows:
        if "error" not in row:
            if row["name"] != catalog_id(Path(row["source_file"])):
                raise ValueError("Mismatched source and catalog ID")
            groups[row["geometry"]].append(row["name"])
    if len({name for group in groups.values() for name in group}) != sum(map(len, groups.values())):
        raise ValueError("Duplicate imported ID")
    bundled, local = [], []
    for row in rows:
        if "error" in row:
            print(row["source_file"], row["error"])
            continue
        group = groups[row["geometry"]]
        approved = Path(row["source_file"]) in PILOT
        item = entry(row, group if len(group) > 1 else [], not approved)
        (bundled if approved else local).append(item)
    if len(local) != 3772:
        raise ValueError(
            "Unexpected failures. Review report.jsonl before replacing the installed index."
        )
    if len(bundled) != len(PILOT):
        raise ValueError("Incomplete reviewed set")
    if release:
        ledger = json.dumps(bundled, indent=2) + "\n"
        with ZipFile(PACK, "w") as archive:
            archive.writestr(ZipInfo("index.json"), ledger, compress_type=ZIP_DEFLATED)
            for item in bundled:
                for ext in item["digests"]:
                    filename = item["name"] + "." + ext
                    archive.writestr(
                        ZipInfo(filename),
                        (BUILD / "models" / filename).read_bytes(),
                        compress_type=ZIP_DEFLATED,
                    )
        DATA.write_text(ledger)
    tmp = BUILD / "index.tmp"
    tmp.write_text(json.dumps(local, separators=(",", ":")))
    tmp.replace(BUILD / "index.json")
    print(f"{len(bundled)} bundled, {len(local)} local, {len(groups)} geometry hashes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Rebuild the reviewed utensil pack")
    install(parser.parse_args().release)
