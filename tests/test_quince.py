"""Native download, contact envelopes and motion of the Quince prototype."""

import base64
import json
import zlib
from pathlib import Path

import numpy as np
import pytest

import roboassets as ra
from examples.quince import build


def test_quince_download_matches_drawing():
    model = build()
    folder = Path(__file__).resolve().parents[1] / "studio/public/prototypes"
    packet = json.loads((folder / (model.name + ".json")).read_bytes())
    assert ra.ggg.loads(base64.b64decode(packet["native"])) == model
    glb = zlib.decompress(base64.b64decode(packet["file"]))
    assert glb[:4] == b"glTF"
    document = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
    nodes = {node["name"] for node in document["nodes"]}
    assert {p.name for p in model.parts if p.visible} <= nodes
    for j, meta in zip(model.joints, packet["joints"], strict=True):
        assert meta["name"] == j.name and meta["travel"] == j.travel
        assert set(meta["members"]) == {
            p.name for p in model.parts if p.visible and p.link == j.name
        }


def test_quince_clearances():
    m = build()
    parts = {p.name: p for p in m.parts}
    blade = parts["wire"]
    assert parts["feed"].center[0] + parts["feed"].half[0] < blade.center[0] - blade.half[0]
    assert parts["table"].center[0] - parts["table"].half[0] > blade.center[0] + blade.half[0]
    lip = parts["lip"]
    gap = lip.center[0] - lip.half[0] - blade.center[0]
    assert gap == pytest.approx(0.004)
    assert gap + m.joints[1].travel == pytest.approx(0.038)

    def boxes(link):
        group = [p for p in m.parts if p.link == link and p.collision]
        return np.array([p.center for p in group]), np.array([p.half for p in group])

    for j in m.joints:
        points, half = boxes(j.name)
        for target in ["fixed", "fence"] if j.name == "bow" else ["fixed"]:
            center, radius = boxes(target)
            if target == "fence":
                # Test each bow pose against the entire swept volume of the slide.
                center[:, 0] += m.joints[1].travel / 2
                radius[:, 0] += m.joints[1].travel / 2
            for q in np.linspace(0, j.travel, 181):
                pose = j.transform(q)
                moving = points @ pose[:3, :3].T + pose[:3, 3]
                extent = half @ abs(pose[:3, :3].T)
                gap = abs(moving[:, None] - center) - extent[:, None] - radius
                assert np.all(gap.max(axis=-1) >= -1e-10), (j.name, target, q)


def test_quince_independent_stops_and_return():
    pytest.importorskip("robophysics")
    model = build()
    for j, other, effort in [
        (model.joints[0], model.joints[1], 0.8),
        (model.joints[1], model.joints[0], 4),
    ]:
        world = ra.make_world([ra.Place("cutter", model)], dt=0.002)
        force = world.key("cutter." + j.name, "effort")
        q = world.key("cutter." + j.name, "q")
        state = world.step({force: effort}, steps=500)
        assert state[q] == pytest.approx(j.travel)
        assert state[world.key("cutter." + other.name, "q")] == 0
        assert world.step({force: -effort}, steps=500)[q] == 0
