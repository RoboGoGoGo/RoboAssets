"""Contact travel on the stage instruments, independent of the player."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.music import KEY_HEIGHT, KEY_PITCH, KEY_TRAVEL, STAGE, STAND_HEIGHT, natural


@pytest.mark.parametrize("name", STAGE)
def test_instruments(name):
    model = ra.load(name)
    assert model.bounds[0, 2] == pytest.approx(0)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model


def test_keyboard_range():
    piano = ra.load("stage_piano")
    assert len(piano.joints) == len(piano.sites) == 61
    assert [s.name for s in piano.sites][:4] == ["c2", "cs2", "d2", "ds2"]
    assert [s.name for s in piano.sites][-4:] == ["a6", "as6", "b6", "c7"]
    points = ra.Place("instrument", piano).interaction_points()
    centers = np.stack([points[natural(i)] for i in range(36)])
    np.testing.assert_allclose(np.diff(centers[:, 0]), KEY_PITCH / 1000)
    np.testing.assert_allclose(centers[:, 2], KEY_HEIGHT / 1000)
    stand = ra.Place("stand", ra.load("keyboard_cross_stand"))
    player = stand.on("top", "piano", piano)
    assert player.bounds[0, 2] == pytest.approx(STAND_HEIGHT / 1000)
    for note, p in points.items():
        assert p[2] == pytest.approx((KEY_HEIGHT + (14 if "s" in note else 0)) / 1000)


def test_all_key_strokes_clear_every_neighbor():
    piano = ra.load("stage_piano")
    # Each key translates along Z, so the union of endpoint boxes is exact.
    parts = piano.parts
    lo = np.stack([p.center - p.half for p in parts])
    hi = np.stack([p.center + p.half for p in parts])
    for i, p in enumerate(parts):
        if p.link != "fixed":
            lo[i, 2] -= KEY_TRAVEL / 1000
    for i, p in enumerate(parts):
        if p.link == "fixed":
            continue
        overlap = np.minimum(hi[i], hi) - np.maximum(lo[i], lo)
        assert not [
            b.name for j, b in enumerate(parts) if b.link != p.link and (overlap[j] > 1e-10).all()
        ]


def test_independent_keys_under_effort():
    pytest.importorskip("robophysics")
    piano = ra.load("stage_piano")
    world = ra.make_world([ra.Place("piano", piano)])
    pressed = {"key_c3", "key_fs4", "key_b6"}
    commands = {world.key(f"piano.{k}", "effort"): 4.0 for k in pressed}
    state = world.step(commands, steps=80)
    for j in piano.joints:
        value = state[world.key("piano." + j.name, "q")]
        assert value == pytest.approx(KEY_TRAVEL / 1000 if j.name in pressed else 0)
