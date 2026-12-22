"""Geometry, independent actuation and downloadable appliance models."""

import json
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.refrigerators import DESIGNS


def test_refrigerator_family():
    entries = ra.search(family="refrigerators", motion="articulated")
    assert len(entries) >= 10
    assert ra.search("fridge", family="refrigerators") == entries
    assert {e.name for e in entries} == DESIGNS.keys()
    dimensions = {tuple(ra.load(e.name).bounds.ravel()) for e in entries}
    assert len(dimensions) == len(entries)
    legacy = ra.load("refrigerator")
    column = ra.load("refrigerator_column")
    assert legacy.joints == column.joints
    for key in ("door_panel", "door_pull", "shelf_1"):
        old, new = [next(p for p in a.parts if p.name == key) for a in (legacy, column)]
        assert old.center == new.center and old.size == new.size and old.mass == new.mass


@pytest.mark.parametrize("name", DESIGNS)
def test_refrigerator_actuation(name):
    pytest.importorskip("robophysics")
    model = ra.load(name, fidelity="L2")
    assert model.behavior == "refrigerator"
    unit = ra.Place("unit", model)
    w = ra.make_world([unit])
    temp = w.key("unit.inside", "temperature")
    closed = w.step(steps=160)[temp]
    assert closed < 285.15
    for j in model.joints:
        w.reset()
        site = next(s for s in model.sites if s.part == j.name + "_pull")
        grip = next(p for p in model.parts if p.name == site.part)
        assert grip.collision and grip.link == j.name
        np.testing.assert_allclose(grip.center, j.handle)
        effort = w.key("unit." + j.name, "effort")
        state = w.step({effort: 30}, steps=160)
        assert state[temp] > closed
        for other in model.joints:
            assert state[w.key("unit." + other.name, "q")] == pytest.approx(
                j.travel if other == j else 0
            )
        assert unit.handle(j.name, j.travel)[1] < unit.handle(j.name, 0)[1]
        shut = w.step({effort: -30}, steps=160)
        assert shut[w.key("unit." + j.name, "q")] == pytest.approx(0)


def test_refrigerator_downloads():
    path = (
        Path(__file__).resolve().parents[1] / "docs" / f"refrigerators-{version('roboassets')}.zip"
    )
    with ZipFile(path) as archive:
        rows = json.loads(archive.read("index.json"))["models"]
        assert {row["name"] for row in rows} == DESIGNS.keys()
        for row in rows:
            name = row["name"]
            model = ra.load(name, fidelity="L2")
            stem = "refrigerators/" + name
            assert ra.ggg.loads(archive.read(stem + ".ggg")) == model
            assert archive.read("previews/" + name + ".webp")[8:12] == b"WEBP"
            glb = archive.read(stem + ".glb")
            doc = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
            assert any(
                "normalTexture" in m and "metallicRoughnessTexture" in m["pbrMetallicRoughness"]
                for m in doc["materials"]
            )
            nodes = {node["name"] for node in doc["nodes"]}
            for joint, j in zip(row["joints"], model.joints, strict=True):
                assert joint["name"] == j.name and joint["travel"] == j.travel
                assert (
                    set(joint["members"])
                    == {p.name for p in model.parts if p.link == j.name and p.visible}
                    <= nodes
                )


def test_front_handedness_and_clear_openings():
    left = set()
    right = set()
    paired = set()
    for name in DESIGNS:
        model = ra.load(name)
        doors = [j for j in model.joints if j.name.startswith("door")]
        if len(doors) == 2:
            paired.add(name)
            assert doors[0].axis[2] == -doors[1].axis[2]
        else:
            (left if doors[0].handle[0] < 0 else right).add(name)
        for j in model.joints:
            if j.pivot is None:
                continue
            assert (j.handle[0] - j.pivot[0]) * j.axis[2] < 0
            unit = ra.Place("unit", model)
            assert unit.handle(j.name, 0.05)[1] < j.handle[1]
    assert left == {
        "refrigerator_" + suffix
        for suffix in ("retro", "top_freezer", "bottom_freezer", "undercounter")
    }
    assert len(right) == 2 and len(paired) == 4


def test_crowned_panel_normals():
    from roboassets.trim import shells

    a = ra.load("refrigerator_retro")
    p = next(part for part in a.parts if part.name == "door_panel")
    v, faces, normals, _ = shells(a)[p.name]
    assert (abs(v) <= p.half + 1e-9).all()
    np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1.0)
    assert len(faces) > 1000
    front = v[normals[:, 1] < -0.98]
    assert np.ptp(front[:, 1]) > 0.003
