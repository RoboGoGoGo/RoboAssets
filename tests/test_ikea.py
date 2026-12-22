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
    assert len({row["basis"] for row in inventory}) == 943
    with (DOCS / "ikea-review.csv").open(encoding="utf-8") as stream:
        review = {r["id"]: r for r in csv.DictReader(stream)}
    with (DOCS / "reviews/ikea-149.csv").open(encoding="utf-8") as stream:
        revisions = {r["id"]: r for r in csv.DictReader(stream)}
    assert len(revisions) == 149
    assert len(review) == 386
    assert sum(bool(r["previous_duplicate_of"]) for r in review.values()) == 146
    assert sum(not r["previous_listing_axes"] for r in review.values()) == 275
    assert sum(r["estimated_axes"] == "xyz" for r in review.values()) == 195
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
                if name in revisions:
                    current = revisions.pop(name)
                    for field in ("basis", "finish", "x_mm", "y_mm", "z_mm", "source", "joints"):
                        assert current[field] == ref[field]
                    assert current["sha256"] == digest.hex()
                if name in review:
                    record = review.pop(name)
                    for field in ("basis", "finish", "x_mm", "y_mm", "z_mm", "source"):
                        assert record[field] == ref[field]
                    assert record["sha256"] == digest.hex() != record["previous_sha256"]
                    assert record["previous_duplicate_of"] or not record["previous_listing_axes"]
                    assert bool(record["drawing_axes"]) == bool(record["drawing"])
                    axes = record["listing_axes"] + record["drawing_axes"]
                    assert sorted(axes + record["estimated_axes"]) == list("xyz")
                    assert sorted(axes) == [a for a in "xyz" if ref[f"listing_{a}_mm"]]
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
    assert not review
    assert not revisions
    assert (count, fixtures, joints) == (2390, 400, 1235)
    assert len(layouts) == 2212
    assert len(meshes) == 2390


def test_reference_specific_assemblies():
    def layout(name):
        return [(p.profile, p.size, p.center) for p in ra.load("ikea_" + name).parts if p.visible]

    # The remote and water sensor have the same envelope but different controls.
    assert len({tuple(layout(sku)) for sku in ("80617876", "50617769", "70617457")}) == 3
    assert ikea.MODELS["ikea_50601240"].height == 254
    assert ikea.MODELS["ikea_40611367"].height == 610
    assert ikea.MODELS["ikea_50612781"][3:5] == (51, 203)
    for sku, kind, count in (
        ("s59417619", "drawer", 10),
        ("s19297138", "basket", 7),
        ("s29629463", "drawer", 4),
    ):
        joints = ra.load("ikea_" + sku).joints
        assert len(joints) == count
        assert all(j.name.startswith(kind) for j in joints)
