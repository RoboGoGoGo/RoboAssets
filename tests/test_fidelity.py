import json
from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize(
    "name,base", [("cup", 0.006), ("bowl", 0.012), ("tumbler", 0.008), ("can", 0.122)]
)
def test_open_or_closed(name, base):
    pytest.importorskip("robophysics")
    vessel = ra.load(name, fidelity="L1")
    assert ra.Asset.loads(vessel.dumps()) == vessel
    places = [ra.Place("v", vessel), ra.Place("ball", ra.load("table_tennis_ball"), (0, 0, 0.17))]
    world = ra.make_world(places, dt=0.0025)
    pos = world.step(steps=110)[world.key("ball.body", "position")]
    assert pos == pytest.approx((0, 0, base + 0.02), abs=0.0002)


def test_principal_frame():
    pytest.importorskip("robophysics")
    pytest.importorskip("robographics")
    from roboassets.solids import body_frame

    a = ra.load("cup", fidelity="L1")
    pose, solid = body_frame(a)
    assert len(solid.parts) == 13
    assert solid.volume + a.radial.capacity == pytest.approx(3 * 0.042**2 * 0.108)
    assert 0 < pose[2, 3] < 0.054
    assert np.all(solid.inertia > 0)
    places = [ra.Place("v", a, (0.2, -0.3, 0.4), 0.76)]
    visuals = ra.Visuals(places)
    matrix = visuals._groups["v.body"][0][0]
    before = matrix.copy()
    visuals.update(ra.make_world(places))
    np.testing.assert_allclose(matrix, before, atol=1e-7)


def test_radial_validation():
    assert ra.load("cup").radial is None
    for name in ("fruit", "table"):
        with pytest.raises(ValueError):
            ra.load(name, fidelity="L1")
    for sections in ((), ((1, 1, 1),), ((1, 1, 0.5), (0.3, 1, 0.5))):
        with pytest.raises(ValueError):
            ra.Radial(1, sections)
    with pytest.raises(ValueError):
        replace(ra.load("cup"), radial=ra.Radial(1, ((1, 1, 0),)))


def test_repeated_slip_and_records():
    sample = ra.fit_slip(np.arctan([0.5, 0.5]), support_friction=0.4, reference="synthetic")
    assert sample.value == pytest.approx(0.625)
    assert sample.uncertainty == 0
    material = ra.Material("ceramic", sample, ra.Reading(2300))
    cup = ra.load("cup")
    new = ra.apply_material(cup, material, mass=ra.Reading(0.21, "measured", "example", 0.001))
    assert new.parts[0].mass == 0.21
    assert new.parts[0].friction == sample.value
    assert cup.parts[0].material is None
    assert ra.Asset.loads(new.dumps()) == new
    doc = json.loads(new.dumps())
    doc["asset"]["parts"][0]["mass"] = 0.5
    with pytest.raises(ValueError):
        ra.Asset.loads(json.dumps(doc))
    with pytest.raises(ValueError):
        ra.Reading(0.4, "measured")
    with pytest.raises(ValueError):
        ra.fit_slip([0.2], support_friction=0.5, reference="test")
