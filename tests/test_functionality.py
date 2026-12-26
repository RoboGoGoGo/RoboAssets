"""Check published coverage without repeating the full dynamic simulation."""

import csv
import json
from pathlib import Path

import roboassets as ra

REVIEWS = Path(__file__).resolve().parents[1] / "docs" / "reviews"


def test_native_screen_and_device_bindings_cover_published_scope():
    with (REVIEWS / "functionality.csv").open() as stream:
        inventory = list(csv.DictReader(stream))
    with (REVIEWS / "device-controls.jsonl").open() as stream:
        devices = [json.loads(line) for line in stream]
    controls = {d["id"]: d for d in devices}
    assert len(controls) == len(devices)
    entries = {e.name: e for e in ra.search(scope="active")}
    assert set(entries) == {row["id"] for row in inventory}
    assert len(inventory) == len(entries)
    assert set(controls) == {row["id"] for row in inventory if row["operation"]}
    for row in inventory:
        name = row["id"]
        entry = entries[name]
        assert row["design"] == ra.design_for(name).default_id
        assert row["family"] == entry.family
        assert row["collection"] == entry.collection
        assert row["motion"] == entry.motion
        assert row["behavior"] == (entry.behavior or "")
        assert row["native"] in {"pass", "drift"}
        assert bool(row["error"]) == (row["native"] == "drift")
        assert int(row["triangles"]) > 0
        if name in controls:
            d = controls[name]
            assert d["version"] == 1
            assert row["operation"] == d["kind"]
            assert int(row["actions"]) == len(d["actions"])
            assert int(row["boundParts"]) == len(d["bindings"])
            assert set(d["bindings"].values()) <= set(d["actions"])
            assert set(d["guarded"]) <= set(d["joints"])
            if "start" in d:
                assert d["start"] in d["actions"]


def test_electronics_report_tracks_archive_scope_and_separates_packaging():
    with (REVIEWS / "electronics.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    with (REVIEWS / "electronics-photos.csv").open() as stream:
        pairs = list(csv.DictReader(stream))
    with (REVIEWS / "functionality.csv").open() as stream:
        active = {r["id"]: r for r in csv.DictReader(stream) if r["category"] == "electronics"}
    visual = json.loads((REVIEWS.parents[1] / "studio/data/electronics-review.json").read_text())
    expected = {
        e.name for e in ra.search() if ra.design_for(e.name).default_id in visual["designs"]
    }
    assert {r["id"] for r in rows} == expected
    assert len(expected) == len(rows) == 2805
    assert {r["id"] for r in rows if r["status"] == "active"} == set(active)
    assert {r["design"] for r in pairs} == {
        r["design"] for r in rows if r["referenceCompared"] == "1"
    }
    assert len(pairs) == 414
    for row in rows:
        name = row["id"]
        assert row["native"] == "pass"
        assert row["design"] == ra.design_for(name).default_id
        assert row["visual"] == visual["designs"][row["design"]]
        assert row["finding"] == visual["issues"][row["visual"]]
        assert all(len(row[key]) == 64 for key in ("glbSha256", "previewSha256", "nativeSha256"))
        if row["visual"] == "package":
            assert not row["operation"]
        if name in active:
            for key in ("operation", "actions", "boundParts", "triangles", "native"):
                assert row[key] == active[name][key]
