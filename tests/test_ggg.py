"""GGG/1 compatibility, physical isolation and lazy semantic catalog tests."""

import json
import struct
import zlib
from dataclasses import replace

import pytest

import roboassets as ra
from roboassets import ggg


def test_wire_header_and_roundtrip(tmp_path):
    prefix = b"GGG\x01D\x00\x03\x00cup"
    raw = prefix + struct.pack("<I", zlib.crc32(prefix))
    assert raw == ggg.recipe(design="cup", pin=False)
    assert ggg.loads(raw) == ra.load("cup")
    for name in ra.REFERENCES:
        a = ra.reference(name)
        p = tmp_path / "sample.ggg"
        result = ra.export(a, p, strict=True)
        assert result.sidecar is None and not result.losses
        data = p.read_bytes()
        assert data == ggg.recipe(reference=name)
        assert len(data) < 128 and data.startswith(b"GGG\x01R")
        assert ra.import_asset(p) == ggg.loads(ggg.to_text(data)) == a
    assert list(tmp_path.iterdir()) == [p]


def test_parameters_and_inline(tmp_path):
    choices = [
        ({"design": "dispensers/soap_pump", "width_mm": 78, "color": "#1042AF"}, ra.create),
        ({"design": "cabinet", "width": 0.7, "depth": 0.5, "height": 1.1, "shelves": 2}, ra.create),
        ({"reference": "milk_carton", "texts": {"label": "LECHE"}, "language": "es"}, ra.reference),
        (
            {"reference": "cooling_fan", "color": [100, 130, 160], "scale": 0.93, "fidelity": "L2"},
            ra.reference,
        ),
        ({"reference": "mug", "fidelity": "L3", "scale": 1.13}, ra.reference),
    ]
    p = tmp_path / "sample.ggg"
    for params, constructor in choices:
        binary = ggg.recipe(**params)
        key = "design" if "design" in params else "reference"
        name = params.pop(key)
        model = constructor(name, **params)
        assert ggg.loads(binary) == model
        p.write_text(ggg.to_text(binary), encoding="utf8")
        assert ra.import_asset(p) == model
        inline = ggg.dumps(model, inline=True)
        assert inline[4:5] == b"I" and ggg.loads(inline) == model
    changed = replace(ra.load("cup"), name="unique_cup")
    assert ggg.loads(ggg.dumps(changed)) == changed
    custom = ra.reference("cooling_fan", scale=0.8)
    assert ggg.loads(ggg.dumps(custom)) == custom
    assert ggg.dumps(custom)[4:5] == b"I"


def test_fail_closed():
    data = ggg.recipe(reference="gas_hob", tags=["countertop"])
    doc = json.loads(ggg.to_text(data))
    assert doc["tags"] == ["countertop"]
    doc["reference"] = "microwave"
    with pytest.raises(ValueError, match="checksum"):
        ggg.loads(json.dumps(doc))
    for bad in (
        b"GGG\x02R",
        data[:-1],
        data + b"a",
        data[:16] + b"x" + data[17:],
        '{"schema":"ggg/1","design":"cup","design":"can"}',
        '{"schema":"ggg/1","design":"cup","reference":"mug"}',
        '{"schema":"ggg/1","design":"cup","params":{"scale":1e999}}',
        '{"schema":"ggg/1","design":"cup","path":"fake"}',
        '{"schema":"ggg/1","inline":{}}',
    ):
        with pytest.raises(ValueError):
            ggg.loads(bad)
    for params in (
        {"scale": True},
        {"tags": ["x y"]},
        {"width_mm": -1},
        {"fidelity": "L10"},
        {"script": "foo"},
    ):
        with pytest.raises(ValueError):
            ggg.recipe(design="cup", **params)


def test_devices_share_only_definition():
    pytest.importorskip("robophysics")
    data = ggg.recipe(reference="cooling_fan", color="#415577")
    left = ra.Device(ggg.loads(data))
    right = ra.Device(ggg.loads(data))
    assert left.place.asset is right.place.asset
    left.press("power")
    left.turn(3, steps=200)
    active = left.step(steps=120)
    passive = right.step(steps=round(left.world.time / right.world.dt))
    assert active["air.flow"] > 0 == passive["air.flow"]
    assert active["target.temperature"] < passive["target.temperature"]
    assert right.screen == "OFF"
    assert ggg.loads(data) == left.place.asset
    microwave = ra.Device(ggg.loads(ggg.recipe(reference="microwave")))
    microwave.press("1")
    assert microwave.press("GO")["load.current"] > 0
    for name in ("faucet", "smartphone"):
        assert ra.Device(ggg.loads(ggg.recipe(reference=name))).name == name
    with pytest.raises(ValueError):
        ra.Device(ra.load("cooling_fan"))
    with pytest.raises(ValueError):
        ra.Device(left.place.asset, scale=2)


def test_monitored_states_are_real(tmp_path):
    pytest.importorskip("robophysics")
    records = {name: ggg.recipe(reference=name) for name in ra.references(fidelity="L2")}
    dest = tmp_path / "devices"
    ggg.build_catalog(dest, records.items())
    with ggg.Catalog(dest) as c:
        for key in records:
            model = c[key]
            d = ra.Device(model)
            assert c.describe(key)["state"].keys() <= d.place.state(d.world).keys()
        assert set(c.search("cool air", interaction="turn")) == {"cooling_fan", "range_hood"}
        assert "microwave" in set(c.search("heat food", environment="kitchen"))
        assert list(c.search(state="burner.watts")) == ["gas_hob"]
        assert c.matches(effect="airflow") == 3
        assert len(c.clusters("heat food")) == 1


def test_lazy_index_and_repacking(tmp_path):
    records = {
        f"lab/group/{i:04d}": ggg.recipe(
            reference=("cooling_fan", "striped_tee", "custard_flan")[i % 3],
            tags=["trial"] if i % 5 == 0 else [],
            scale=1 + i * 0.0001,
            pin=False,
        )
        for i in range(520)
    }
    dest = tmp_path / "collection"
    ggg.build_catalog(dest, reversed(records.items()), max_records=60)
    with ggg.Catalog(dest) as c:
        assert len(c) == len(records)
        assert list(c) == list(records)
        assert c.children() == {"lab": 520}
        assert c.children("lab") == {"group": 520}
        assert c.count("lab/group/03") == 100
        assert list(c.keys("lab/group/050")) == list(records)[500:510]
        assert c.key_at(128) == "lab/group/0128"
        assert c.matches("compress food", behavior="foam") == 173
        assert c.matches("fold clothing", behavior="sheet") == 173
        assert c.matches(tag="trial") == 104
        assert not c._packs
        with pytest.raises(ValueError):
            c.matches(fake="unit")
        with pytest.raises(KeyError):
            c.record("lab/group/0100x")
        with pytest.raises(IndexError):
            c.key_at(len(records))
        assert all(c.record(key) == data for key, data in records.items())
        assert len(c._packs) <= 4
        before = c.describe("lab/group/0000")
        before["state"].clear()
        assert c.describe("lab/group/0000")["state"]["air.flow"] == "m3/s"
        assert c["lab/group/0001"].behavior == "sheet"
    assert not c._packs
    with pytest.raises(ValueError):
        c.record("lab/group/0000")
    single = tmp_path / "sorted.ggg"
    ggg.pack(single, records.items(), presorted=True)
    with ggg.Catalog(single) as c:
        assert [c.record(k) for k in records] == list(records.values())


def test_catalog_integrity_and_publication(tmp_path):
    record = ggg.recipe(reference="microwave")
    path = tmp_path / "dest"
    for rows in ([], [("../bad", record)], [("a", record)] * 2):
        with pytest.raises(ValueError):
            ggg.build_catalog(path, rows)
        assert not path.exists()
    ggg.build_catalog(path, [("example", record)])
    with pytest.raises(FileExistsError):
        ggg.build_catalog(path, [("different", record)])
    physical = path / "000000.ggg"
    physical.rename(path / "unavailable")
    with ggg.Catalog(path) as c:
        assert list(c.search("heat food")) == ["example"]
        with pytest.raises(FileNotFoundError):
            c["example"]
    ggg.pack(physical, [("example", ra.reference("gas_hob"))])
    with ggg.Catalog(path) as c, pytest.raises(ValueError, match="does not match"):
        c["example"]
    blob = bytearray(physical.read_bytes())
    blob[20] ^= 1
    physical.write_bytes(blob)
    with ggg.Catalog(physical) as c, pytest.raises(ValueError, match="block checksum"):
        c["example"]
    index = path / "index.ggg"
    index.write_bytes(index.read_bytes()[:-1])
    with pytest.raises(ValueError, match="index checksum"):
        ggg.Catalog(path)


def test_build_order_and_hierarchy(tmp_path):
    rows = [
        ("a", ra.reference("microwave")),
        ("a-b", ra.load("cup")),
        ("a/one", ra.load("cup")),
        ("a/two", ra.reference("mug")),
    ]
    first, second = tmp_path / "one", tmp_path / "two"
    ggg.build_catalog(first, rows)
    ggg.build_catalog(second, reversed(rows))
    for path in first.iterdir():
        assert path.read_bytes() == (second / path.name).read_bytes()
    with ggg.Catalog(first) as c:
        assert c.children() == {"a": 3, "a-b": 1}
        assert c.children("a/") == {"one": 1, "two": 1}
        assert c.children("missing") == {}
        assert c.pack_path("a/one") == c.pack_path("a-b")
        assert c.pack_path("a") != c.pack_path("a-b")


def test_pinned_countertop_models():
    # Existing design and reference recipes from 90a0a53 keep their original links.
    for packet in (
        "4747470144011000657370726573736f5f6d616368696e65af673d2d682ea67e8e08ddaa7cfb5bb5139395cdd11d9c3541ba227d158f1b2357675eaf",
        "4747470152011000657370726573736f5f6d616368696e65627daa3eb0483fb001847a0410f764066268eb2405cde921ec5723dd1a074fe61e93ef91",
        "4747470144010c00736c6f745f746f61737465722b2cf6376cb2f10ca59d6fb79b79060a6d06f6e88b9c22625463cc68e633e43d7ea1e547",
        "4747470152010c00736c6f745f746f6173746572e774ea7f0a1b1311e0f70907a469a472e647d50c2b6a2b4e3009db3fd20ec99b24a0ec38",
    ):
        original = ra.ggg.loads(bytes.fromhex(packet))
        assert len(original.joints) == 2
        assert len(ra.load(original.name).joints) > 2
