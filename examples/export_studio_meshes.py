"""Pack revised model and layout meshes without rebuilding the offline release."""

import gzip
import io
import json
from importlib.metadata import version

import trimesh
from export_browser import DOCS, pack
from export_sets import _verify, add_instance

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.trim import UPHOLSTERY


def build():
    names = set(ra.ROAD_IDS) | UPHOLSTERY
    records = [{"name": key, "file": _glb(ra.load(key))} for key in sorted(names)]
    for layouts, place in ((ra.SETS, ra.place_set), (ra.ENVIRONMENTS, ra.place_environment)):
        for key in layouts:
            places = place(key)
            if not any(p.asset.name in names for p in places):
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
