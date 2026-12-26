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
    assert len(rows) == len(presets) == 1652
    assert {r["id"] for r in rows} == presets
    assert len({r["default_id"] for r in rows}) == 1252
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
    ["scan_ecoforms_garden_pot_gp16aturquois", "brass_hammer_280mm", "pbr_dash_pizza_griddle"],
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
    assert len(variants) == 134
    assert len(seen) == 1179
    assert set(variants["stock/mallets"]) == {t.default_id for t in ra.designs(family="mallets")}
