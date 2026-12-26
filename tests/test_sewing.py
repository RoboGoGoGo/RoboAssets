"""Machine setup moves the chassis, stroke axes and swatch together."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.craft_cases import PACKS, sewing_setup


@pytest.mark.parametrize("name", PACKS["sewing100"])
def test_machine_setup(name):
    base = ra.load(name)
    right = 40 if name.startswith("notions_box_") else 60 if name.startswith("hoop_rack_") else 140
    for x in (-140, right):
        unit = sewing_setup(name, sideways_mm=x, forward_mm=145)
        assert ra.ggg.loads(ra.ggg.dumps(unit, inline=True)) == unit
        p0 = ra.Place("desk", base)
        p1 = ra.Place("desk", unit)
        offset = np.array([x / 1000, -0.145, 0])
        for old, p in zip(base.parts, unit.parts, strict=True):
            if p.name.startswith("machine_"):
                assert np.allclose(p.center, old.center + offset)
            else:
                assert p == old
        for j in unit.joints:
            shift = (
                offset
                if any(p.link == j.name and p.name.startswith("machine_") for p in unit.parts)
                else np.zeros(3)
            )
            for q in (0, j.travel * 0.37, j.travel):
                assert np.allclose(p1.handle(j.name, q), p0.handle(j.name, q) + shift)
    with pytest.raises(ValueError):
        sewing_setup(name, sideways_mm=right + 1)
