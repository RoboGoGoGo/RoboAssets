"""Reconcile every published preset with the 0.21.0 cleanup evidence."""

import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / "docs/reviews"
STATUS = ROOT / "src/roboassets/data/catalog_status.json"


def read(name):
    with (REVIEWS / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


REVIEWS_FILE = STATUS.with_name("active_reviews.json")


def preview_history():
    """Reproduce the review decisions, keeping superseded comparisons identifiable."""
    current = read("remaining-previews.csv")
    replaced = read("replaced-previews.csv")
    reviewed = {r["id"] for r in read("real-products.csv") if r["reason"] == "preview"}
    seen = {frozenset((r["first"], r["second"])) for r in current}
    for row in replaced:
        pair = frozenset((row["first"], row["second"]))
        if len(pair) != 2 or pair in seen or not pair <= reviewed or not row["review_revision"]:
            raise ValueError(f"Check replaced preview evidence for {sorted(pair)}")
        seen.add(pair)
    return current + replaced


def replaced_grasps(current):
    """Keep the original activation finding separate from a corrected stock grip."""
    products = {r["id"]: r for r in read("real-products.csv") if r["reason"] == "grasp"}
    rows = {r["id"]: r for r in current}
    keys = ("left_gap_mm", "right_gap_mm")
    for saved in read("replaced-grasps.csv"):
        name = saved["id"]
        old = products.pop(name)
        new = rows[name]
        if (
            not saved["review_revision"]
            or saved["glb_sha256"] != old["glb_sha256"]
            or old["glb_sha256"] == new["glb_sha256"]
            or max(float(old[k]) for k in keys) <= 1
            or not new["span_mm"]
            or not all(0 <= float(new[k]) <= 0.01 for k in keys)
        ):
            raise ValueError(f"Recheck replaced grasp evidence for {name}")
        yield old, new, saved["review_revision"]


def screening_results():
    with ZipFile(REVIEWS / "reuse.zip") as archive:
        rows = list(csv.DictReader(io.StringIO(archive.read("reuse.csv").decode())))
    defaults = {r["id"]: r["default_id"] for r in rows}
    current = {n: t.default_id for t in ra.designs() for n in t.preset_ids}
    if len(defaults) != len(rows) or defaults != current:
        raise ValueError("Reconcile reuse records with every preset before publication")
    flags = defaultdict(set)
    for row in rows:
        if row["status"] != "unflagged":
            flags[row["default_id"]].add(row["status"])
    for row in read("ikea-triage.csv"):
        flags[defaults[row["id"]]].add("photo")
    dismissed = {
        (r["first"], r["second"]) for r in read("preview-dismissals.csv") if r["distinction"]
    }
    for row in preview_history():
        pair = (row["first"], row["second"])
        if pair in dismissed:
            dismissed.remove(pair)
            continue
        for col in ("first", "second"):
            flags[defaults[row[col]]].add("preview")
    if dismissed:
        raise ValueError(f"Stale preview decisions: {dismissed}")
    remaining = read("remaining-grasps.csv")
    expected = {
        r["id"]
        for r in rows
        if r["status"] == "unflagged" and ra.design_for(r["id"]).motion == "free"
    }
    if len(remaining) != len(expected) or {r["id"] for r in remaining} != expected:
        raise ValueError("Incomplete free-body screen")
    grasps = remaining + read("ikea-grasps.csv")
    for old, _, _ in replaced_grasps(grasps):
        flags[defaults[old["id"]]].add("grasp")
    for row in grasps:
        if row["span_mm"] and max(float(row[k]) for k in ("left_gap_mm", "right_gap_mm")) > 1:
            flags[defaults[row["id"]]].add("grasp")
    # A design inherits the strongest hold on any of its widths.
    priority = ("grid", "modular", "photo", "review", "preview", "grasp")
    return {
        n: next((k for k in priority if k in flags[d]), "active")
        for n, d in sorted(defaults.items())
    }


# Reviewed against the furniture builders and released previews. Empty shelving,
# counter basins, mounted mirrors, hooks and seat upholstery belong to the furniture.
EMPTY_FAMILIES = {
    "storage_consoles",
    "storage_towers",
    "dining_chairs",
    "writing_stations",
    "mirror_vanities",
    "utility_carts",
    "padded_stools",
    "occasional_tables",
    "entryway_benches",
}
EMPTY_DESIGNS = {
    "piano_stool",
    "vanity_stool",
    "record_collection_unit",
    "six_bay_toy_cubby",
    "queen_quilt",
    "king_quilt",
    "table",
    "project_table",
    "office_desk",
    "library_desk",
    "sample_stand_690mm",
    "pastry_stand_690mm",
    "worktop_spacer_60mm",
    "worktop_spacer_70mm",
    "pbr_marble_side_table",
    "pbr_beanbag_chair",
}
FURNISHED_FAMILIES = {"floral_counters", "screen_consoles", "sewing_desks", "production_desks"}


def screen(results=None):
    """Keep empty furniture visible and separate furniture with bundled props."""
    if results is None:
        results = screening_results()
    status = results.copy()
    # A shape decision covers a specific reviewed mesh and only a grasp finding.
    shapes = json.loads((ROOT / "studio/data/electronics-shapes.json").read_text())
    grasps = {row["id"]: row["glb_sha256"] for row in read("remaining-grasps.csv")}
    for name, decision in shapes.items():
        if grasps.get(name) != decision["glbSha256"] or results.get(name) != "grasp":
            raise ValueError(f"Recheck the shape and hold for {name}")
        status[name] = "active"
    with ZipFile(ROOT / "studio/public/reviews/striking-studies.zip") as archive:
        tools = {
            row["name"]
            for row in json.loads(archive.read("index.json"))["models"]
            if row["status"] == "active"
        }
    if tools != {e.name for e in ra.search(family="mallets")}:
        raise ValueError("Recheck striking tool coverage")
    for name in tools:
        if results[name] != "review":
            raise ValueError(f"Reassess hold for {name}")
        status[name] = "active"
    for design in ra.designs():
        if design.family in FURNISHED_FAMILIES or design.default_id == "tv_stand":
            decision = "furnished"
        elif (
            design.family in EMPTY_FAMILIES
            or design.default_id in EMPTY_DESIGNS
            or (design.product and design.product.name.startswith("IKEA "))
        ):
            decision = "active"
        else:
            continue
        for name in design.preset_ids:
            status[name] = decision
    # Restore only the individually inspected records. Preserve every original
    # finding in active_reviews.json, including secondary mesh checks in Studio.
    for row in read("real-products.csv"):
        name = row["id"]
        if (
            status.get(name) != row["reason"]
            or row["native"] != "pass"
            or row["packet"] != "default"
            or not ra.design_for(name).product
            or ra.design_for(name).product.source != row["source"]
        ):
            raise ValueError(f"Recheck inspected product {name}")
        status[name] = "active"
    return status


if __name__ == "__main__":
    results = screening_results()
    status = screen(results)
    retained = {
        n: reason for n, reason in results.items() if status[n] == "active" and reason != "active"
    }
    REVIEWS_FILE.write_text(json.dumps(retained, indent=2) + "\n")
    STATUS.write_text(json.dumps(status, indent=2) + "\n")
    active = [t.default_id for t in ra.designs(scope="active")]
    (REVIEWS / "active-ids.txt").write_text("".join(n + "\n" for n in sorted(active)))
    print("Entries", Counter(status[t.default_id] for t in ra.designs()))
    print("Presets", Counter(status.values()))
    print("Active families", len({ra.design_for(n).family for n in active}))
