"""The same model IDs work in Studio, portable files and Python."""

import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets import imported

ROOT = Path(__file__).resolve().parents[1]


def test_bundled_entries(tmp_path):
    rows = json.loads((ROOT / "src/roboassets/data/imported.json").read_text())
    names = {row["name"] for row in rows}
    assert len(names) == 12
    assert names == {e.name for e in ra.search(source="robocasa", family="wooden_spoon")}
    assert names == {e.default_id for e in ra.designs(source="lightwheel", family="wooden_spoon")}
    assert names == {
        e.name for e in ra.search("wooden spoon", scope="installed") if e.name in names
    }
    assert names == {e.name for e in ra.search("RoboCasa365 wooden spoon")}
    assert not ra.search(scope="active", source="robocasa")
    with ZipFile(ROOT / "docs/imported-0.21.0.zip") as pack:
        assert json.loads(pack.read("index.json")) == rows
        for row in rows:
            name = row["name"]
            asset = ra.load(name)
            assert asset == ra.create(name) == ra.simulation_asset(name)
            assert ra.create(ra.design_for(name).key) == asset
            assert ra.catalog_status(name) == "imported"
            assert asset.movable and len(asset.sites) == 2
            assert ra.quality(name).origin.license == "CC BY 4.0"
            np.testing.assert_allclose(np.ptp(asset.bounds, 0) * 1000, row["size"], atol=1e-4)
            assert ra.ggg.dumps(asset) == pack.read(name + ".ggg")
            assert ra.ggg.loads(pack.read(name + ".ggg")) == asset
            for ext, h in row["digests"].items():
                assert sha256(pack.read(name + "." + ext)).hexdigest() == h
            path = tmp_path / f"{name}.glb"
            ra.export(asset, path)
            data = path.read_bytes()
            assert data == pack.read(path.name)
            flags = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])["asset"][
                "extras"
            ]
            assert flags["collection"] == "RoboCasa365"
            assert flags["creator"] == "Lightwheel AI"
            assert flags["collection_license"] == "https://creativecommons.org/licenses/by/4.0/"
            assert flags["source_file"] in ra.quality(name).origin.note
            assert ra.import_asset(path) == asset


def test_local_models_when_installed():
    if not (imported.LOCAL / "index.json").is_file():
        pytest.skip("Local geometry not installed")
    items = ra.search(source="robocasa")
    assert len(items) == 3784
    assert len(ra.designs("RoboCasa365")) == 3755
    assert len(ra.search(source="robocasa", motion="articulated")) == 500
    for name, provider in [
        ("robocasa_objaverse_apple_apple_0", "objaverse"),
        ("robocasa_aigen_objs_apple_apple_0", "luma"),
    ]:
        assert ra.load(name).movable
        assert "unverified" in ra.quality(name).origin.license
        assert name in {x.name for x in ra.search(source=provider)}
    model = ra.load("robocasa_microwaves_microwave011")
    assert len(model.joints) == 2
    door = model.joints[0]
    assert door.travel == pytest.approx(np.pi / 2)
    assert door.axis == (0, 0, -1)
    assert any(p.link == door.name for p in model.parts)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
