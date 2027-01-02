"""Check Extended props independently of the conversion dependencies."""

import csv
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import pytest

from roboassets import ParallelGrip, construction_parts, ggg, models_for, object_type, props

DOCS = Path(__file__).resolve().parents[1] / "docs"


def test_types_cover_separate_packs_and_preserve_native_selection():
    data = DOCS.parent / "src" / "roboassets" / "data"
    groups = json.loads((data / "supplement_types.json").read_text())
    titles = json.loads((data / "prop_titles.json").read_text())
    keys = [name for members in groups.values() for name in members]
    all_props, all_parts = set(props.names()), set(construction_parts.names())
    assert len(keys) == len(set(keys)) == 4425
    assert set(keys) == all_props | all_parts
    assert set(titles) <= all_props
    for kind, names in groups.items():
        assert names and kind.isidentifier()
        assert all(object_type(name) == kind for name in names)
        assert set(names).isdisjoint(models_for(kind, catalog=True))
    assert not construction_parts.names(object_type="wheel")
    wheels = construction_parts.names(object_type="Construction wheel")
    assert wheels and set(wheels) == set(groups["construction_wheel"])
    assert not props.names(object_type="construction_wheel")


def test_prop_search_uses_display_corrections_but_preserves_pack_metadata():
    titles = [props.display_title(name) for name in props.names()]
    assert len(set(titles)) == len(titles) == 2025
    key = "prop_tomato_c8e19be6"
    assert props.names(key) == (key,)
    assert props.info(key)["original"] == "Apple With A Bite!"
    assert props.display_title(key) == "Bitten apple · Jake Carvey"
    assert key in props.names("bitten", object_type="Apple", family="props_groceries")
    assert key not in props.names("tomato")
    assert len(props.names(object_type="tomato")) == 2
    assert key not in props.names(object_type="tomato")
    assert props.names(object_type="countertop sink") == ("prop_salad_plate_4990f03c",)
    assert props.names(object_type="litter-scoop") == ("prop_scoop_411d1075",)


def test_prop_lookup(tmp_path, monkeypatch):
    name = "prop_birthday_cake_5dfc06cd"
    assert name in props.names("birthday cake", family="props_bakery")
    record = props.info(name)
    record["size"][0] = 0
    assert props.info(name)["size"][0] > 0
    monkeypatch.setenv("ROBOASSETS_PACKS", str(DOCS))
    assert sha256(props.visual(name)).hexdigest() == record["sha256"]
    monkeypatch.setenv("ROBOASSETS_PACKS", str(tmp_path))
    with pytest.raises(FileNotFoundError):
        props.visual(name)
    with pytest.raises(KeyError):
        props.load("unknown")


def test_all_prop_packs():
    names = set(props.names())
    assert len(names) == 2025
    with (DOCS / "reviews/props-pairs.csv").open() as file:
        reviewed = {r["id"] for r in csv.DictReader(file) if r["distinction"]}
    records = []
    for pack in sorted(DOCS.glob("props??-0.21.0.zip")):
        with ZipFile(pack) as archive:
            batch = json.loads(archive.read("index.json"))
            assert len(batch) == 45
            for row in batch:
                name = row["name"]
                assert row == props.info(name)
                assert pack.name == row["pack"] + "-0.21.0.zip"
                records.append(row)
                for ext, field in [("ggg", "native"), ("webp", "preview"), ("glb", "sha256")]:
                    data = archive.read(name + "." + ext)
                    assert sha256(data).hexdigest() == row[field]
                length = int.from_bytes(data[12:16], "little")
                gltf = json.loads(data[20 : 20 + length])
                assert gltf["nodes"][gltf["scenes"][0]["nodes"][0]]["name"] == "piece"
                for field in ("creator", "original", "source", "license", "changes"):
                    assert gltf["asset"]["extras"][field] == row[field]
                assert row["source"].endswith(row["uid"])
                assert row["license"] in {
                    "https://creativecommons.org/licenses/by/4.0/",
                    "https://creativecommons.org/publicdomain/zero/1.0/",
                }
                model = props.load(name)
                assert ggg.loads(archive.read(name + ".ggg")) == model
                assert ParallelGrip().bind(model).span > 0
                assert row["contact_error_mm"] < 0.01
                assert row["source_mask_delta"] <= 0.01
                if row["projection_iou"] > 0.95:
                    reviewed.remove(name)
                assert max(row["size"]) * 1000 == pytest.approx(row["length_mm"], abs=0.01)
    assert not reviewed
    assert {r["name"] for r in records} == names
    for field in ("uid", "name", "title", "preview", "sha256", "source_sha256"):
        assert len({r[field] for r in records}) == len(records) == len(names)
