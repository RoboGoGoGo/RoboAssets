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
