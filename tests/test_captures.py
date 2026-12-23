"""Check every scanned object and artist prop in the released packs."""

import csv
import io
import json
import struct
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets import captures

DOCS = Path(__file__).parents[1] / "docs"


def test_inventory():
    models = captures.MODELS
    assert len(captures.PACKS) == 20
    assert len(models) == 1000
    assert sum(name.startswith("scan_") for name in models) == 850
    for field in ("name", "source", "sha256"):
        assert len({m[field] for m in models.values()}) == len(models)
    with (DOCS / "captures.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert [r["id"] for r in rows] == list(models)
    for field in (
        "gtin",
        "source_mesh_sha256",
        "source_texture_sha256",
        "source_view_sha256",
        "studio_view_sha256",
    ):
        values = [row[field] for row in rows if row[field]]
        assert len(set(values)) == len(values)
        if field != "gtin":
            assert len(values) == len(models)
    for row in rows:
        name = row["id"]
        model = models[name]
        assert row["source"] == model["source"] == ra.quality(name).references[0].source
        assert row["author"] == model["credit"]
        assert row["sha256"] == model["sha256"]
        assert bool(ra.product(name)) == name.startswith("scan_")


@pytest.mark.parametrize("pack", captures.PACKS)
def test_download(pack):
    trimesh = pytest.importorskip("trimesh")
    with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as archive:
        names = captures.PACKS[pack]
        inventory = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode())))
        assert len(names) == 50
        assert [r["id"] for r in inventory] == list(names)
        assert b"Google LLC" in archive.read("README.txt")
        for name in names:
            spec = captures.MODELS[name]
            model = ra.load(name)
            stem = spec["family"] + "/" + name
            assert ra.ggg.loads(archive.read(stem + ".ggg")) == model
            assert model.movable and len(model.sites) == 2 and not model.joints
            data = captures.checked(name, archive.read(stem + ".glb"))
            length = struct.unpack_from("<I", data, 12)[0]
            doc = json.loads(data[20 : 20 + length])
            assert len(doc["buffers"]) == 1 and "uri" not in doc["buffers"][0]
            assert doc["images"] and all("bufferView" in im for im in doc["images"])
            assert all(
                "TEXCOORD_0" in p["attributes"]
                for mesh in doc["meshes"]
                for p in mesh["primitives"]
            ), name
            mesh = trimesh.load_scene(
                io.BytesIO(data), file_type="glb", process=False, skip_materials=True
            ).to_geometry()
            assert len(mesh.faces) == spec["faces"] > 0
            assert np.isfinite(mesh.vertices).all()
            points = mesh.vertices[:, [0, 2, 1]] * [1, -1, 1]
            assert np.allclose([points.min(0), points.max(0)], model.bounds, atol=1e-5), name


def test_export(tmp_path, monkeypatch):
    name = next(iter(captures.MODELS))
    model = ra.load(name)
    path = tmp_path / "sample.glb"
    ra.export(model, path)
    assert path.read_bytes() == captures.visual(name)
    assert ra.import_asset(path) == model
    with pytest.raises(ValueError, match="checksum"):
        captures.checked(name, b"wrong")
    monkeypatch.setenv("ROBOASSETS_PACKS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="ROBOASSETS_PACKS"):
        ra.export(model, path)
