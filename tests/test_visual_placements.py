"""Selective visual playback must preserve the same world and instance IDs."""

import numpy as np
import pytest

import roboassets as ra

rg = pytest.importorskip("robographics")
pytest.importorskip("robophysics")


def test_update_placements_matches_full_motion_and_preserves_other_poses():
    places = [
        ra.Place("oven", ra.microwave(), (0.1, -0.5, 0.6), 0.35),
        ra.Place("cup", ra.load("cortado_mug"), (0.75, 0.1, 0.8), -0.22),
        ra.Place("sink", ra.sink(), (1.5, 0.3, 0.4)),
    ]
    world = ra.make_world(places)
    full, partial = (ra.Visuals(places, label_resolution=0) for _ in range(2))
    baseline, observed = (rg.WorldBatch([view.scene]) for view in (full, partial))
    start = world.observe()
    full.update(world, start)
    partial.update(world, start)
    initial = observed.transforms()
    moved = dict(start)
    moved[world.key("cup.body", "position")] = np.array([0.53, 0.12, 0.78])
    moved[world.key("oven.door", "q")] = 0.52
    sink = places[-1].asset.joints[0]
    moved[world.key(f"sink.{sink.name}", "q")] = sink.travel / 2
    with pytest.raises(ValueError, match="Unknown"):
        partial.update_placements(world, ("cup", "missing"), moved)
    np.testing.assert_array_equal(initial, observed.transforms())
    partial.update_placements(world, ("oven", "cup"), moved)
    first = observed.transforms()
    assert not np.array_equal(first, initial)
    full.update(world, moved)
    assert not np.array_equal(first, baseline.transforms())
    partial.update_placements(world, ("sink",), moved)
    np.testing.assert_array_equal(observed.transforms(), baseline.transforms())
    assert partial.labels == full.labels
    partial.update_placements(world, (p.name for p in places))
    np.testing.assert_array_equal(observed.transforms(), initial)
