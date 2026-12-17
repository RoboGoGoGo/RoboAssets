"""Physical fit of each workcell accessory in aligned sockets."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.mounts import PROFILES


def _boxes(name):
    parts = [p for p in ra.load(name, fidelity="L1").parts if p.visible]
    return np.array([p.center for p in parts]), np.array([p.half for p in parts])


def test_profile_fit_matrix():
    sockets = {key: _boxes(key + "_socket") for key in PROFILES}
    for key in PROFILES:
        entries = ra.search(component="profile_" + key, interaction="insert")
        assert len(entries) == 15
        for item in entries:
            centers, half = _boxes(item.name)
            # At full depth the bottom of the plug is on the 9 mm floor.
            for other, (base, extent) in sockets.items():
                delta = abs(centers[:, None] + [0, 0, 0.009] - base)
                blocked = (delta < half[:, None] + extent - 1e-9).all(2).any()
                assert blocked == (key != other), (item.name, other)


@pytest.mark.parametrize("profile", PROFILES)
def test_seating_and_rejection(profile):
    pytest.importorskip("robophysics")
    keys = list(PROFILES)
    other = keys[keys.index(profile) - 1]
    part = ra.Place("part", ra.load(profile + "_locator", fidelity="L1"), (0, 0, 0.055))
    for key, height in [(profile, 0.048), (other, 0.087)]:
        base = ra.Place("base", ra.load(key + "_socket", fidelity="L1"))
        world = ra.make_world([base, part], dt=0.002)
        world.step(steps=180)
        assert part.interaction_points(world)["shoulder"][2] == pytest.approx(height, abs=0.0005)
