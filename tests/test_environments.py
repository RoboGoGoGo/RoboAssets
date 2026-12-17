"""Verify fits in aligned orientations and independent bodies in the room downloads."""

import json
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.guides import WAYS


def _boxes(p):
    rotation = p.root[:3, :3]
    parts = [b for b in p.asset.parts if b.visible]
    return (
        np.array([rotation @ b.center + p.center for b in parts]),
        np.array([abs(rotation) @ b.half for b in parts]),
    )


def _intersects(a, b, offset=(0, 0, 0)):
    x, h = a
    y, j = b
    return bool((abs(x[:, None] - y - offset) < h[:, None] + j - 1e-8).all(2).any())


def test_rail_travel_and_rejection():
    rails = {key: _boxes(ra.Place("rail", ra.load(key + "_rail"))) for key in WAYS}
    for profile in WAYS:
        slides = ra.search(component=profile, interaction="slide")
        assert len(slides) == 12
        for entry in slides:
            carriage = _boxes(ra.Place("slide", ra.load(entry.name)))
            for other, rail in rails.items():
                for x in (-0.16, 0, 0.16):
                    assert _intersects(rail, carriage, (x, 0, 0.012)) == (profile != other), (
                        entry.name
                    )
                assert _intersects(rail, carriage, (0, 0, 0.011))


def test_drive_fit():
    arbors = ra.search(family="drive_shafts", interaction="drive")
    assert len(arbors) == 6
    for e in arbors:
        base = _boxes(ra.Place("arbor", ra.load(e.name)))
        for hub in ra.place_set("square_drive_hubs"):
            shape = _boxes(ra.Place("hub", hub.asset))
            assert not _intersects(base, shape, (0, 0, 0.016)), (e.name, hub.name)
            assert _intersects(base, shape, (0.002, 0, 0.016))


@pytest.mark.parametrize("key", ra.ENVIRONMENTS)
def test_environment(key):
    places = ra.place_environment(key)
    assert len({p.name for p in places}) == len(places)
    moved = ra.place_environment(key, (2, 3, 0), yaw=np.pi / 2, prefix="copy_")
    for p, q in zip(places, moved, strict=True):
        assert q.name == "copy_" + p.name
        x, y, z = p.center
        np.testing.assert_allclose(q.center, (2 - y, 3 + x, z), atol=1e-10)
        assert q.yaw == pytest.approx(p.yaw + np.pi / 2)
    for a, b in combinations(places, 2):
        assert not _intersects(_boxes(a), _boxes(b)), (a.name, b.name)
    with ZipFile(Path(__file__).resolve().parents[1] / "docs/environments.zip") as archive:
        rows = json.loads(archive.read("index.json"))["sets"][key]
        assert archive.read(f"sets/{key}.glb").startswith(b"glTF")
        for p, row in zip(places, rows, strict=True):
            assert (p.name, p.asset.name, p.center, p.yaw) == (
                row["name"],
                row["asset"],
                tuple(row["center"]),
                row["yaw"],
            )
            assert ra.ggg.loads(archive.read(f"objects/{p.asset.name}.ggg")) == p.asset


@pytest.mark.parametrize("key", ra.ENVIRONMENTS)
def test_environment_at_rest(key):
    pytest.importorskip("robophysics")
    places = ra.place_environment(key)
    world = ra.make_world(places, dt=0.002)
    state = world.observe()
    initial = {
        world.key(p.name + ".body", "position"): state[
            world.key(p.name + ".body", "position")
        ].copy()
        for p in places
        if p.asset.movable
    }
    final = world.step(steps=120)
    for name, pos in initial.items():
        np.testing.assert_allclose(final[name], pos, atol=0.0005, err_msg=name)
