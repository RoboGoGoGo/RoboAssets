"""Write individual release records and compare the download against Studio and older designs."""

import base64
import csv
import gzip
import io
import json
import sys
import zlib
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import trimesh

import roboassets as ra
from roboassets.workbench import DESIGNS, volumes

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
STUDIO = ROOT / "studio/public/catalog"
VERSION = version("roboassets")


def digest(data):
    return sha256(data).hexdigest()


def packet(name):
    data = json.loads((STUDIO / VERSION / (name + ".json")).read_bytes())
    return zlib.decompress(base64.b64decode(data["file"])), base64.b64decode(data["native"])


def audit():
    with gzip.open(STUDIO / "index.gz") as stream:
        manifest = json.load(stream)
    # The browser publishes three additional model ledgers. Check their exact
    # membership and include their meshes in the comparison with older designs.
    entries = [m for m in manifest["items"] if m.get("quality")]
    names = {m["name"] for m in entries}
    expected = {e.name for e in ra.search()}
    for pack in ("construction", "props", "imported"):
        ledger = ROOT / "src/roboassets/data" / f"{pack}.json"
        members = {m["name"] for m in json.loads(ledger.read_bytes())}
        if members != {m["name"] for m in entries if m.get("supplement") == pack}:
            raise ValueError(f"Stale Studio {pack} supplement")
        expected.update(members)
    if manifest["version"] != VERSION or names != expected or len(entries) != len(names):
        raise ValueError("Prepare the matching Studio catalog first")
    existing = {digest(packet(n)[0]) for n in names - DESIGNS.keys()}
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        "id,family,x_mm,y_mm,z_mm,links,actions,triangles,glb_sha256,ggg_sha256,preview_sha256".split(
            ","
        )
    )
    for volume, designs in volumes().items():
        with ZipFile(DOCS / f"{volume}-{VERSION}.zip") as archive:
            index = json.loads(archive.read("index.json"))
            rows = index["models"]
            if index.get("volume", "workbench") != volume or [r["name"] for r in rows] != [
                d.name for d in designs
            ]:
                raise ValueError(f"Wrong members in {volume}")
            for r in rows:
                name = r["name"]
                path = r["family"] + "/" + name
                glb = archive.read(path + ".glb")
                native = archive.read(path + ".ggg")
                preview = archive.read("previews/" + name + ".webp")
                if (glb, native) != packet(name) or preview != (
                    STUDIO / VERSION / (name + ".webp")
                ).read_bytes():
                    raise ValueError(f"Stale Studio files for {name}")
                if digest(glb) in existing or ra.ggg.loads(native) != ra.load(name):
                    raise ValueError(f"Repeated geometry or stale native file for {name}")
                existing.add(digest(glb))
                mesh = trimesh.load(
                    io.BytesIO(glb),
                    file_type="glb",
                    force="mesh",
                    process=False,
                    skip_materials=True,
                )
                if not np.isfinite(mesh.vertices).all() or np.any(mesh.area_faces <= 1e-16):
                    raise ValueError(f"Invalid triangle in {name}")
                # GLB uses Y up. Printed faces can sit 0.12 mm outside either
                # physical face. The index rounds the nominal size to 0.1 mm.
                extra = mesh.extents[[0, 2, 1]] * 1000 - np.array(r["size"])
                if np.any(extra < -0.051) or np.any(extra > 0.291):
                    raise ValueError(f"Check the released dimensions of {name}")
                writer.writerow(
                    [
                        name,
                        r["family"],
                        *r["size"],
                        " ".join(j["name"] for j in r["joints"]),
                        " ".join(r["interactions"]),
                        len(mesh.faces),
                        digest(glb),
                        digest(native),
                        digest(preview),
                    ]
                )


if __name__ == "__main__":
    audit()
