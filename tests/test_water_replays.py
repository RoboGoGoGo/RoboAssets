"""Check the published poses and particle accounting without rerunning the solver."""

import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.ladles import LADLES
from roboassets.collection.tool_contact import DOUGH_WHISK, WHISK_TOOLS
from roboassets.glassware import PICARDIE
from roboassets.solids import body_frame

ROOT = Path(__file__).resolve().parents[1]
WATER = ROOT / "studio" / "public" / "water"
MODELS = (*PICARDIE, *LADLES, *sorted(WHISK_TOOLS))


def _record(name):
    with ZipFile(WATER / (name + ".zip")) as z:
        return json.loads(z.read("scene.json"))


def test_water_replay_catalog_matches_the_reviewed_meshes():
    release = json.loads((ROOT / "studio/data/water.json").read_text())
    assert set(release) == set(MODELS) == {p.stem for p in WATER.glob("*.zip")}
    models = {}
    for file, key, digest in [
        ("glassware", "model", "model_sha256"),
        ("ladles", "id", "glb_sha256"),
        ("whisks", "id", "glb_sha256"),
        ("dough-whisk", "id", "glb_sha256"),
    ]:
        with (ROOT / "docs/reviews" / (file + ".csv")).open() as f:
            models.update({row[key]: row[digest] for row in csv.DictReader(f)})
    for name, info in release.items():
        data = _record(name)
        assert info["action"] == (
            "Mix"
            if name == DOUGH_WHISK
            else "Whisk"
            if name in WHISK_TOOLS
            else "Serve"
            if name in LADLES
            else "Pour"
        )
        assert info["sha256"] == hashlib.sha256((WATER / (name + ".zip")).read_bytes()).hexdigest()
        assert data["model"] == name and data["mesh"] == models[name]


@pytest.mark.parametrize("name", MODELS)
def test_replay_particles_and_transfer(name):
    data = _record(name)
    assert data["step"] == 0.02 and data["quantum"] == 0.00025
    count = 131 if name in WHISK_TOOLS else 181 if name in LADLES else 166
    vessels = set(data["bodies"]) - {"whisk"}
    assert set(data["columns"]) == {*vessels, "outside"}
    assert len(data["volume"]) == len(data["levels"]) == len(data["poses"]) == count
    with ZipFile(WATER / (name + ".zip")) as z:
        assert set(z.namelist()) == {"scene.json", "deltas.bin"} | {
            k + ".glb" for k in data["bodies"] if k != data["held"]
        }
        deltas = np.frombuffer(z.read("deltas.bin"), dtype="<i2")
        points = np.cumsum(deltas.reshape(count, data["particles"], 3), axis=0, dtype=np.int32)
        assert np.abs(points).max() * data["quantum"] < 0.4
        assert np.abs(deltas.reshape(count, -1)[1:]).max() * data["quantum"] < 0.12
    # These are counts at full solver precision, before rounding each position.
    v = np.array(data["volume"])
    assert np.all(v >= 0) and np.all(v % 125 == 0)
    assert np.all(v.sum(1) == data["particles"] * 125)
    amounts = dict(zip(data["columns"], v.T, strict=True))
    if name in WHISK_TOOLS:
        assert data["held"] == "whisk" and data["bodies"] == ["bowl", "whisk"]
        assert np.all(amounts["bowl"] == 955_000) and not amounts["outside"].any()
        # Independently re-count tracer particles in the bowl's local frame.
        bowl = np.array(data["poses"])[:, 0].reshape(count, 3, 4)
        world = points * data["quantum"]
        signs = np.sign(np.einsum("nki,ni->nk", world - bowl[:, None, :, 3], bowl[:, :, 0]))
        tracked = points[0, :, 0] != 0
        assert tracked.sum() == 7296
        opposite = np.mean(signs[:, tracked] * signs[0, tracked] < 0, axis=1) * 100
        # Replay positions are quantized to 0.25 mm. The readout is sampled before rounding.
        np.testing.assert_allclose(data["changedSides"], opposite, atol=0.35, rtol=0)
        assert data.get("fluid", "water") == ("batter" if name == DOUGH_WHISK else "water")
        assert data["changedSides"][0] == 0
        assert max(data["changedSides"]) > (5 if name == DOUGH_WHISK else 35)
        return
    held = amounts[data["held"]]
    received = amounts["receiver"]
    assert received[0] == held[-1] == 0
    assert amounts["outside"][-1] <= 1000
    if name in LADLES:
        assert data["held"] == "ladle" and held[0] == 0
        assert amounts["source"][0] == data["particles"] * 125
        assert held[100] >= 50000 and received[100] == 0
        assert received[-1] >= held[100] * 0.95
    else:
        assert data["held"] == "glass"
        assert np.all(held[:83] == data["particles"] * 125)
        assert received[-1] >= held[0] * 0.99


@pytest.mark.parametrize("name", MODELS)
def test_replay_solid_clearances_in_the_recorded_frames(name):
    pytest.importorskip("fcl")
    tm = pytest.importorskip("trimesh")
    data = _record(name)
    keys = data["bodies"]
    poses = np.array(data["poses"]).reshape(-1, len(keys), 3, 4)
    rotations = poses[..., :3]
    np.testing.assert_allclose(np.linalg.det(rotations), 1, atol=3e-8)
    assert np.max(np.abs(rotations @ rotations.swapaxes(-1, -2) - np.eye(3))) < 3e-8
    models = {
        "source": "batter_bowl_190mm",
        "receiver": "bowl",
        "bowl": "whisking_bowl_220mm",
        data["held"]: name,
    }
    fixed = tm.collision.CollisionManager()
    for k in keys:
        a = ra.load(models[k], fidelity="L1" if k in ("ladle", "whisk") else "L3")
        _, s = body_frame(a)
        mesh = tm.Trimesh(s.vertices @ s.axes.T + s.center, s.faces, process=False)
        if k == data["held"]:
            moving = mesh
        else:
            fixed.add_object(k, mesh)
    frame = np.eye(4)
    for row in poses:
        for key, pose in zip(keys, row, strict=True):
            if key != data["held"]:
                frame[:3] = pose
                fixed.set_transform(key, frame)
        frame[:3] = row[keys.index(data["held"])]
        assert fixed.min_distance_single(moving, transform=frame) > 0.005
