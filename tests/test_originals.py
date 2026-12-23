"""Validate the ten original packs as distributed, including the native twins."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import roboassets as ra
from roboassets.collection import originals

DOCS = Path(__file__).parents[1] / "docs"


def test_original_releases():
    with (DOCS / "originals.csv").open(encoding="utf8") as stream:
        inventory = list(csv.DictReader(stream))
    names = [n for group in originals.PACKS.values() for n in group]
    assert [r["id"] for r in inventory] == names
    assert len(names) == len(set(names)) == 1000
    assert set(names) == originals.DESIGNS.keys() | originals.FIXTURES.keys()
    assert len(originals.FIXTURES) == 200
    hashes = {r["id"]: r for r in inventory}
    for field in ("glb_sha256", "preview_sha256"):
        assert len({row[field] for row in inventory}) == 1000
    counts = Counter()
    for pack, ids in originals.PACKS.items():
        with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as files:
            index = json.loads(files.read("index.json"))["models"]
            assert len(index) == 100
            rows = csv.DictReader(io.StringIO(files.read("inventory.csv").decode()))
            for n, item, row in zip(ids, index, rows, strict=True):
                assert n == row["id"] == item["name"]
                assert not row["product"] and not row["source"] and not item["product"]
                model = ra.load(n)
                assert ra.quality(n).origin.kind == "created"
                assert model.movable == (n in originals.DESIGNS)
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
    assert counts == {"slide": 460, "hinge": 560}
