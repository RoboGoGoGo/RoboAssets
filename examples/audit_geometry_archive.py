"""Screen released Geometry & product meshes without changing catalog visibility."""

import csv
import io
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REVIEWS = DOCS / "reviews"


def inventory():
    with ZipFile(DOCS / "quality-0.21.0.zip") as archive:
        rows = csv.DictReader(io.StringIO(archive.read("inventory.csv").decode()))
        return {r["id"]: r for r in rows if ra.catalog_status(r["id"]) == "review"}


def check_mesh(data, model):
    import trimesh

    scene = trimesh.load_scene(io.BytesIO(data), file_type="glb", process=False)
    mesh = scene.to_mesh()
    if not len(mesh.faces) or not np.isfinite(mesh.vertices).all():
        raise ValueError(model.name)
    # GLB is Y-up. Compare with native Z-up bounds, including the bottom datum.
    native = mesh.vertices[:, [0, 2, 1]] * [1, -1, 1]
    bounds = np.stack([native.min(axis=0), native.max(axis=0)])
    result = {
        "triangles": len(mesh.faces),
        "envelope_delta_mm": round(float(abs(bounds - model.bounds).max() * 1000), 3),
        "pair": "missing" if model.movable else "fixed",
        "span_mm": "",
        "left_gap_mm": "",
        "right_gap_mm": "",
    }
    # Some scans contain collapsed triangles. Retain the finding and measure
    # against the remaining surface, without changing the released asset.
    usable = mesh.nondegenerate_faces(height=1e-9)
    result["collapsed_faces"] = int((~usable).sum())
    if not usable.all():
        mesh.update_faces(usable)
    if not len(mesh.faces):
        raise ValueError(model.name)
    points = ra.Place("item", model).interaction_points()
    for left, right in (("left_side", "right_side"), ("grasp_left", "grasp_right")):
        if not {left, right} <= points.keys():
            continue
        pair = np.array([points[left], points[right]])
        gltf = pair[:, [0, 2, 1]] * [1, 1, -1]
        _, gaps, _ = trimesh.proximity.closest_point_naive(mesh, gltf)
        if not np.isfinite(gaps).all():
            raise ValueError(model.name)
        result.update(
            pair=left,
            span_mm=round(float(np.linalg.norm(pair[0] - pair[1]) * 1000), 3),
            left_gap_mm=round(float(gaps[0] * 1000), 3),
            right_gap_mm=round(float(gaps[1] * 1000), 3),
        )
        break
    return result


def screen():
    rows = inventory()
    notes = json.loads((ROOT / "studio/data/archive-evidence.json").read_text())
    with ZipFile(REVIEWS / "reuse.zip") as archive:
        previews = {
            r["id"]: r["preview_sha256"]
            for r in csv.DictReader(io.StringIO(archive.read("reuse.csv").decode()))
        }
    packs = defaultdict(list)
    for path in sorted(DOCS.glob("*-0.21.0.zip")):
        with ZipFile(path) as archive:
            for member in archive.namelist():
                if member.endswith(".glb") and Path(member).stem in rows:
                    packs[path].append(member)
    seen = set()
    for path, members in packs.items():
        with ZipFile(path) as archive:
            for member in sorted(members):
                key = Path(member).stem
                if key in seen:
                    raise ValueError(f"Repeated preset {key}")
                seen.add(key)
                row = rows[key]
                default = row["default_id"]
                data = archive.read(member)
                native = member[:-3] + "ggg"
                digest = ""
                if native in archive.namelist():
                    packet = archive.read(native)
                    if ra.ggg.loads(packet) != ra.load(key):
                        raise ValueError(f"Stale packet {key}")
                    digest = sha256(packet).hexdigest()
                preview = ROOT / "studio/public/catalog/0.21.0" / (key + ".webp")
                if sha256(preview.read_bytes()).hexdigest() != previews[key]:
                    raise ValueError(f"Stale preview {key}")
                yield {
                    **row,
                    "evidence": json.dumps(notes[default], sort_keys=True),
                    "archive": path.name,
                    "glb_sha256": sha256(data).hexdigest(),
                    "ggg_sha256": digest,
                    "preview_sha256": previews[key],
                    **check_mesh(data, ra.simulation_asset(key)),
                    "decision": "hold",
                }
    if seen != rows.keys():
        raise ValueError(rows.keys() - seen)


def studio_data(rows):
    """Keep contact measurements keyed to the actual width, including non-defaults."""
    results = {}
    for row in rows:
        key = row["id"]
        result = {}
        if row["pair"] == "missing":
            result["missing"] = True
        elif row["pair"] != "fixed":
            result["gaps"] = [float(row[k]) for k in ("left_gap_mm", "right_gap_mm")]
        if int(row["collapsed_faces"]):
            result["collapsed"] = int(row["collapsed_faces"])
        if result:
            results[key] = result
    return results


if __name__ == "__main__":
    import sys

    rows = list(screen())
    if "--studio" in sys.argv:
        path = ROOT / "studio/data/geometry-checks.json"
        path.write_text(json.dumps(studio_data(rows), sort_keys=True, separators=(",", ":")) + "\n")
    for i, row in enumerate(rows):
        if not i:
            writer = csv.DictWriter(sys.stdout, fieldnames=list(row), lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
