"""Check the six product packs against their references and shipped files."""

import csv
import json
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import daily

DOCS = Path(__file__).parents[1] / "docs"


def test_daily_products():
    with (DOCS / "daily.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(daily.MODELS) == 1000
    assert len({row["source"] for row in rows}) == 1000
    existing = {
        e.product.source.rstrip("/")
        for e in ra.search()
        if e.product and e.name not in daily.MODELS
    }
    assert not existing.intersection(row["source"].rstrip("/") for row in rows)
    assert {k: len(v) for k, v in daily.PACKS.items()} == {
        "appliances160": 160,
        "electronics160": 160,
        "groceries200": 200,
        "tools160": 160,
        "bath160": 160,
        "household160": 160,
    }
    published = iter(rows)
    previews = set()
    glbs = set()
    layouts = {}
    for pack, names in daily.PACKS.items():
        path = DOCS / f"{pack}-{version('roboassets')}.zip"
        with ZipFile(path) as archive:
            assert archive.testzip() is None
            models = json.loads(archive.read("index.json"))["models"]
            inventory = csv.DictReader(archive.read("inventory.csv").decode().splitlines())
            for n, entry, local in zip(names, models, inventory, strict=True):
                row = next(published)
                v = daily.MODELS[n]
                assert row["archive"] == path.name and row["pack"] == pack
                assert row["id"] == entry["name"] == local["id"] == n
                assert row["form"] == v.form
                assert row["family"] == entry["family"] == daily.GROUPS[pack][0]
                assert int(row["number"]) == len(glbs) + 1
                asset = ra.load(n)
                assert (
                    asset.product.source
                    == entry["product"]["source"]
                    == row["source"]
                    == local["source"]
                )
                assert asset.product.name == row["product"] == local["product"]
                assert ra.ggg.loads(archive.read(row["ggg"])) == asset
                assert asset.movable and not asset.joints
                assert entry["motion"] == "free" and set(entry["interactions"]) == {
                    "grasp",
                    "place",
                }
                assert sum(p.collision for p in asset.parts) == 1
                assert sum(p.mass for p in asset.parts) * 1000 == pytest.approx(
                    float(row["estimated_g"])
                )
                size = np.ptp(asset.bounds, axis=0) * 1000
                assert size == pytest.approx([float(row[f"estimated_{a}_mm"]) for a in "xyz"])
                # The ZIP index uses tenths of a millimetre. The CSV above keeps full precision.
                assert np.round(size, 1).tolist() == entry["size"]
                key = tuple(sorted((p.size, p.center, p.profile) for p in asset.parts if p.visible))
                assert row["shared_layout_with"] == layouts.get(key, "")
                layouts.setdefault(key, n)
                for field in ("glb", "ggg", "preview"):
                    assert row[field] == local[field]
                preview = archive.read(row["preview"])
                assert preview[:4] == b"RIFF" and preview[8:12] == b"WEBP"
                previews.add(sha256(preview).digest())
                data = archive.read(row["glb"])
                assert data[:4] == b"glTF"
                digest = sha256(data).hexdigest()
                assert digest == row["glb_sha256"] and digest not in glbs, n
                glbs.add(digest)
    assert len(layouts) == 923
    assert len(glbs) == len(previews) == 1000


def test_normalized_layout_report(monkeypatch):
    # The three keypads previously had different envelope sizes but identical grids.
    monkeypatch.syspath_prepend(str(DOCS.parent / "examples"))
    from audit_daily import report

    rows = report()
    assert rows.encode() == (DOCS / "daily-layouts.csv").read_bytes()
    groups = {row["id"]: row["group_first_number"] for row in csv.DictReader(rows.splitlines())}
    assert groups.keys() == daily.MODELS.keys()
    assert len(set(groups.values())) == 282


@pytest.mark.parametrize(
    "name,count,footprint",
    [
        ("pbr_satechi_slim_wireless_keypad", 18, (79.4, 114.3)),
        ("pbr_satechi_bluetooth_extended_keypad", 34, (147.3, 114.3)),
        ("pbr_keychron_b0_max_ultra_slim_wireless_number_pad_with", 26, (106, 128)),
    ],
)
def test_keypad_geometry(name, count, footprint):
    model = daily.recipe(name)
    keys = {s.legend[1]: s for s in model.shapes if s.legend and s.legend[1] != "SATECHI"}
    assert len(keys) == count
    assert np.ptp(ra.load(name).bounds, axis=0)[:2] * 1000 == pytest.approx(footprint)
    assert keys["0"].size[0] > 2 * keys["1"].size[0]
    assert keys["enter"].size[1] > 2 * keys["1"].size[1]
    assert keys["7"].center[1] > keys["1"].center[1] > keys["0"].center[1]
    if count == 18:
        assert "backspace" in keys and keys["+"].size[1] == pytest.approx(keys["6"].size[1])
    elif count == 34:
        assert {"F13", "F14", "F15", "page_up", "page_down", "home", "end"} <= keys.keys()
        assert (
            keys["left"].center[0]
            < keys["down"].center[0]
            < keys["right"].center[0]
            < keys["0"].center[0]
        )
        assert keys["up"].center[1] > keys["down"].center[1]
    else:
        (dial,) = [s for s in model.shapes if s.kind == "turn"]
        assert dial.center[0] == pytest.approx(keys["M1"].center[0])
        assert dial.center[1] > keys["M1"].center[1] and dial.size[2] > 8
        assert all(keys[f"M{i}"].center[0] < keys["1"].center[0] for i in range(1, 5))

    with ZipFile(DOCS / f"electronics160-{version('roboassets')}.zip") as archive:
        data = archive.read(f"personal_electronics/{name}.glb")
    gltf = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
    printed = {
        m["name"].removeprefix("print_")
        for m in gltf["materials"]
        if m["name"].startswith("print_")
    }
    assert printed - {"SATECHI"} == keys.keys()


def test_charging_layouts_and_finishes():
    with (DOCS / "daily-layouts.csv").open(encoding="utf-8") as f:
        rows = [
            row
            for row in csv.DictReader(f)
            if int(row["number"])
            in (
                *range(164, 179),
                190,
                191,
                192,
                202,
                218,
                219,
                220,
                *range(232, 239),
                *range(243, 253),
            )
        ]
    assert len(rows) == 39
    assert all(row["group_size"] == "1" for row in rows)
    models = {daily.MODELS[r["id"]].variant: daily.recipe(r["id"]).shapes for r in rows}
    # The two pale blue MagFlow folding panels differ by a rear watch cradle.
    for variant in ("flow2", "flow3"):
        parts = models[variant]
        panels = [s for s in parts if s.material == "b3cbea"]
        assert len(panels) == 2
        base, panel = sorted(panels, key=lambda s: s.size[2])
        assert panel.size[2] > 6 * base.size[2]
        assert panel.size[1] < 0.5 * base.size[1]
        watch = [s for s in parts if s.material == "opal"]
        assert len(watch) == int(variant == "flow3")
        if watch:
            assert watch[0].center[1] > panel.center[1]
    blades = [s for s in models["dock5"] if s.material == "rubber" and s.size[2] > 40]
    assert len({s.center[0] for s in blades}) == 5
    for variant, watts, count in (("charge240", 240, 6), ("charge140", 140, 4)):
        parts = models[variant]
        assert len({s.center[0] for s in parts if s.material == "090a0c"}) == count
        assert [s.legend for s in parts if s.legend] == [("display", f"{watts} W")]


def test_docks_and_storage():
    docks = {
        v.variant: daily.recipe(n).shapes
        for n, v in daily.MODELS.items()
        if v.pack == "electronics160" and v.form in {"hub", "corded", "nas", "ssd"}
    }
    assert len(docks) == 23
    # The monitor riser is one folded sheet over an open space.
    sheet, *rest = docks["riser"]
    assert sheet.kind == "plate"
    assert sheet.size[:2] == pytest.approx((393.7, 209.55))
    assert 40 < sheet.size[2] < 41.4
    assert sum(p.material == "rubber" for p in rest) == 2
    for variant, count in (("dxp2800", 2), ("dxp4800", 4)):
        labels = [s.data[1] for s in docks[variant] if s.kind == "box" and len(s.data) > 1]
        assert labels == [f"{i + 1:02d}" for i in range(count)]
    drawers = [s for s in docks["raid"] if s.material == "24242c"]
    assert len({s.center[2] for s in drawers}) == 5
    assert all(s.size[0] > 3 * s.size[2] for s in drawers)


def test_mouse_shells_and_controls():
    mice = {v.variant: n for n, v in daily.MODELS.items() if v.form in {"mouse", "vertical_mouse"}}
    with (DOCS / "daily-layouts.csv").open(encoding="utf-8") as stream:
        groups = {
            r["group_first_number"] for r in csv.DictReader(stream) if r["id"] in mice.values()
        }
    assert len(groups) == len(mice) == 10
    m1 = daily.recipe(mice["m1"]).shapes
    assert np.ptp(ra.load(mice["m1"]).bounds, axis=0) * 1000 == pytest.approx((57.2, 111, 31.8))
    (shell,) = [s for s in m1 if s.material == "606066"]
    (panel,) = [s for s in m1 if s.material == "222225"]
    (wheel,) = [s for s in m1 if s.material == "747477"]
    assert shell.kind == panel.kind == wheel.kind == "sculpt"
    assert 0.75 < panel.size[0] / shell.size[0] < 0.9
    assert 0.5 < panel.size[1] / shell.size[1] < 0.6
    assert wheel.center[1] < panel.center[1] < shell.center[1]
    # Only the wired C1 has a lead extending past the front of the housing.
    for variant in ("m1", "c1"):
        parts = daily.recipe(mice[variant]).shapes
        assert any(s.kind == "tube" and s.center[1] < -55 for s in parts) == (variant == "c1")
    for variant in ("vertical", "bm27"):
        size = np.ptp(ra.load(mice[variant]).bounds, axis=0)
        assert size[2] > 0.9 * size[0]


def test_remote_layouts():
    for n, v in daily.MODELS.items():
        if v.form != "remote":
            continue
        parts = daily.recipe(n).shapes
        labels = {s.data[1] for s in parts if s.kind == "box" and len(s.data) > 1}
        assert {"EDIFIER", "+", "-", ">||", "<<", ">>"} <= labels
        assert ("DYNAMIC" in labels) == (v.variant == "rc20")
        assert ("LINE 2" in labels) == (v.variant == "rc13")
