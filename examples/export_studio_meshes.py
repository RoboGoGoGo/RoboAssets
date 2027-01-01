"""Pack revised model and layout meshes without rebuilding the offline release."""

import argparse
import gzip
import io
import json
import zlib
from base64 import b64decode
from dataclasses import asdict
from importlib.metadata import version

import trimesh
from export_browser import DOCS, dimensions, encode, joint, pack
from export_sets import _verify, add_instance

import roboassets as ra
from roboassets.collection import DESIGNS
from roboassets.collection.tool_contact import TOOLS
from roboassets.consumer import CONSUMER
from roboassets.exchange import _glb
from roboassets.glassware import PICARDIE
from roboassets.kitchen_surfaces import COUNTERTOP
from roboassets.trim import UPHOLSTERY


def _released(path):
    """Restore the exact previous GLBs, including views shared across models."""
    library = json.loads(gzip.decompress(path.read_bytes()))
    buffers = [zlib.decompress(b64decode(b)) for b in library["buffers"]]
    for row in library["items"]:
        ref = row["file"]
        if isinstance(ref, list):
            block, start, end = ref
            data = buffers[block][start:end]
        else:
            data = zlib.decompress(b64decode(ref))
        chunks = []
        start = shared = 0
        for offset, index in row.pop("shared"):
            end = offset - shared
            chunks.extend((data[start:end], buffers[index]))
            shared += len(buffers[index])
            start = end
        row["file"] = b"".join([*chunks, data[start:]])
        yield row


def build(only=None):
    """Limit a repair to selected models and sets containing them."""
    dest = DOCS / f"studio-meshes-{version('roboassets')}.json.gz"
    names = set(ra.ROAD_IDS) | UPHOLSTERY
    records = [
        {"name": key, "file": _glb(ra.load(key))}
        for key in sorted(names)
        if not only or key in only
    ]
    equipment = {"dishwasher", "microwave", "refrigerator", "oven", "sink"} | COUNTERTOP
    # Core tools are already included at L1 in the offline browser.
    detailed = PICARDIE.keys() | (TOOLS & (DESIGNS.keys() | CONSUMER))
    if only and (unknown := set(only) - (names | equipment | detailed)):
        raise ValueError(f"Not in the Studio mesh overlay {sorted(unknown)}")
    for key in sorted(equipment | detailed):
        if only and key not in only:
            continue
        # Publish the actual open interior and its contacts with the new skin.
        model = ra.load(key, fidelity="L1") if key in detailed else ra.load(key)
        product = ra.product(key)
        records.append(
            {
                "name": key,
                "file": _glb(model),
                "native": encode(ra.ggg.dumps(model, inline=True)),
                "size": dimensions(model.bounds[1] - model.bounds[0]),
                "product": asdict(product) if product else None,
                "joints": [joint(model, j) for j in model.joints],
            }
        )
    # Rooms already carry the current furniture and vehicle meshes in environments.zip.
    for key in ra.SETS:
        places = ra.place_set(key)
        if not any(p.asset.name in (only or (names | detailed)) for p in places):
            continue
        scene = trimesh.Scene()
        for p in places:
            add_instance(scene, p, io.BytesIO(_glb(p.asset)))
        data = scene.export(file_type="glb")
        _verify(data, places)
        records.append({"name": key, "file": data})
    if only:
        updates = {row["name"]: row for row in records}
        combined = {row["name"]: row for row in _released(dest)}
        combined.update(updates)
        records = list(combined.values())
    encoded = json.dumps(pack(records), separators=(",", ":")).encode()
    dest.write_bytes(gzip.compress(encoded, mtime=0))
    print(f"{len(records)} updated Studio meshes in {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only", nargs="+", help="Keep all unrelated model and set downloads byte-identical"
    )
    build(parser.parse_args().only)
