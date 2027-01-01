"""Build the Studio archive notes from the same evidence as screen_catalog."""

import csv
import io
import json
from collections import defaultdict
from zipfile import ZipFile

if __package__:
    from .screen_catalog import REVIEWS, ROOT, STATUS, preview_history, read, replaced_grasps
else:
    from screen_catalog import REVIEWS, ROOT, STATUS, preview_history, read, replaced_grasps


def build():
    status = json.loads(STATUS.read_text())
    # Product activation changes visibility. Keep the individual evidence
    # reachable on the same detail page after promotion.
    status.update({row["id"]: row["reason"] for row in read("real-products.csv")})
    with ZipFile(REVIEWS / "reuse.zip") as archive:
        rows = list(csv.DictReader(io.StringIO(archive.read("reuse.csv").decode())))
    defaults = {row["id"]: row["default_id"] for row in rows}
    notes = defaultdict(dict)
    daily = {r["id"]: r for r in read("../daily-review.csv")}
    surfaces = {r["id"]: r for r in read("single-surfaces.csv")}
    for row in rows:
        name = row["default_id"]
        if status[name] != "review" or row["id"] != name:
            continue
        note = notes[name]
        if name in surfaces:
            note["finding"] = surfaces[name]["finding"]
        if name in daily:
            note["finding"] = daily[name]["reason_for_review"]
        if int(row["recipe_count"] or 0) > 1:
            note["recipeCount"] = int(row["recipe_count"])
        if row["other_preset"]:
            note.update(
                preset=row["closest_preset"],
                peer=row["other_preset"],
                delta=float(row["max_normalized_delta"]),
            )

    for saved in read("earlier-layouts.csv"):
        key = saved["id"]
        name = defaults[key]
        if status[name] == "review" and "peer" not in notes[name]:
            notes[name].update(
                preset=key,
                peer=saved["earlier_peer"],
                delta=0,
                reviewRevision=saved["review_revision"],
            )

    dismissed = {
        (r["first"], r["second"]) for r in read("preview-dismissals.csv") if r["distinction"]
    }
    for reason, comparisons, metric in [
        ("preview", preview_history(), "mask_iou"),
        ("review", read("capture-pairs.csv"), "surface_iou"),
    ]:
        for row in comparisons:
            a, b = row["first"], row["second"]
            if reason == "preview" and (a, b) in dismissed:
                continue
            for preset, peer in ((a, b), (b, a)):
                name = defaults[preset]
                if status[name] == reason and float(row[metric]) > notes[name].get("iou", 0):
                    notes[name].update(preset=preset, peer=peer, iou=float(row[metric]))
                    if row.get("review_revision"):
                        notes[name]["reviewRevision"] = row["review_revision"]

    grasps = read("remaining-grasps.csv") + read("ikea-grasps.csv")
    for old, current, revision in replaced_grasps(grasps):
        keys = ("left_gap_mm", "right_gap_mm")
        notes[defaults[old["id"]]].update(
            preset=old["id"],
            gaps=[float(old[k]) for k in keys],
            currentGaps=[float(current[k]) for k in keys],
            reviewRevision=revision,
        )
    for row in grasps:
        name = defaults[row["id"]]
        if status[name] != "grasp" or not row["span_mm"]:
            continue
        gaps = [float(row[key]) for key in ("left_gap_mm", "right_gap_mm")]
        if max(gaps) > max(notes[name].get("gaps", [1])):
            notes[name].update(preset=row["id"], gaps=gaps)

    required = {d for d in defaults.values() if status[d] in ("review", "preview", "grasp")}
    if {d for d, note in notes.items() if note} != required:
        raise ValueError("Missing or stale archive evidence")
    for name, note in notes.items():
        if "preset" in note and defaults[note["preset"]] != name:
            raise ValueError(f"Wrong evidence preset for {name}")
        if "peer" in note and defaults[note["peer"]] == name:
            raise ValueError(f"Peer belongs to the same design as {name}")
    return notes


if __name__ == "__main__":
    path = ROOT / "studio/data/archive-evidence.json"
    path.parent.mkdir(exist_ok=True)
    records = [f'  "{name}": {json.dumps(note)}' for name, note in sorted(build().items())]
    path.write_text("{\n" + ",\n".join(records) + "\n}\n")
    print(len(records), "designs with individual review evidence")
