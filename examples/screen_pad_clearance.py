"""Check the approach of a pair of 12 mm square pads against released Studio meshes.

Stock screening removes scans, unpaired contacts and spans above 85 mm.
The finer step clips triangles to the complete swept volume of each pad.
"""

import argparse
import base64
import csv
import gzip
import io
import json
import sys
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

import roboassets as ra
from roboassets.object_types import PRODUCE

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "studio/public"
INDEX = ROOT / "src/roboassets/data/pad_paths.json"
REPORT = ROOT / "docs/reviews/pad-clearance.csv"
OPEN = 85.0
HALF = 6.0
# Studio shows 4 mm of rubber on a 6 mm backing block.
THICKNESS = 10.0
MARGIN = 0.5
LIMIT = 1.0


def _clip(triangles, axis, bound, sign):
    """Keep one side of a plane, including new edges on the plane."""
    distance = sign * (triangles[:, :, axis] - bound)
    inside = distance >= 0
    counts = inside.sum(axis=1)
    if not len(counts) or np.all(counts == 3):
        return triangles
    pieces = [triangles[counts == 3]]
    for count in (1, 2):
        rows = np.flatnonzero(counts == count)
        if not len(rows):
            continue
        # Start at the lone vertex on one side, intersect both incident
        # edges and retain either a triangle or the complementary quad.
        idx = (inside[rows] == (count == 1)).argmax(axis=1)
        a = triangles[rows, idx]
        d = distance[rows, idx]
        j = (idx + 1) % 3
        k = (idx + 2) % 3
        b = triangles[rows, j]
        c = triangles[rows, k]
        u = a + (b - a) * (d / (d - distance[rows, j]))[:, None]
        v = a + (c - a) * (d / (d - distance[rows, k]))[:, None]
        if count == 1:
            pieces.append(np.stack((a, u, v), axis=1))
        else:
            pieces.extend((np.stack((u, b, c), axis=1), np.stack((u, c, v), axis=1)))
    return np.concatenate(pieces)


def measure(vertices, faces, sites):
    """Work in local Z-up mm. Positive offsets indicate early contact."""
    left, right = np.asarray(sites, dtype=float)
    if not (np.isfinite(sites).all() and np.isfinite(vertices).all() and len(faces)):
        raise ValueError("Expected a nonempty mesh with finite measurements")
    span = np.linalg.norm(right - left)
    if span < 1e-6 or span > OPEN + 0.002 or abs(right[2] - left[2]) > 1e-6:
        raise ValueError("Expected a level pair within the opening")
    u = (right - left) / span
    z = np.array([0.0, 0.0, 1.0])
    axes = np.column_stack((u, np.cross(z, u), z))
    points = (vertices - (left + right) / 2) @ axes
    floor = -HALF - points[:, 2].min()
    triangles = points[faces]
    # Both open jaws descend from above the mesh. Reject faces outside
    # the depth interval or below both pads before clipping intersections.
    lo = triangles.min(axis=1)
    hi = triangles.max(axis=1)
    triangles = triangles[(lo[:, 1] <= HALF) & (hi[:, 1] >= -HALF) & (hi[:, 2] >= -HALF)]
    for axis, bound, sign in [(1, -HALF, 1), (1, HALF, -1), (2, -HALF, 1)]:
        triangles = _clip(triangles, axis, bound, sign)
    approaches = triangles[:, :, 0]
    closure = _clip(triangles, 2, HALF, -1)[:, :, 0]
    # A wider approach can hit a mug handle even though a narrower one
    # clears it. Subtract intervals of blocked openings on *both* sides.
    # A triangle projects to one interval after clipping. The outer face
    # of each pad extends THICKNESS beyond its inside face.
    lower = approaches.min(axis=1)
    upper = approaches.max(axis=1)
    forbidden = np.column_stack(
        (
            np.r_[lower, -upper] - THICKNESS - MARGIN,
            np.r_[upper, -lower] + MARGIN,
        )
    )
    entry = _widest(forbidden, span, OPEN)
    offsets = (None, None)
    status = "blocked"
    if entry is not None:
        offsets = _contacts(closure, entry, span)
        if any(d is not None and d > LIMIT for d in offsets):
            # A second feature can be clear on descent but get in the
            # way while closing. Only retry on its inboard side.
            limit = entry / 2
            for sign in (-1, 1):
                x = sign * closure
                early = x[x.max(axis=1) > span / 2 + LIMIT]
                if early.size:
                    limit = min(limit, early.min() - THICKNESS - MARGIN)
            narrower = _widest(forbidden, span, 2 * limit)
            if narrower is not None:
                entry = narrower
                offsets = _contacts(closure, entry, span)
        if None in offsets:
            status = "no_face"
        elif max(offsets) > LIMIT:
            status = "early"
        elif min(offsets) < -LIMIT:
            status = "late"
        else:
            status = "aligned"
    elif span + 2 * MARGIN > OPEN:
        status = "no_margin"
    if floor < -0.001:
        status = "below_support"
    return {
        "result": status,
        "floor_gap_mm": round(float(floor), 4),
        "approach_mm": entry if floor >= -0.001 else None,
        "left_offset_mm": round(offsets[0], 4) if offsets[0] is not None else None,
        "right_offset_mm": round(offsets[1], 4) if offsets[1] is not None else None,
    }


def _widest(forbidden, span, maximum):
    """Return the widest symmetric opening on a 0.1 mm grid, or no fit."""
    gap = np.floor(maximum * 10 + 1e-9) / 10
    while gap + 1e-10 >= span + 2 * MARGIN:
        blocked = forbidden[
            (forbidden[:, 0] < gap / 2 - 1e-10) & (forbidden[:, 1] > gap / 2 + 1e-10)
        ]
        if not len(blocked):
            return float(gap)
        # Skip the entire obstructed interval, including very narrow ribs.
        gap = min(round(gap - 0.1, 1), np.floor(blocked[:, 0].min() * 20 + 1e-9) / 10)
    return None


def _contacts(closure, opening, span):
    def offset(x):
        visible = x[(x.max(axis=1) <= opening / 2) & (x.max(axis=1) >= 0)]
        return float(visible.max() - span / 2) if visible.size else None

    return offset(-closure), offset(closure)


def screen_glb(data, info):
    import trimesh

    mesh = trimesh.load_scene(
        io.BytesIO(data), file_type="glb", process=False, skip_materials=True
    ).to_mesh()
    vertices = mesh.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
    return {
        "span_mm": info["grip_width_mm"],
        **measure(vertices, mesh.faces, info["grip_points_mm"]),
        "glb_sha256": sha256(data).hexdigest(),
    }


def inspect(job):
    name, food, version = job
    if food:
        data = (PUBLIC / "produce" / (name + ".glb")).read_bytes()
        info = ra.model_info(food, variant=name)
    else:
        packet = json.loads((PUBLIC / "catalog" / version / (name + ".json")).read_bytes())
        if packet["name"] != name:
            raise ValueError(name)
        data = zlib.decompress(base64.b64decode(packet["file"]))
        info = ra.model_info(name)
    return {
        "model": name,
        "type": food or ra.object_type(name),
        "scope": "specimen" if food else ra.catalog_status(name),
        **screen_glb(data, info),
    }


def candidates():
    """Keep specimen keys independent of catalog IDs, even when they coincide."""
    stock = {e.name: None for e in ra.search(grasp_mm=(0, OPEN))}
    specimens = {
        "specimen/" + s.key: s.food
        for food in PRODUCE
        for s in ra.alternatives(food, grasp_mm=(0, OPEN))
    }
    return stock | specimens


def outputs(rows):
    paths = {"stock": {}, "specimens": {}}
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
        bucket = "specimens" if row["scope"] == "specimen" else "stock"
        status = row["result"]
        paths[bucket][row["model"]] = row["approach_mm"] if status == "aligned" else status
    return {REPORT: stream.getvalue(), INDEX: json.dumps(paths, indent=2, sort_keys=True) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", help="Optional stock IDs or specimen/<key>")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--csv", type=Path, help="Save a local report instead of printing it")
    mode.add_argument("--publish", action="store_true", help="Update the shipped report and lookup")
    mode.add_argument("--check", action="store_true", help="Check against the published files")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if args.models and (args.publish or args.check):
        parser.error("Only a complete screen can publish or check the index")
    if args.jobs < 1:
        parser.error("Choose at least one worker")
    names = candidates()
    if missing := set(args.models) - names.keys():
        parser.error(f"Outside the 85 mm screen: {sorted(missing)}")
    version = json.loads(gzip.decompress((PUBLIC / "catalog/index.gz").read_bytes()))["version"]
    jobs = [
        (key.removeprefix("specimen/"), names[key], version) for key in args.models or sorted(names)
    ]
    rows = []
    with ProcessPoolExecutor(args.jobs) as pool:
        for row in pool.map(inspect, jobs, chunksize=8):
            rows.append(row)
            if len(rows) % 500 == 0:
                print(len(rows), len(jobs), file=sys.stderr, flush=True)
    data = outputs(rows)
    if args.publish:
        for path, contents in data.items():
            path.write_text(contents)
    elif args.check:
        if stale := [str(p) for p, s in data.items() if not p.is_file() or p.read_text() != s]:
            parser.error(f"Stale pad data in {stale}. Review the meshes and run with --publish.")
    elif args.csv:
        args.csv.write_text(data[REPORT])
    else:
        sys.stdout.write(data[REPORT])
    print(len(rows), Counter(row["result"] for row in rows), file=sys.stderr)


if __name__ == "__main__":
    main()
