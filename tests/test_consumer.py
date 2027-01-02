"""Check the added products independently of the original release and width series."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.consumer import BORES, CONSUMER, VESSELS
from roboassets.glassware import PICARDIE


def test_assortment():
    items = [entry for entry in ra.search(collection="products") if entry.name in CONSUMER]
    assert len(items) == len({entry.product.source for entry in items}) == 218
    assert len({entry.family for entry in items}) == 28
    old_sources = {
        e.product.source for e in ra.search(collection="products") if e.name not in CONSUMER
    }
    definitions = dict.fromkeys(PICARDIE, "glassware.py")
    definitions["pizza_wheel"] = "collection/pizza_wheels.py"
    definitions["oxo_y_peeler"] = "collection/y_peeler.py"
    for item in items:
        assert item.product.source not in old_sources
        assert ra.design_for(item.name).preset_ids == (item.name,)
        assert ra.quality(item.name).definition == definitions.get(item.name, "data/consumer.json")
        model = ra.simulation_asset(item.name)
        assert model.fidelity == "L1"
        assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
        points = ra.Place("sample", model).interaction_points()
        assert np.linalg.norm(points["grasp_right"] - points["grasp_left"]) > 0


@pytest.mark.parametrize("name", sorted(CONSUMER))
def test_native_product(name):
    pytest.importorskip("robophysics")
    model = ra.simulation_asset(name)
    world = ra.make_world([ra.Place("object", model, (0, 0, 0.005))], dt=0.002)
    key = world.key("object.body", "position")
    start = world.observe()[key].copy()
    state = world.step(steps=30)
    assert all(np.isfinite(v).all() for v in state.values())
    assert state[key][2] < start[2]
    world.reset()
    np.testing.assert_allclose(world.observe()[key], start)


@pytest.mark.parametrize("name", sorted(VESSELS))
def test_open_vessel(name):
    model = ra.simulation_asset(name)
    liquid = ra.load(name, fidelity="L3")
    assert model.radial == liquid.radial and liquid.radial.capacity > 0
    pytest.importorskip("robophysics")
    probe = ra.customize(ra.load("table_tennis_ball"), scale=0.4)
    height = model.bounds[1, 2] + 0.015
    world = ra.make_world(
        [ra.Place("cup", model), ra.Place("probe", probe, (0, 0, height))], dt=0.0025
    )
    state = world.step(steps=160)
    bottom = model.radial.sections[0][0]
    assert state[world.key("probe.body", "position")][2] == pytest.approx(
        bottom + 0.008, abs=0.0005
    )


@pytest.mark.parametrize("name", sorted(BORES))
def test_probe_passes_through_core(name):
    model = ra.simulation_asset(name)
    assert model.radial.foot == 0
    assert all(inner == BORES[name] for _, _, inner in model.radial.sections)
    pytest.importorskip("robophysics")
    probe = ra.customize(ra.load("table_tennis_ball"), scale=0.6)
    world = ra.make_world(
        [ra.Place("roll", model), ra.Place("probe", probe, (0, 0, 0.08))], dt=0.0025
    )
    state = world.step(steps=110)
    assert state[world.key("probe.body", "position")][2] == pytest.approx(0.012, abs=0.0003)
