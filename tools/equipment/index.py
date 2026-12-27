"""Build an offline screen of all model packets in a prepared Studio checkout."""

import base64
import gzip
import hashlib
import json
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from roboassets.inspection import layout

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "studio/public/catalog"
DEST = ROOT / "build/equipment-index.npz"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    packet = json.loads(path.read_bytes())
    doc = json.loads(zlib.decompress(base64.b64decode(packet["native"])[6:]))
    parts = doc["asset"]["parts"]
    boxes = []
    for part in parts:
        if not part.get("visible", True):
            continue
        size = part["size"]
        if len(size) == 1:
            half = [size[0]] * 3
        elif len(size) == 2:
            half = [size[0], size[0], size[1] / 2]
        else:
            half = [v / 2 for v in size]
        boxes.append((part["center"], half))
    return (
        path.stem,
        digest(zlib.decompress(base64.b64decode(packet["file"]))),
        digest(path.with_suffix(".webp").read_bytes()),
        layout(boxes),
    )


class Screen:
    """Screen new packets and siblings without adding them to the release."""

    def __init__(self, path=DEST):
        with np.load(path) as db:
            if db["index"].item() != digest((CATALOG / "index.gz").read_bytes()):
                raise ValueError("Catalog changed. Rebuild the equipment index.")
            self.known = {}
            self.layouts = {}
            offset = 0
            layouts = db["layouts"]
            for name, mesh, image, count in zip(
                db["names"], db["glb"], db["previews"], db["parts"], strict=True
            ):
                self.add(name, mesh, image, layouts[offset : offset + count])
                offset += count

    def add(self, name, mesh, image, boxes):
        for key, value in (("id", name), ("mesh", mesh), ("preview", image)):
            self.known.setdefault((key, value), name)
        self.layouts.setdefault(len(boxes), []).append((name, boxes))

    def inspect(self, name, mesh, image, boxes, tolerance=0.015):
        for key, value in (("id", name), ("mesh", mesh), ("preview", image)):
            if (key, value) in self.known:
                raise ValueError(f"{name} repeats {key} of {self.known[key, value]}")
        nearest = min(
            ((float(np.max(np.abs(boxes - b))), n) for n, b in self.layouts.get(len(boxes), [])),
            default=(None, None),
        )
        if nearest[0] is not None and nearest[0] <= tolerance:
            raise ValueError(f"{name} needs layout review against {nearest[1]} ({nearest[0]:.5f})")
        self.add(name, mesh, image, boxes)
        return nearest


if __name__ == "__main__":
    raw = (CATALOG / "index.gz").read_bytes()
    manifest = json.loads(gzip.decompress(raw))
    folder = CATALOG / manifest["version"]
    paths = [
        folder / (item["name"] + ".json") for item in manifest["items"] if item["kind"] == "model"
    ]
    rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i, row in enumerate(pool.map(read, paths), 1):
            rows.append(row)
            if i % 2000 == 0:
                print(i, flush=True)
    names, glb, previews, layouts = zip(*rows, strict=True)
    DEST.parent.mkdir(exist_ok=True)
    np.savez_compressed(
        DEST,
        index=digest(raw),
        names=names,
        glb=glb,
        previews=previews,
        parts=[len(a) for a in layouts],
        layouts=np.concatenate(layouts),
    )
    print(f"Indexed {len(rows)} models")
