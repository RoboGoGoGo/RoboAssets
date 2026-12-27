"""Review checks for the downloadable kitchen equipment and the source drawings."""

import base64
import csv
import json
import zlib
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.equipment import DRAWINGS, assessment, load, names
from roboassets.inspection import clearance_findings, visible_layout

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "studio/public/prototypes"


def test_review_scope():
    active = set(names("active"))
    extended = set(names("extended"))
    assert len(active) == 17 and len(extended) == 4
    assert active.isdisjoint(extended) and active | extended == set(names())
    with pytest.raises(ValueError):
        names("missing")
    records = json.loads((ROOT / "studio/data/equipment.json").read_bytes())
    with ZipFile(PACK / "kitchen.zip") as archive:
        rows = {
            r["id"]: r for r in csv.DictReader(archive.read("inventory.csv").decode().splitlines())
        }
    assert rows.keys() == set(names())
    for record in records:
        name = record["name"]
        status, finding = assessment(name)
        assert rows[name]["status"] == status == ("active" if name in active else "extended")
        assert rows[name]["finding"] == finding == record["equipment"]["finding"]
        assert record["equipment"]["active"] == (name in active)
        assert finding and "Awaiting individual review" not in finding


def test_inventory():
    models = names()
    assert len(set(models)) == len(models) == 21
    assert sum(len(load(name).joints) for name in models) == 32
    assert {p.stem for p in PACK.glob("*.json")} == set(models)
    assert (
        tuple(row["name"] for row in json.loads((ROOT / "studio/data/equipment.json").read_bytes()))
        == models
    )
    with pytest.raises(KeyError):
        load("quince_missing")
    layouts = [visible_layout(load(name)) for name in models]
    for i, a in enumerate(layouts):
        for b in layouts[:i]:
            if a.shape == b.shape:
                assert np.max(abs(a - b)) > 0.015
    with ZipFile(PACK / "kitchen.zip") as archive:
        assert archive.testzip() is None
        assert archive.read("inventory.csv") == (ROOT / "docs/reviews/equipment.csv").read_bytes()
        for row in csv.DictReader(archive.read("inventory.csv").decode().splitlines()):
            name = row["id"]
            for key, ext in (
                ("ggg", ".ggg"),
                ("glb", ".glb"),
                ("rest", ".webp"),
                ("working", "-travel.webp"),
            ):
                data = archive.read(name + ext)
                assert sha256(data).hexdigest() == row[key + "_sha256"]
                if ext.endswith(".webp"):
                    assert data == (PACK / (name + ext)).read_bytes()


@pytest.mark.parametrize("drawing", DRAWINGS, ids=names())
def test_equipment_packet(drawing):
    model = drawing.build()
    assert not clearance_findings(model)
    packet = json.loads((PACK / (model.name + ".json")).read_bytes())
    native = base64.b64decode(packet["native"])
    glb = zlib.decompress(base64.b64decode(packet["file"]))
    assert ra.ggg.loads(native) == model
    with ZipFile(PACK / "kitchen.zip") as archive:
        assert native == archive.read(model.name + ".ggg")
        assert glb == archive.read(model.name + ".glb")
    for joint, site, meta in zip(model.joints, model.sites, packet["joints"], strict=True):
        assert meta["name"] == joint.name and meta["travel"] == joint.travel
        assert meta["axis"] == list(joint.axis)
        assert meta["pivot"] == (list(joint.pivot) if joint.pivot else None)
        assert site.part in meta["members"]
        assert set(meta["members"]) == {
            p.name for p in model.parts if p.link == joint.name and p.visible
        }
    # Catch disconnected supports and loose trim in each rigid link.
    for link in ("fixed", *(j.name for j in model.joints)):
        pieces = [p for p in model.parts if p.link == link and p.visible]
        center = np.array([p.center for p in pieces])
        half = np.array([p.half for p in pieces])
        adjacent = (abs(center[:, None] - center) <= half[:, None] + half + 1e-6).all(axis=-1)
        connected = adjacent[0]
        while not connected.all():
            new = adjacent[connected].any(axis=0)
            assert new.sum() > connected.sum(), link
            connected = new


@pytest.mark.parametrize("drawing", DRAWINGS, ids=names())
def test_equipment_stops_and_reset(drawing):
    pytest.importorskip("robophysics")
    model = drawing.build()
    world = ra.make_world([ra.Place("bench", model)], dt=0.002)
    for joint in model.joints:
        force = world.key("bench." + joint.name, "effort")
        position = world.key("bench." + joint.name, "q")
        effort = 3 if joint.pivot else 35
        assert world.step({force: effort}, steps=450)[position] == pytest.approx(joint.travel)
        assert world.step({force: -effort}, steps=450)[position] == pytest.approx(0)
        world.step({force: effort}, steps=50)
        world.reset()
        assert world.step({force: 0}, steps=1)[position] == pytest.approx(0, abs=1e-5)
