import csv
import json
from pathlib import Path

import pytest

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]


def test_geometry_queue_has_each_archived_width_once():
    with (ROOT / "docs/reviews/geometry-product.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    from examples.audit_geometry_archive import studio_data

    assert studio_data(rows) == json.loads((ROOT / "studio/data/geometry-checks.json").read_text())
    presets = {e.name for e in ra.search(scope="archive") if ra.catalog_status(e.name) == "review"}
    assert len(rows) == len(presets) == 483
    assert {r["id"] for r in rows} == presets
    assert len({r["default_id"] for r in rows}) == 123
    notes = json.loads((ROOT / "studio/data/archive-evidence.json").read_text())
    for r in rows:
        default = ra.design_for(r["id"]).default_id
        assert r["default_id"] == default
        assert json.loads(r["evidence"]) == notes[default]
        assert r["decision"] == "hold"
        assert int(r["triangles"]) > int(r["collapsed_faces"]) >= 0
        assert len(bytes.fromhex(r["glb_sha256"])) == 32
        if r["pair"] in ("missing", "fixed"):
            assert not any(r[k] for k in ("span_mm", "left_gap_mm", "right_gap_mm"))
        else:
            assert float(r["span_mm"]) > 0
            assert min(float(r[k]) for k in ("left_gap_mm", "right_gap_mm")) >= 0


@pytest.mark.parametrize(
    "name",
    ["fruit", "card_file_divider_280mm", "aftercare_tube_44mm"],
)
def test_geometry_measurements_match_release(name):
    pytest.importorskip("trimesh")
    from zipfile import ZipFile

    from examples.audit_geometry_archive import check_mesh

    with (ROOT / "docs/reviews/geometry-product.csv").open() as stream:
        row = next(r for r in csv.DictReader(stream) if r["id"] == name)
    with ZipFile(ROOT / "docs" / row["archive"]) as archive:
        data = archive.read(f"{row['family']}/{name}.glb")
    for k, v in check_mesh(data, ra.simulation_asset(name)).items():
        assert str(v) == row[k]


def test_shared_constructions_are_grouped_before_promotion():
    from examples.geometry_groups import GROUPS, groups

    variants = json.loads(GROUPS.read_text())
    assert variants == groups()
    seen = set()
    for key, ids in variants.items():
        assert len(ids) > 1 and not seen.intersection(ids)
        seen.update(ids)
        assert all(ra.design_for(name).default_id == name for name in ids)
        active = [name for name in ids if ra.catalog_status(name) == "active"]
        assert len(active) <= 1, (key, active)
    assert len(variants) == 23
    assert len(seen) == 106
    assert "stock/mallets" not in variants


def test_inspected_products_are_available_with_original_findings():
    from examples.audit_geometry_archive import studio_data
    from examples.geometry_groups import groups

    with (ROOT / "docs/reviews/real-products.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    products = {e.name: e for e in ra.search(collection="products", scope="active")}
    assert len(products) == 6176 and not ra.search(collection="products", scope="archive")
    # The rigid generic board had been linked to a package of thin plastic mats.
    assert "cutting_board" not in products
    assert ra.quality("cutting_board").references[0].scope == "design"
    assert any(r.name == "cutting_board" for r in ra.search(scope="active"))
    assert len(rows) == len({r["id"] for r in rows}) == 1829
    for r in rows:
        entry = products[r["id"]]
        assert entry.product.name == r["product"] and entry.product.source == r["source"]
        assert ra.catalog_review(entry.name) == r["reason"]
        assert r["motion"] == "free" and r["native"] == "pass" and r["packet"] == "default"
        assert int(r["triangles"]) > int(r["collapsed_faces"]) >= 0
    for key in ("glb_sha256", "native_sha256", "preview_sha256"):
        assert len({bytes.fromhex(r[key]) for r in rows}) == len(rows)
    checks = json.loads((ROOT / "studio/data/product-checks.json").read_text())
    assert checks == studio_data(rows)
    assert sum(max(c.get("gaps", [0])) > 1 for c in checks.values()) == 836
    assert sum(bool(c.get("missing")) for c in checks.values()) == 12
    variants = json.loads((ROOT / "studio/data/product-groups.json").read_text())
    assert variants == groups(products=True)
    assert len(variants) == 123
    assert len({n for names in variants.values() for n in names}) == 1067


def test_extended_scope_preserves_every_legacy_entry_and_preset():
    for lookup in (ra.designs, ra.search):
        extended = lookup(scope="extended")
        assert extended == lookup(scope="archive")
        assert extended
    active = {e.name for e in ra.search(scope="active")}
    extended = {e.name for e in ra.search(scope="extended")}
    assert not active & extended
    assert active | extended == {e.name for e in ra.search()}


@pytest.mark.parametrize("command", ["list", "designs"])
def test_extended_cli_preserves_archive_queries(command, monkeypatch, capsys):
    from roboassets.__main__ import main

    def listing(scope):
        monkeypatch.setattr("sys.argv", ["roboassets", command, "anvil_to_tower", "--scope", scope])
        main()
        return capsys.readouterr().out

    assert "anvil_to_tower" in listing("extended")
    assert listing("archive") == listing("extended")
    assert not listing("active")
