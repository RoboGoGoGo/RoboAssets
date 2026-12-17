"""Café surfaces, tool clearances and independently placeable equipment."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.barista import BARISTA


@pytest.mark.parametrize("key", BARISTA)
def test_equipment(key):
    item = ra.load(key)
    assert ra.ggg.loads(ra.ggg.dumps(item, inline=True)) == item
    assert item.bounds[0, 2] == pytest.approx(0)
    assert all(p.actions and set(p.actions) <= set(BARISTA[key].actions) for p in item.sites)
    if item.movable:
        assert ra.load(key, fidelity="L1").compound
    else:
        ra.Place("fixture", item).on("top", "cup", ra.load("porcelain_demitasse"))


def test_coffee_machine_clearances():
    machine = ra.Place("unit", ra.load("twin_group_espresso_machine"))
    groups = machine.interaction_points()
    assert set(groups) == {"left_group", "right_group"}
    # Check separate cups on the grate beneath both pairs of spouts.
    for name, head in groups.items():
        model = ra.load("porcelain_demitasse", fidelity="L1")
        cup = ra.Place(name, model, (*head[:2], 0.125))
        floor, ceiling = cup.bounds
        clearance = []
        for part in machine.asset.parts:
            lo, hi = part.center - part.half, part.center + part.half
            if np.all(lo[:2] < ceiling[:2]) and np.all(hi[:2] > floor[:2]):
                assert hi[2] <= floor[2] + 1e-9 or lo[2] >= ceiling[2]
                clearance.append(min(abs(hi[2] - floor[2]), abs(lo[2] - ceiling[2])))
        assert min(clearance) < 1e-9
        assert np.isclose(head[2] - ceiling[2], 0.049)
