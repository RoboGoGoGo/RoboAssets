"""Pack revised model and layout meshes without rebuilding the offline release."""

import gzip
import io
import json
from dataclasses import asdict
from importlib.metadata import version

import trimesh
from export_browser import DOCS, dimensions, encode, joint, pack
from export_sets import _verify, add_instance

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.glassware import PICARDIE
from roboassets.kitchen_surfaces import COUNTERTOP
from roboassets.trim import UPHOLSTERY


def build():
    names = set(ra.ROAD_IDS) | UPHOLSTERY
    records = [{"name": key, "file": _glb(ra.load(key))} for key in sorted(names)]
    equipment = {"dishwasher", "microwave", "refrigerator", "oven", "sink"} | COUNTERTOP
    for key in sorted(equipment | PICARDIE.keys()):
        # Publish the actual open interior and its contacts with the new skin.
        model = ra.load(key, fidelity="L1") if key in PICARDIE else ra.load(key)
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
        if not any(p.asset.name in names or p.asset.name in PICARDIE for p in places):
            continue
        scene = trimesh.Scene()
        for p in places:
            add_instance(scene, p, io.BytesIO(_glb(p.asset)))
        data = scene.export(file_type="glb")
        _verify(data, places)
        records.append({"name": key, "file": data})
    dest = DOCS / f"studio-meshes-{version('roboassets')}.json.gz"
    encoded = json.dumps(pack(records), separators=(",", ":")).encode()
    dest.write_bytes(gzip.compress(encoded, mtime=0))
    print(f"{len(records)} updated Studio meshes in {dest}")


if __name__ == "__main__":
    build()
