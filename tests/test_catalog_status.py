import csv
import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import pytest

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]


def test_published_status_covers_every_preset_and_matches_evidence():
    from examples.screen_catalog import STATUS, screen

    statuses = json.loads(STATUS.read_text())
    assert statuses == screen()
    assert set(statuses) == {e.name for e in ra.search()}
    active = {t.default_id for t in ra.designs(scope="active")}
    assert active == set((ROOT / "docs/reviews/active-ids.txt").read_text().splitlines())
    assert len(active) == 9463
    assert len(ra.search(scope="active")) == 13660
    assert len(ra.designs(scope="archive")) == 11322
    assert len(ra.search(scope="archive")) == 11774
    for design in ra.designs():
        assert {ra.catalog_status(n) for n in design.preset_ids} == {statuses[design.default_id]}


def test_held_ids_remain_addressable():
    for name, status in [
        ("spool_tree_supply_sewing_desk", "furnished"),
        ("anvil_to_tower", "modular"),
        ("prop_brass_diya_lantern", "grasp"),
        ("filament_reel", "preview"),
        ("fruit", "review"),
    ]:
        assert ra.catalog_status(name) == status
        assert ra.load(name).name == name
    assert not ra.search(scope="active", family="sewing_desks")
    assert len(ra.search(scope="archive", family="sewing_desks")) == 100
    assert ra.designs(scope="active", family="refrigerators")
    with pytest.raises(KeyError):
        ra.catalog_status("does_not_exist")
    for search in (ra.search, ra.designs):
        with pytest.raises(ValueError):
            search(scope="typo")


def test_all_ikea_is_visible_with_prior_reviews_preserved():
    from examples.screen_catalog import REVIEWS_FILE, screening_results

    findings = screening_results()
    reviews = json.loads(REVIEWS_FILE.read_text())
    ikea = {e.name for e in ra.search() if e.product and e.product.name.startswith("IKEA ")}
    assert len(ikea) == 3500
    assert sum(n.startswith("ikea_") for n in ikea) == 2390
    assert {n: reviews[n] for n in ikea if n in reviews} == {
        n: findings[n] for n in ikea if findings[n] != "active"
    }
    for name in ikea:
        assert ra.catalog_status(name) == "active"
        assert ra.catalog_review(name) == reviews.get(name)
    assert ra.catalog_review("ikea_70421342") == "photo"


def test_unresolved_product_findings_remain_recorded():
    for path in ["daily-review.csv", "reviews/ikea-triage.csv", "reviews/ikea-grasps.csv"]:
        with (ROOT / "docs" / path).open(encoding="utf8") as f:
            for row in csv.DictReader(f):
                if (
                    "left_gap_mm" in row
                    and max(float(row[k]) for k in ("left_gap_mm", "right_gap_mm")) <= 1
                ):
                    continue
                assert ra.catalog_review(row["id"])


def test_preview_dismissal_does_not_clear_unrelated_flags():
    assert ra.catalog_status("refrigerator_four_door") == "active"
    assert ra.catalog_status("cloth_grille_monitor_amp") == "grid"


def test_grasp_review_measures_both_site_names_and_vertical_spans():
    from examples.screen_catalog import read
    from roboassets.grip import _opposing_grasp

    rows = {row["id"]: row for row in read("remaining-grasps.csv")}
    assert len(rows) == 7665
    assert sum(bool(r["span_mm"]) for r in rows.values()) == 5593
    for side in ("left", "right"):
        assert float(rows["pbr_serving_tongs"][side + "_gap_mm"]) == 0
    for name, span in (("oxo_y_peeler", 35.94), ("oxo_dough_cutter", 29.0)):
        row = rows[name]
        assert float(row["span_mm"]) == span
        assert float(row["left_gap_mm"]) == float(row["right_gap_mm"]) == 0
        with ZipFile(ROOT / "docs" / row["archive"]) as archive:
            data = archive.read(next(n for n in archive.namelist() if n.endswith(f"/{name}.glb")))
        assert row["glb_sha256"] == sha256(data).hexdigest()
        grasp = _opposing_grasp(ra.simulation_asset(name))
        assert (grasp is None) == (name == "oxo_dough_cutter")


def test_all_preview_digests_follow_the_released_studio_packs():
    from examples.audit_reuse import released_previews
    from examples.screen_catalog import REVIEWS, preview_history, read

    with ZipFile(REVIEWS / "reuse.zip") as archive:
        rows = csv.DictReader(io.StringIO(archive.read("reuse.csv").decode()))
        expected = {row["id"]: row["preview_sha256"] for row in rows}
    actual = {name: sha256(data).hexdigest() for name, data in released_previews(expected)}
    assert actual == expected
    assert len(preview_history()) == len(read("remaining-previews.csv")) + 6
    assert not any("picardie" in r["first"] for r in read("remaining-previews.csv"))


def test_archive_review_notes_match_the_published_audits():
    from examples.archive_evidence import build

    notes = json.loads((ROOT / "studio/data/archive-evidence.json").read_text())
    assert notes == build()
    assert "peer" not in notes["pbr_banana"]
    assert "bounding box" in notes["pbr_banana"]["finding"]
    assert notes["picardie_gray"]["reviewRevision"].startswith("4cc2660")
    assert notes["pbr_balloon_whisk"]["reviewRevision"].startswith("4cc2660")
    assert notes["pbr_balloon_whisk"]["peer"] == "ikea_70578205"
    tongs = notes["pbr_serving_tongs"]
    assert tongs["gaps"] == [15.639, 0.839]
    assert tongs["currentGaps"] == [0, 0]
    assert tongs["reviewRevision"].startswith("7361e87")
    assert "front-opening oven" in notes["pbr_dash_pizza_griddle"]["finding"]


def test_empty_furniture_stays_separate_from_bundled_equipment():
    from examples.screen_catalog import REVIEWS_FILE, screening_results

    findings = screening_results()
    restored = {
        n
        for n, reason in findings.items()
        if reason != "active" and ra.catalog_status(n) == "active"
    }
    # The historical cohorts stay intact as individual findings are repaired.
    assert restored == set(json.loads(REVIEWS_FILE.read_text()))
    assert "pbr_tillampad_grill_tongs" not in restored
    for name in restored:
        assert ra.catalog_review(name) == findings[name]
    for family in (
        "storage_towers",
        "writing_stations",
        "entryway_benches",
        "mirror_vanities",
        "storage_consoles",
        "dining_chairs",
        "padded_stools",
        "occasional_tables",
        "utility_carts",
    ):
        assert len(ra.designs(scope="active", family=family)) == 100
    for family in ("floral_counters", "screen_consoles", "sewing_desks", "production_desks"):
        entries = ra.search(family=family)
        assert len(entries) == 100 and all(
            ra.catalog_status(e.name) == "furnished" for e in entries
        )
    assert ra.catalog_status("tv_stand") == "furnished"
    assert ra.catalog_status("sewing_desk") == "active"
    assert ra.catalog_status("pbr_marble_side_table") == "active"
    assert ra.catalog_review("pbr_marble_side_table") == "grasp"
    assert ra.catalog_review("panel_folio_writing_desk") == "grid"
