"""Validate the original packs as distributed, including the native twins."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import pytest

import roboassets as ra
from roboassets.collection import craft, habitat, living, operate, originals

DOCS = Path(__file__).parents[1] / "docs"


@pytest.mark.parametrize(
    "collection,inventory_file,total,hinges,slides",
    [
        (originals, "originals.csv", 1000, 560, 460),
        (living, "living.csv", 2000, 360, 1070),
        (habitat, "habitat.csv", 2000, 440, 1000),
        (craft, "craft.csv", 2000, 1050, 1410),
        (operate, "operate.csv", 2000, 1000, 5800),
    ],
)
def test_original_releases(collection, inventory_file, total, hinges, slides):
    with (DOCS / inventory_file).open(encoding="utf8") as stream:
        inventory = list(csv.DictReader(stream))
    names = [n for group in collection.PACKS.values() for n in group]
    assert [r["id"] for r in inventory] == names
    assert len(names) == len(set(names)) == total
    assert set(names) == collection.DESIGNS.keys() | collection.FIXTURES.keys()
    assert len(collection.FIXTURES) == (total if collection is operate else total // 5)
    hashes = {r["id"]: r for r in inventory}
    for field in ("glb_sha256", "preview_sha256"):
        assert len({row[field] for row in inventory}) == total
    counts = Counter()
    for pack, ids in collection.PACKS.items():
        with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as files:
            index = json.loads(files.read("index.json"))["models"]
            assert len(index) == 100
            rows = csv.DictReader(io.StringIO(files.read("inventory.csv").decode()))
            for n, item, row in zip(ids, index, rows, strict=True):
                assert n == row["id"] == item["name"]
                assert not row["product"] and not row["source"] and not item["product"]
                model = ra.load(n)
                assert ra.quality(n).origin.kind == "created"
                assert not ra.quality(n).references
                assert hashes[n]["archive"] == Path(files.filename).name
                assert int(hashes[n]["hinges"]) == sum(j.pivot is not None for j in model.joints)
                assert int(hashes[n]["slides"]) == sum(j.pivot is None for j in model.joints)
                assert model.movable == (n in collection.DESIGNS)
                assert ra.ggg.loads(files.read(row["ggg"])) == model
                assert len(item.get("joints", [])) == len(model.joints)
                counts.update("hinge" if j.pivot else "slide" for j in model.joints)
                for key in ("glb", "preview", "ggg"):
                    data = files.read(row[key])
                    assert sha256(data).hexdigest() == hashes[n][key + "_sha256"]
                data = files.read(row["glb"])
                doc = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
                assert {node["name"] for node in doc["nodes"] if "mesh" in node} == {
                    p.name for p in model.parts if p.visible
                }
                assert all("bufferView" in image for image in doc["images"])
                assert any(
                    "normalTexture" in mat
                    and "metallicRoughnessTexture" in mat["pbrMetallicRoughness"]
                    for mat in doc["materials"]
                )
    assert counts == {"slide": slides, "hinge": hinges}
