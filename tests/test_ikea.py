"""Verify SKU coverage separately from mesh and layout counts."""

import csv
import io
import json
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import roboassets as ra
from roboassets.collection import ikea

DOCS = Path(__file__).parents[1] / "docs"


def test_ikea_release():
    with (DOCS / "ikea.csv").open(encoding="utf-8") as stream:
        inventory = list(csv.DictReader(stream))
    assert len(inventory) == len(ikea.MODELS) == 2390
    assert len({row["sku"] for row in inventory}) == 2390
    assert len({row["source"] for row in inventory}) == 2390
    assert len({row["listing_category"] for row in inventory}) == 251
    assert len({row["basis"] for row in inventory}) == 660
    earlier = {
        entry.product.source.rstrip("/").split("-")[-1]
        for entry in ra.search()
        if entry.product and entry.name not in ikea.MODELS and "ikea.com/" in entry.product.source
    }
    assert not earlier.intersection(row["sku"].lower() for row in inventory)
    published = iter(inventory)
    meshes = {}
    layouts = set()
    fixtures = joints = count = 0
    for pack, ids in ikea.PACKS.items():
        path = DOCS / f"{pack}-{version('roboassets')}.zip"
        with ZipFile(path) as archive:
            assert archive.testzip() is None
            entries = json.loads(archive.read("index.json"))["models"]
            local = csv.DictReader(io.StringIO(archive.read("inventory.csv").decode()))
            for name, entry, row in zip(ids, entries, local, strict=True):
                ref = next(published)
                count += 1
                assert int(ref["number"]) == count
                assert ref["archive"] == path.name
                assert (
                    name == entry["name"] == row["id"] == ref["id"] == "ikea_" + ref["sku"].lower()
                )
                assert ref["basis"] == ikea.MODELS[name].basis
                model = ra.load(name)
                assert (
                    ref["source"]
                    == row["source"]
                    == entry["product"]["source"]
                    == model.product.source
                )
                assert ref["source"].rstrip("/").endswith("-" + ref["sku"].lower())
                assert ref["product"] == row["product"] == model.product.name
                assert ra.ggg.loads(archive.read(row["ggg"])) == model
                assert archive.read(row["preview"])[8:12] == b"WEBP"
                fixtures += bool(model.joints)
                joints += len(model.joints)
                for j, meta in zip(model.joints, entry.get("joints", []), strict=True):
                    assert meta["name"] == j.name
                    assert meta["travel"] == j.travel
                    assert meta["members"] == [
                        p.name for p in model.parts if p.visible and p.link == j.name
                    ]
                key = tuple(sorted((p.size, p.center, p.profile) for p in model.parts if p.visible))
                layouts.add(key)
                if ref["shared_layout_with"]:
                    other = ra.load(ref["shared_layout_with"])
                    assert key == tuple(
                        sorted((p.size, p.center, p.profile) for p in other.parts if p.visible)
                    )
                data = archive.read(row["glb"])
                digest = sha256(data).digest()
                assert ref["same_glb_as"] == meshes.get(digest, "")
                meshes.setdefault(digest, name)
                assert data[:4] == b"glTF" and len(data) == int.from_bytes(data[8:12], "little")
                gltf = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
                assert {n["name"] for n in gltf["nodes"] if "mesh" in n} == {
                    p.name for p in model.parts if p.visible
                }
                assert all("bufferView" in image for image in gltf["images"])
                assert any(
                    "normalTexture" in mat
                    and "metallicRoughnessTexture" in mat["pbrMetallicRoughness"]
                    and "baseColorTexture" in mat["pbrMetallicRoughness"]
                    for mat in gltf["materials"]
                )
    assert (count, fixtures, joints) == (2390, 400, 1228)
    assert len(layouts) == 1973
    assert len(meshes) == 2244
