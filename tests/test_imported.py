"""The same model IDs work in Studio, portable files and Python."""

import json
import os
import subprocess
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets import imported

ROOT = Path(__file__).resolve().parents[1]


def test_bundled_utensils_are_discoverable_by_use_without_extending_native_pools():
    data = ROOT / "src/roboassets/data"
    groups = json.loads((data / "imported_types.json").read_text())
    ids = [key for members in groups.values() for key in members]
    assert len(ids) == len(set(ids)) == 12
    assert set(ids) == {row["name"] for row in json.loads((data / "imported.json").read_text())}
    for kind, members in groups.items():
        assert set(members) == {
            e.name for e in ra.search(source="lightwheel", object_type=kind) if e.name in ids
        }
        assert set(members).isdisjoint(ra.models_for(kind, catalog=True))
    ladle = "robocasa_lightwheel_wooden_spoon_woodenspoon008"
    assert ladle in {e.name for e in ra.search(scope="installed", object_type="soup ladle")}
    assert ladle not in {e.name for e in ra.search(object_type="soup ladle")}
    assert "cooking_paddle" in ra.list_object_types(source="lightwheel")
    assert ra.object_type("robocasa_lightwheel_wooden_spoon_woodenspoon007") == "pasta_server"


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


def test_layout_keeps_one_credit_for_repeated_utensils(tmp_path):
    key = "robocasa_lightwheel_wooden_spoon_woodenspoon001"
    model = ra.load(key)
    original = imported.rows()[key]
    for modified in (False, True):
        other = model
        if modified:
            (part,) = model.parts
            other = replace(model, parts=(replace(part, mass=0.09),))
        path = tmp_path / f"utensils-{modified}.zip"
        ra.save_layout(
            path,
            "home",
            [
                ra.Place("one", model),
                ra.Place("two", other, (1, 0, 0)),
                ra.Place("cup", ra.load("cup"), (2, 0, 0)),
            ],
        )
        with ZipFile(path) as archive:
            index = json.loads(archive.read("index.json"))
            (credit,) = json.loads(archive.read("object-sources.json"))
        assert list(index["origins"]) == [key]
        origin = index["origins"][key]
        assert origin["note"].startswith(original["quality"]["origin"]["note"])
        assert ("differing from the catalog" in origin["note"]) == modified
        assert credit["id"] == key
        assert credit["credit"] == origin["creator"] == "Lightwheel AI"
        assert credit["source"] == origin["source"]
        assert credit["license"] == "https://creativecommons.org/licenses/by/4.0/"
        assert credit["changes"] == origin["note"]
        assert credit["catalog_ggg_sha256"] == index["sets"]["home"][0]["sha256"]


def test_import_directory_can_be_shared_with_a_wheel(tmp_path):
    key = "robocasa_local_test"
    record = ra.ggg.dumps(replace(ra.load("cup"), name=key), inline=True)
    folder = tmp_path / "conversion"
    (folder / "models").mkdir(parents=True)
    (folder / "models" / f"{key}.ggg").write_bytes(record)
    row = dict(imported.rows()["robocasa_lightwheel_wooden_spoon_woodenspoon001"])
    row.update(name=key, family="cup", local=True, digests={"ggg": sha256(record).hexdigest()})
    (folder / "index.json").write_text(json.dumps([row]))
    # The package reads its import paths at startup. A later chdir must not
    # switch the source of the files underneath the cached index.
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from roboassets import imported, object_type, search, models_for; import os; os.chdir('conversion'); "
            f"assert object_type('{key}') == 'cup'; "
            f"assert '{key}' in [e.name for e in search(object_type='cup', scope='installed')]; "
            f"assert '{key}' not in models_for('cup', catalog=True); "
            "assert object_type('robocasa_blenders_blender001_blender001_lid') is None; "
            f"assert imported.load('{key}').name == '{key}'",
        ],
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "ROBOASSETS_ROBOCASA": folder.name},
        check=True,
    )


def test_local_models_when_installed(tmp_path):
    if not (imported.LOCAL / "index.json").is_file():
        pytest.skip("Local geometry not installed")
    items = ra.search(source="robocasa")
    assert len(items) == 3784
    assert all(e.object_type for e in items)
    for kind, count in [
        ("blender", 25),
        ("blender_lid", 25),
        ("tomato", 17),
        ("tomato_slice", 12),
        ("pizza_wheel", 6),
    ]:
        local = ra.search(source="robocasa", object_type=kind)
        assert len(local) == count
        assert set(ra.models_for(kind, catalog=True)).isdisjoint(e.name for e in local)
    assert not ra.search(scope="active", source="robocasa", object_type="tomato")
    assert len(ra.designs("RoboCasa365")) == 3755
    assert len(ra.search(source="robocasa", motion="articulated")) == 500
    for name, provider in [
        ("robocasa_objaverse_apple_apple_0", "objaverse"),
        ("robocasa_aigen_objs_apple_apple_0", "luma"),
    ]:
        assert ra.load(name).movable
        assert "unverified" in ra.quality(name).origin.license
        assert name in {x.name for x in ra.search(source=provider)}
        path = tmp_path / f"{provider}.zip"
        ra.save_layout(path, "kitchen", [ra.Place("apple", ra.load(name))])
        with ZipFile(path) as archive:
            origin = json.loads(archive.read("index.json"))["origins"][name]
            (credit,) = json.loads(archive.read("object-sources.json"))
        assert credit["license"] == origin["license"] == ra.quality(name).origin.license
        assert credit["id"] == name
        assert "Local import" in credit["changes"]
    model = ra.load("robocasa_microwaves_microwave011")
    assert len(model.joints) == 2
    door = model.joints[0]
    assert door.travel == pytest.approx(np.pi / 2)
    assert door.axis == (0, 0, -1)
    assert any(p.link == door.name for p in model.parts)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
