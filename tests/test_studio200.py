"""Delivery checks against the archive served by Studio."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import DESIGNS
from roboassets.kitchen_knives import KNIVES

PACK = Path(__file__).parents[1] / "docs" / f"studio200-{version('roboassets')}.zip"
IDS = (*KNIVES, *DESIGNS)


def test_archive():
    with ZipFile(PACK) as archive:
        assert archive.testzip() is None
        inventory = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode())))
        index = json.loads(archive.read("index.json"))["models"]
        assert tuple(r["id"] for r in inventory) == tuple(e["name"] for e in index) == IDS
        assert len(set(IDS)) == len(IDS) == 200
        assert sorted(Counter(r["category"] for r in inventory).values()) == [25] * 8
        files = archive.namelist()
        assert len(files) == len(set(files))
        for suffix in (".glb", ".ggg", ".webp"):
            assert sum(f.endswith(suffix) for f in files) == 200
        unique = set()
        for number, row in enumerate(inventory, 1):
            name = row["id"]
            assert int(row["number"]) == number
            model = ra.load(name)
            assert row["source"] == model.product.source
            assert row["product"] == model.product.name
            assert ra.ggg.loads(archive.read(row["ggg"])) == model
            assert archive.read(row["preview"])[8:12] == b"WEBP"
            data = archive.read(row["glb"])
            assert data[:4] == b"glTF" and len(data) == int.from_bytes(data[8:12], "little")
            unique.add(sha256(data).digest())
            content = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
            assert {node["name"] for node in content["nodes"] if "mesh" in node} == {
                p.name for p in model.parts if p.visible
            }
            assert all("bufferView" in image for image in content["images"])
            assert any(
                "normalTexture" in mat
                and "baseColorTexture" in mat["pbrMetallicRoughness"]
                and "metallicRoughnessTexture" in mat["pbrMetallicRoughness"]
                for mat in content["materials"]
            )
        assert len(unique) == 200


def test_exported_surfaces():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("PIL")
    with ZipFile(PACK) as archive:
        for row in json.loads(archive.read("index.json"))["models"]:
            name = row["name"]
            raw = archive.read(f"{row['family']}/{name}.glb")
            scene = tm.load_scene(io.BytesIO(raw), file_type="glb", process=False)
            model = ra.load(name)
            expected = model.bounds[:, [0, 2, 1]].copy()
            expected[:, 2] = -expected[::-1, 2]
            np.testing.assert_allclose(scene.bounds, expected, atol=2e-7, err_msg=name)
            for mesh in scene.geometry.values():
                assert np.isfinite(mesh.vertex_normals).all(), name
                mesh.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=8)
                assert mesh.is_volume and mesh.area_faces.min() > 0, name


@pytest.mark.parametrize("name", IDS)
def test_contact_and_reset(name):
    pytest.importorskip("robophysics")
    model = ra.simulation_asset(name)
    assert model.fidelity == "L1"
    obj = ra.Place("sample", model, (0, 0, 0.01))
    start = obj.interaction_points()
    assert set(start) == {"left_side", "right_side"}
    world = ra.make_world([obj])
    world.step(steps=150)
    after = obj.interaction_points(world)
    world.reset()
    for key, point in start.items():
        assert np.isfinite(after[key]).all()
        np.testing.assert_allclose(point, obj.interaction_points(world)[key], atol=1e-9)
