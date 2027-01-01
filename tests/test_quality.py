import csv
import io
import json
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest

import roboassets as ra
from roboassets import captures

ROOT = Path(__file__).resolve().parents[1]


def test_evidence_for_every_published_id():
    with ZipFile(ROOT / "docs/quality-0.21.0.zip") as archive:
        items = json.loads(archive.read("quality.json"))["items"]
        inventory = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode())))
        summary = json.loads(archive.read("summary.json"))
    entries = ra.search()
    assert len(entries) == summary["presets"] == len(items)
    assert len(ra.designs()) == summary["designs"]
    assert {e.name for e in entries} == set(items)
    assert summary["designs_Q1"] >= 539
    assert summary["designs_with_reference"] >= 4016
    assert not summary.get("check grasp annotation")
    seen = {}
    for entry, row in zip(entries, inventory, strict=True):
        n = entry.name
        assert row["id"] == n
        assert row["physical_basis"] == (
            "supplier dimensions, estimated mass" if entry.family == "lab_bottles" else "estimated"
        )
        quality = ra.quality(n)
        assert row["origin"] == quality.origin.kind
        assert row["creator"] == quality.origin.creator
        assert row["source_license"] == quality.origin.license
        assert row["model_source"] == quality.origin.source
        assert quality.origin.kind == (
            "adapted" if n in captures.MODELS or n == "rg_mobile_duo" else "created"
        )
        values = json.loads(json.dumps(asdict(quality)))
        assert all(items[n][k] == v for k, v in values.items()), n
        assert (ROOT / "src/roboassets" / quality.definition).is_file()
        assert quality.grade == ("Q1" if entry.product else "Q0")
        assert all((ref.scope == "product") == bool(entry.product) for ref in quality.references)
        for ref in quality.references:
            url = urlsplit(ref.source)
            assert url.scheme == "https" and url.hostname and url.path.strip("/"), n
            assert ref.name and ref.name.strip() == ref.name
        seen.setdefault(quality.group, set()).add(n)
    assert len(seen) == summary["groups"]
    for ids in seen.values():
        assert set(ra.configurations(next(iter(ids)))) == ids


def test_kitchen_model_definitions_link_to_the_current_construction():
    from roboassets.collection import cheese_planes, dough_whisk, ladles, whisks
    from roboassets.glassware import PICARDIE

    groups = {
        "collection/cheese_planes.py": cheese_planes.PLANES,
        "collection/dough_whisk.py": (dough_whisk.VARDAGEN,),
        "collection/whisks.py": whisks.WHISKS,
        "collection/ladles.py": ladles.LADLES,
        "glassware.py": PICARDIE,
    }
    for source, names in groups.items():
        for name in names:
            assert ra.quality(name).definition == source


def test_related_models_do_not_inherit_a_retail_identity():
    assert ra.quality("mustard_jar_90mm").grade == "Q1"
    for name in ra.configurations("mustard_jar_90mm"):
        if name != "mustard_jar_90mm":
            q = ra.quality(name)
            assert q.grade == "Q0" and q.references[0].scope == "default size"
    for name in ra.ROAD_IDS:
        q = ra.quality(name)
        if q.kind == "assembly":
            assert q.grade == "Q0"
            assert [r.scope for r in q.references] == ["chassis", "body"]
        else:
            assert q.grade == "Q1"
    with pytest.raises(KeyError):
        ra.quality("invalid_preset")


def test_all_free_grasp_tags_resolve_to_points():
    with ZipFile(ROOT / "docs/quality-0.21.0.zip") as archive:
        items = json.loads(archive.read("quality.json"))["items"]
    for e in ra.search(motion="free", interaction="grasp"):
        ref = items[e.name]["annotation"]
        asset = ra.reference(ref) if ref else ra.load(e.name)
        assert any("grasp" in s.actions for s in asset.sites), e.name


def test_free_grasp_sites_are_discoverable():
    tagged = {e.name for e in ra.search(motion="free", interaction="grasp")}
    missing = [
        e.name
        for e in ra.search(motion="free")
        if e.name not in tagged and "grasp" in ra.load(e.name).affordances()
    ]
    assert not missing


def test_creation_order_survives_rebuilds_and_new_widths():
    import runpy

    batches = runpy.run_path(str(ROOT / "examples/audit_catalog.py"))["design_batches"]
    cup = ra.design_for("cup")
    line = ra.design_for("sandstone_citadel_203mm")
    previous = {"cup": {"added_batch": 2}, line.default_id: {"added_batch": 1}}
    designs = [cup, line, ra.design_for("egg"), ra.design_for("radish")]
    order = batches(designs, previous)
    assert order["cup"] == 2
    assert {order[name] for name in line.preset_ids} == {1}
    assert order["egg"] == order["radish"] == 3
    published = {name: {"added_batch": n} for name, n in order.items()}
    assert batches(reversed(designs), published) == order
