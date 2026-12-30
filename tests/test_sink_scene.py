"""Water delivered at the mixer, carried by vessels and lost through the drain."""

import numpy as np
import pytest

import roboassets as ra

pytest.importorskip("robophysics")


def balanced(scene, data):
    inventory = sum(data["vessels"].values()) + sum(
        data[k] for k in ("outside", "pending", "basin", "drained", "spilled")
    )
    assert data["delivered"] == pytest.approx(inventory, abs=1e-12)
    assert inventory == pytest.approx(
        0.06 - scene.faucet.state(scene.world)["supply.volume"], abs=1e-12
    )
    assert 0 <= data["pending"] < scene.volume


def test_catch_and_pour():
    from examples.sink_transfer import transfer

    scene, filled = transfer()
    held = filled["vessels"]["cup"]
    assert held > 0.95 * filled["delivered"] > 0.00005
    assert filled["temperatures"]["cup"] == pytest.approx(35)
    balanced(scene, filled)
    poured = scene.volumes()
    assert poured["vessels"]["bowl"] > 0.85 * held
    assert poured["temperatures"]["bowl"] == pytest.approx(35)
    assert poured["vessels"]["cup"] < 0.05 * held
    balanced(scene, poured)


def test_kitchen_miss_and_drain():
    installed = next(p for p in ra.kitchen(20).places if p.name == "sink")
    scene = ra.SinkScene(sink=installed, dx=0.016)
    rest = scene.outlet.copy()
    scene.step(spout=0.6, steps=200)
    assert np.linalg.norm(scene.outlet - rest) > 0.2
    assert scene.step(cold=0.15, steps=120)["outside"] > 0
    scene.step(cold=-0.15, steps=100)
    caught = scene.step(steps=125)
    assert caught["vessels"]["cup"] == 0 and caught["temperatures"]["cup"] is None
    assert caught["basin"] > 0 and caught["basin_temperature"] == pytest.approx(15)
    balanced(scene, caught)
    empty = scene.step(drain=1, steps=100)
    assert empty["basin"] == 0 and empty["drained"] == pytest.approx(caught["basin"])
    balanced(scene, empty)
    scene.reset()
    np.testing.assert_allclose(scene.outlet, rest)
    assert scene.volumes()["delivered"] == 0 and not len(scene.temperatures)


def test_pot_fills():
    pan = ra.open_saucepan()
    assert ra.ggg.loads(ra.ggg.dumps(pan)) == pan
    assert 0.002 < pan.radial.capacity < 0.0022
    place = ra.Place("saucepan", pan, (-0.06, -0.011, 0.6944))
    scene = ra.SinkScene([place], dx=0.016)
    scene.step(hot=0.15, steps=110)
    scene.step(hot=-0.15, steps=90)
    end = scene.step(steps=125)
    balanced(scene, end)
    assert end["vessels"]["saucepan"] > 0.85 * end["delivered"] > 0
    assert end["temperatures"]["saucepan"] == pytest.approx(55)


def test_spill_and_sump_limits():
    s = ra.SinkScene()
    # Synthetic floor impacts isolate the two loss paths from the jet solver.
    s.liquid.emit([[0.28, 0, 0.695], [0.1, 0, 0.695]])
    s.temperatures = np.array([15.0, 55.0])
    s.basin = 0.016
    s.basin_temperature = 20.0
    s._collect(0.0)
    assert s.spilled == pytest.approx(2 * s.volume)
    assert s.basin == 0.016 and s.basin_temperature > 20
    assert s.liquid.water is None
    for bad in ({"steps": 0}, {"hot": np.nan}, {"drain": 1.1}):
        with pytest.raises(ValueError):
            s.step(**bad)
    with pytest.raises(ValueError):
        ra.SinkScene(sink=ra.Place("bad", ra.oven()))
