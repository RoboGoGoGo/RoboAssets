"""Recheck active grasp findings against installed Studio meshes, in metres."""

import base64
import csv
import gzip
import io
import json
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256

import numpy as np
import trimesh
from export_parts import ROOT, contacts

import roboassets as ra
from roboassets import captures
from roboassets.collection.daily import PACKS

folder = ROOT / "studio/public/catalog"
packets = folder / "0.21.0"
GROCERIES = frozenset(PACKS["groceries200"])


# Anchor the ray at the handle, clear of blades, tines and grating faces.
# Also grip across the full stick of butter, clear of internal portion marks.
# The axis is expressed in the native frame, 0 for X and 1 for Y.
_HANDLE_RAYS = {
    "box_grater": ("body_10", 1),
    "espresso_tamper": ("palm", 0),
    "herb_stripper": ("body_8", 1),
    "lemon_zester": ("body_6", 0),
    "pasta_server": ("body_0", 0),
    "pastry_blender": ("body_7", 1),
    "pbr_butter_stick": ("box_3", 1),
    "pie_server": ("body_1", 0),
    "salad_paddle": ("body_0", 0),
}

# Reviewed single-body stock without a pair, including rigid food packaging.
_KITCHEN = frozenset(
    """butter_stick butter_waffle cake_flour can chili_tin_76mm coconut_tin_76mm
    cork_coaster cutting_board egg_dozen espresso_beans fresh_ravioli heavy_cream
    herb_pot ice_cream_tub ice_cube_tray iced_coffee instant_yeast kefir maple_syrup
    salad_dressing_50mm sauce_dish sorbet_bars soy_sauce steamer_basket steamer_pan
    tofu_pack tomato_paste vinegar yogurt_four_pack""".split()
)


def handle_pair(v, model, proxy):
    part, axis = _HANDLE_RAYS[model.name]
    center = next(b.center for b in model.parts if b.name == part)
    origin = (np.asarray(center) - proxy.center) / proxy.half
    origin[axis] = 0
    axes = [axis, 1 - axis, 2]
    tris = (v - origin)[:, :, axes]
    hits = contacts(tris.copy(), center_only=True)[:, axes] + origin
    if abs(hits).max() > 1 + 1e-6:
        raise ValueError(f"Grip outside the collision bounds of {model.name}")
    return hits.clip(-1, 1).round(8)


def check(name):
    row = {
        "id": name,
        "before_mm": "",
        "after_mm": "",
        "span_mm": "",
        "glb_sha256": "",
        "native_sha256": "",
        "corrected_sha256": "",
        "result": "",
    }

    def done(result, pts=None):
        row["result"] = result
        return row, pts

    p = json.loads((packets / f"{name}.json").read_bytes())
    raw = base64.b64decode(p["native"])
    model = ra.ggg.loads(raw)
    bodies = [b for b in model.parts if b.collision]
    if len(bodies) != 1 or not model.movable or model.joints or p.get("rig") or bodies[0].mass <= 0:
        return done("outside guided grip")
    part = bodies[0]
    glb = zlib.decompress(base64.b64decode(p["file"]))
    row.update(glb_sha256=sha256(glb).hexdigest(), native_sha256=sha256(raw).hexdigest())
    m = trimesh.load_scene(
        io.BytesIO(glb), file_type="glb", process=False, skip_materials=True
    ).to_mesh()
    m.vertices = m.vertices[:, [0, 2, 1]] * [1, -1, 1]
    m.update_faces(m.nondegenerate_faces(height=1e-9))
    mm = m.copy().apply_scale(1000)

    def gap(targets):
        _, dist, _ = trimesh.proximity.closest_point_naive(mm, np.array(targets) * 1000)
        return float(dist.max())

    try:
        stock = ra.ParallelGrip().bind(model)
    except ValueError:
        stock = None
    narrow_package = False
    if stock:
        row["before_mm"] = round(gap([stock.left, stock.right]), 5)
        if row["before_mm"] <= 1:
            # A wide printed face can hide a far shorter front-to-back grip.
            narrow_package = (
                name in GROCERIES
                and not stock.fits
                and 2 * min(part.half[:2]) <= stock.jaws.opening
            )
            if not narrow_package and name not in _HANDLE_RAYS:
                return done("stock within 1 mm")
    v = (m.triangles - part.center) / part.half
    if narrow_package:
        # A float32 face at the exact box limit can round just past ±1.
        # Reject larger discrepancies and check the final pair on the original mesh.
        if np.max(np.abs(v)) > 1 + 1e-6:
            return done("package bounds mismatch")
        v = np.clip(v, -1, 1)
    axes = [1, 0, 2] if part.half[1] < part.half[0] else [0, 1, 2]
    size_ratio = part.half[axes[0]] / part.half[axes[1]]
    # On the packages, target the middle of the broad faces. Searching for
    # extrema also finds protruding pods on the lower edges of capsule boxes.
    try:
        pair = (
            handle_pair(v, model, part)
            if name in _HANDLE_RAYS
            else (
                contacts(
                    v[:, :, axes].copy(),
                    bounded=True,
                    long_axis_penalty=1 - size_ratio,
                    center_only=narrow_package,
                )[:, axes]
                .clip(-1, 1)
                .round(8)
            )
        )
    except ValueError:
        return done("no through ray")
    sites = [
        ra.Site(side, part.name, ("grasp",), tuple(point))
        for side, point in zip(("grasp_left", "grasp_right"), pair, strict=True)
    ]
    corrected = replace(
        model,
        sites=tuple(s for s in model.sites if s.name not in ("grasp_left", "grasp_right"))
        + tuple(sites),
    )
    trial = ra.ParallelGrip().bind(corrected)
    if narrow_package and not trial.fits:
        return done("stock within 1 mm")
    error = gap([trial.left, trial.right])
    row.update(after_mm=round(error, 6), span_mm=round(trial.span * 1000, 4))
    if not error <= 0.01:
        return done("proxy mismatch")
    saved = ra.ggg.dumps(corrected, inline=True)
    assert ra.ggg.loads(saved) == corrected
    row["corrected_sha256"] = sha256(saved).hexdigest()
    result = "narrow package" if narrow_package else "surface pair"
    if name in _HANDLE_RAYS:
        result = "targeted contact"
    return done(result, [part.name, *pair.tolist()])


def variant_candidates():
    """Check the IDs themselves, even when a review lists only a product alias."""
    stock = json.loads((ROOT / "studio/data/kitchen-items.json").read_bytes())
    groups = json.loads((ROOT / "src/roboassets/data/object_types.json").read_bytes())
    keys = set(stock)
    for ids in groups["objects"].values():
        keys.update(ids)
    for name in sorted(keys):
        # The older review sets below also cover some unannotated products.
        if name in captures.MODELS or ra.catalog_status(name) != "active":
            continue
        try:
            ra.ParallelGrip().bind(ra.load(name))
        except ValueError:
            continue
        yield name


if __name__ == "__main__":
    names = set(variant_candidates()) | _KITCHEN | _HANDLE_RAYS.keys()
    for f in ("real-products", "remaining-grasps", "ikea-grasps"):
        with open(ROOT / f"docs/reviews/{f}.csv") as reader:
            for r in csv.DictReader(reader):
                if max(float(r.get(side + "_gap_mm") or 0) for side in ("left", "right")) > 1 or (
                    f == "real-products" and r["pair"] == "missing"
                ):
                    names.add(r["id"])
    active = {
        i["name"]
        for i in json.load(gzip.open(folder / "index.gz"))["items"]
        if i.get("quality", {}).get("status") == "active"
    }
    names = sorted(names & active)
    print(len(names), flush=True)
    pairs = {}
    with (
        ProcessPoolExecutor(6) as pool,
        open(ROOT / "docs/reviews/surface-grasps.csv", "w") as file,
    ):
        for i, (row, pts) in enumerate(pool.map(check, names, chunksize=6)):
            if row["result"] == "stock within 1 mm":
                continue
            if not pts:
                raise ValueError(f"Could not verify {row['id']}: {row['result']}")
            if not pairs:
                out = csv.DictWriter(file, fieldnames=list(row), lineterminator="\n")
                out.writeheader()
            out.writerow(row)
            pairs[row["id"]] = pts
            if i % 200 == 0:
                print(i, len(pairs), flush=True)
    print(len(pairs))
    (ROOT / "src/roboassets/data/surface-grasps.json").write_text(
        json.dumps(pairs, sort_keys=True, separators=(",", ":")) + "\n"
    )
