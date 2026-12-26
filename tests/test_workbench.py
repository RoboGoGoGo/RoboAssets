"""Motion, clearances and released downloads for individual originals."""

import csv
import json
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.workbench import DESIGNS

ROOT = Path(__file__).resolve().parents[1]


def test_pack_members_and_provenance():
    with (ROOT / "docs/workbench.csv").open() as stream:
        records = list(csv.DictReader(stream))
    ledger = {entry["id"]: entry for entry in records}
    assert len(ledger) == len(records) == len(DESIGNS)
    with ZipFile(ROOT / f"docs/workbench-{version('roboassets')}.zip") as archive:
        rows = json.loads(archive.read("index.json"))["models"]
        assert len(rows) == len(DESIGNS)
        assert {row["name"] for row in rows} == DESIGNS.keys()
        for row in rows:
            name = row["name"]
            assert ra.quality(name).origin.kind == "created"
            assert ra.catalog_status(name) == "active"
            model = ra.load(name)
            stem = row["family"] + "/" + name
            assert ra.ggg.loads(archive.read(stem + ".ggg")) == model
            assert archive.read("previews/" + name + ".webp")[8:12] == b"WEBP"
            glb = archive.read(stem + ".glb")
            for kind, path in (
                ("glb", stem + ".glb"),
                ("ggg", stem + ".ggg"),
                ("preview", "previews/" + name + ".webp"),
            ):
                assert sha256(archive.read(path)).hexdigest() == ledger[name][kind + "_sha256"]
            assert glb[:4] == b"glTF"
            scene = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
            nodes = {node["name"] for node in scene["nodes"]}
            assert {p.name for p in model.parts if p.visible} <= nodes
            assert len(model.joints) == len(row["joints"])
            for joint in row["joints"]:
                assert set(joint["members"]) == {
                    p.name for p in model.parts if p.link == joint["name"] and p.visible
                }
            np.testing.assert_allclose(np.ptp(model.bounds, axis=0) * 1000, row["size"], atol=0.051)


def test_paddle_contact_and_release():
    pytest.importorskip("robophysics")
    m = ra.load("kestrel_twin_paddle_key")
    parts = {p.name: p for p in m.parts}
    w = ra.make_world([ra.Place("key", m)], dt=0.002)
    for j, other in (m.joints, m.joints[::-1]):
        tip = parts[j.name + "_tip"]
        contact = parts[j.name + "_contact"]
        gap = abs(tip.center[0] - contact.center[0]) - tip.half[0] - contact.half[0]
        assert gap == pytest.approx(0.00075)
        # Track the outer tip and innermost paddle corner over the full stroke.
        a = np.linspace(0, j.travel, 101)
        closure = (tip.center[1] - j.pivot[1]) * np.sin(a) + (
            abs(tip.center[0] - j.pivot[0]) + tip.half[0]
        ) * (np.cos(a) - 1)
        assert max(closure) <= gap
        assert gap - closure[-1] < 0.00001
        pad = parts[j.name + "_pad"]
        assert (
            min(
                abs(j.pivot[0])
                - pad.half[0] * np.cos(a)
                - (j.pivot[1] - pad.center[1] + pad.half[1]) * np.sin(a)
            )
            > 0.002
        )
        q = w.key("key." + j.name, "q")
        effort = w.key("key." + j.name, "effort")
        state = w.step({effort: 0.03}, steps=125)
        assert state[q] == pytest.approx(j.travel)
        assert state[w.key("key." + other.name, "q")] == 0
        assert w.step({effort: 0}, steps=50)[q] == 0


def test_light_clears_switch_and_yoke():
    model = ra.load("oriole_darkroom_safelight")
    tilt, control = model.joints
    parts = {p.name: p for p in model.parts}
    a = np.linspace(0, tilt.travel, 151)
    top = max(p.center[2] + p.half[2] for p in model.parts if p.link == control.name)
    fork = parts["right_fork"]
    for p in model.parts:
        if p.link != tilt.name:
            continue
        assert abs(p.center[0]) + p.half[0] < fork.center[0] - fork.half[0]
        z = (
            tilt.pivot[2]
            + (p.center[2] - p.half[2] - tilt.pivot[2]) * np.cos(a)
            - (p.center[1] + p.half[1] - tilt.pivot[1]) * np.sin(a)
        )
        assert min(z) > top
