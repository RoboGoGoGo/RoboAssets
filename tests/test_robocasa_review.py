"""Audit RoboCasa provenance without importing the optional simulator."""

import csv
from collections import Counter
from pathlib import Path

import pytest

REVIEW = Path(__file__).resolve().parents[1] / "docs/reviews"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"


def test_collection_license_and_item_review():
    with (REVIEW / "robocasa.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len({row["source_file"] for row in rows}) == len(rows)
    assert Counter(row["kind"] for row in rows) == {
        "object": 3105,
        "fixture": 681,
        "layout": 60,
        "style": 60,
    }
    assert sum("|" in row["categories_or_split"] for row in rows) == 29
    assert Counter(row["status"] for row in rows) == {
        "Bundled": 12,
        "Local import": 3772,
        "Procedural template": 2,
        "Scene configuration": 120,
    }
    assert len({row["catalog_id"] for row in rows if row["catalog_id"]}) == 3784
    for row in rows:
        assert bool(row["catalog_id"]) == (row["status"] in {"Bundled", "Local import"})
        assert row["collection"] == "RoboCasa365"
        assert row["collection_license"] == "CC BY 4.0"
        assert row["collection_license_url"] == LICENSE
        assert row["origin"] and row["item_review"]
        if row["source_file"].startswith("objects/objaverse/"):
            assert "individual license" in row["item_review"]
            assert row["status"] == "Local import"
    pilot = {row["source_file"] for row in rows if row["status"] == "Bundled"}
    assert pilot == {
        f"objects/lightwheel/wooden_spoon/WoodenSpoon{i:03d}/model.xml" for i in range(1, 13)
    }


def test_credits_on_each_preview():
    image = pytest.importorskip("PIL.Image")
    page = (REVIEW / "robocasa.md").read_text(encoding="utf-8")
    assert f"[by]: {LICENSE}" in page
    for i in range(1, 13):
        name = f"WoodenSpoon{i:03d}"
        path = f"robocasa/{name}.png"
        (line,) = [line for line in page.splitlines() if path in line]
        assert "Lightwheel AI via [RoboCasa365][source]" in line and "[CC BY 4.0][by]" in line
        with image.open(REVIEW / path) as preview:
            assert preview.info["License"] == LICENSE
            credit = preview.info["Copyright"]
            assert all(key in credit for key in (name, "Lightwheel AI", "RoboCasa365", LICENSE))
            assert ("five zero-area triangles" in credit) == (i == 11)
            preview.verify()
