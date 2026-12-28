"""Rebuild the Extended prop packs from reviewed source IDs and converted geometry."""

import json
import struct
from concurrent.futures import ProcessPoolExecutor
from zipfile import ZipFile

import numpy as np
import trimesh as tm
from convert import OUT, ROOT, digest, geometry
from export_parts import store

import roboassets as ra
from roboassets.props import _asset

LEDGER = ROOT / "src/roboassets/data/props.json"
CHANGE = "Rescaled, centered, flattened node transforms, removed degenerate faces and optimized materials and textures. Added a separate rigid proxy."
NOTICE = """Everyday props from Sketchfab creators via Objaverse
https://huggingface.co/datasets/allenai/objaverse
See index.json and each GLB for the title, creator, original URL and license.
Dimensions and mass are estimates. Use grasp, lift, drop and place with the box proxy.
Openings are filled. Moving parts, controls, contents and deformation are fixed.
"""


def credited(data, r):
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    # The native piece owns every visual child, including multi-material meshes.
    scene = doc["scenes"][doc.get("scene", 0)]
    (root,) = scene["nodes"]
    doc["nodes"][root]["name"] = "piece"
    scene.pop("extras", None)
    doc["asset"]["extras"] = {
        k: r[k] for k in ("original", "creator", "source", "license", "changes")
    }
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    rest = data[20 + length :]
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 20 + len(header) + len(rest), len(header), b"JSON")
        + header
        + rest
    )


def build(r):
    stem = OUT / r["uid"]
    info = json.loads(stem.with_suffix(".json").read_bytes())
    glb = credited(stem.with_suffix(".glb").read_bytes(), r)
    image = stem.with_suffix(".webp").read_bytes()
    r.update(info)
    r.update(sha256=digest(glb), bytes=len(glb))
    assert r["preview"] == digest(image)
    asset = _asset(r)
    native = ra.ggg.dumps(asset, inline=True)
    assert ra.ggg.loads(native) == asset
    r["native"] = digest(native)
    trial = ra.ParallelGrip().bind(asset)
    v, *_ = geometry(glb)
    p = v.reshape(-1, 3)
    assert np.allclose(np.ptp(p, axis=0), r["size"], atol=1e-7)
    assert abs(p[:, 2].min()) < 1e-6
    assert abs(max(r["size"]) * 1000 - r["length_mm"]) < 0.01
    # Compare both sites with all exported triangles in millimetres.
    contacts = np.array([trial.left, trial.right]) * 1000
    error = max(
        np.linalg.norm(
            tm.triangles.closest_point(v.astype(float) * 1000, np.broadcast_to(pt, (len(v), 3)))
            - pt,
            axis=1,
        ).min()
        for pt in contacts
    )
    if not error < 0.01:
        raise ValueError((r["name"], error))
    r["contact_error_mm"] = round(float(error), 6)
    return r, glb, image, native


def pack(batch):
    target = ROOT / "docs" / (batch[0]["pack"] + "-0.21.0.zip")
    with ZipFile(target, "w") as z:
        store(z, "README.txt", NOTICE + CHANGE + "\n")
        for r in batch:
            record, glb, image, native = build(r)
            for ext, data in [("glb", glb), ("webp", image), ("ggg", native)]:
                store(z, record["name"] + "." + ext, data)
        store(z, "index.json", json.dumps(batch, separators=(",", ":")))
    return batch


if __name__ == "__main__":
    records = json.loads(LEDGER.read_text())
    assert len(records) == 2025
    with ProcessPoolExecutor(7) as pool:
        rows = [
            r
            for batch in pool.map(pack, [records[i : i + 45] for i in range(0, len(records), 45)])
            for r in batch
        ]
    for key in ("name", "uid", "sha256", "preview", "native", "source_sha256"):
        assert len({r[key] for r in rows}) == len(rows), key
    LEDGER.write_text(json.dumps(rows, separators=(",", ":")) + "\n")
