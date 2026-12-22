"""Check the six product packs against their references and shipped files."""

import csv
import json
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import daily

DOCS = Path(__file__).parents[1] / "docs"


def test_daily_products():
    with (DOCS / "daily.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(daily.MODELS) == 1000
    assert len({row["source"] for row in rows}) == 1000
    existing = {
        e.product.source.rstrip("/")
        for e in ra.search()
        if e.product and e.name not in daily.MODELS
    }
    assert not existing.intersection(row["source"].rstrip("/") for row in rows)
    assert {k: len(v) for k, v in daily.PACKS.items()} == {
        "appliances160": 160,
        "electronics160": 160,
        "groceries200": 200,
        "tools160": 160,
        "bath160": 160,
        "household160": 160,
    }
    published = iter(rows)
    previews = set()
    glbs = set()
    layouts = {}
    for pack, names in daily.PACKS.items():
        path = DOCS / f"{pack}-{version('roboassets')}.zip"
        with ZipFile(path) as archive:
            assert archive.testzip() is None
            models = json.loads(archive.read("index.json"))["models"]
            inventory = csv.DictReader(archive.read("inventory.csv").decode().splitlines())
            for n, entry, local in zip(names, models, inventory, strict=True):
                row = next(published)
                v = daily.MODELS[n]
                assert row["archive"] == path.name and row["pack"] == pack
                assert row["id"] == entry["name"] == local["id"] == n
                assert row["form"] == v.form
                assert row["family"] == entry["family"] == daily.GROUPS[pack][0]
                assert int(row["number"]) == len(glbs) + 1
                asset = ra.load(n)
                assert (
                    asset.product.source
                    == entry["product"]["source"]
                    == row["source"]
                    == local["source"]
                )
                assert asset.product.name == row["product"] == local["product"]
                assert ra.ggg.loads(archive.read(row["ggg"])) == asset
                assert asset.movable and not asset.joints
                assert entry["motion"] == "free" and set(entry["interactions"]) == {
                    "grasp",
                    "place",
                }
                assert sum(p.collision for p in asset.parts) == 1
                assert sum(p.mass for p in asset.parts) * 1000 == pytest.approx(
                    float(row["estimated_g"])
                )
                size = np.ptp(asset.bounds, axis=0) * 1000
                assert size == pytest.approx([float(row[f"estimated_{a}_mm"]) for a in "xyz"])
                assert size == pytest.approx(entry["size"])
                key = tuple(sorted((p.size, p.center, p.profile) for p in asset.parts if p.visible))
                assert row["shared_layout_with"] == layouts.get(key, "")
                layouts.setdefault(key, n)
                for field in ("glb", "ggg", "preview"):
                    assert row[field] == local[field]
                preview = archive.read(row["preview"])
                assert preview[:4] == b"RIFF" and preview[8:12] == b"WEBP"
                previews.add(sha256(preview).digest())
                data = archive.read(row["glb"])
                assert data[:4] == b"glTF"
                digest = sha256(data).hexdigest()
                assert digest == row["glb_sha256"] and digest not in glbs, n
                glbs.add(digest)
    assert len(layouts) == 923
    assert len(glbs) == len(previews) == 1000
