import numpy as np
import pytest

import roboassets as ra

pytest.importorskip("robophysics")


def device(name):
    asset = ra.load(name, fidelity="L2")
    assert ra.Asset.loads(asset.dumps()) == asset
    return ra.make_world([ra.Place("unit", asset)], dt=0.01)


def test_fridge():
    from robophysics.world_batch import WorldBatch

    w = device("refrigerator")
    temp = w.key("unit.inside", "temperature")
    effort = w.key("unit.door", "effort")
    cooling = w.key("unit.cooler", "watts")
    batch = WorldBatch(w, 2)
    lanes = batch.step({effort: [0, 40]}, steps=60)
    cold = w.step(steps=60)
    assert cold[temp] < 285.15
    assert cold[cooling] > 190
    w.reset()
    hot = w.step({effort: 40}, steps=60)
    assert hot[temp] > cold[temp]
    np.testing.assert_allclose(lanes[temp], [cold[temp], hot[temp]])
    checkpoint = w.state_dict()
    checkpoint["state"][temp] = 275.0
    w.restore(checkpoint)
    assert w.step()[cooling] == 0


@pytest.mark.parametrize("name", ["lamp", "oven", "microwave"])
def test_electrical(name):
    w = device(name)
    key = w.key("unit.switch", "closed")
    current = w.key("unit.load", "current")
    assert w.step()[current] == pytest.approx(0, abs=1e-10)
    on = w.step({key: True})
    assert on[current] > 0.01
    if name != "lamp":
        assert on[w.key("unit.inside", "temperature")] > 293.15
    if name == "microwave":
        open_state = w.step({w.key("unit.door", "effort"): 30}, steps=50)
        assert open_state[current] == pytest.approx(0, abs=1e-10)
    if name == "oven":
        checkpoint = w.state_dict()
        checkpoint["state"][w.key("unit.inside", "temperature")] = 475.0
        w.restore(checkpoint)
        assert w.step()[current] == pytest.approx(0, abs=1e-10)


def test_sink():
    w = device("sink")
    tap = w.key("unit.tap", "opening")
    drain = w.key("unit.drain", "opening")
    basin = w.key("unit.basin", "volume")
    filled = w.step({tap: 1.0}, steps=20)
    drained = w.step({tap: 0.0, drain: 1.0}, steps=5)
    assert filled[basin] > drained[basin] >= 0
    assert sum(
        drained[w.key("unit." + name, "volume")] for name in ("supply", "basin", "waste")
    ) == pytest.approx(0.06)


def test_unsupported():
    with pytest.raises(ValueError):
        ra.load("cup", fidelity="L2")
    with pytest.raises(ValueError):
        ra.assemble("set", [ra.load("lamp", fidelity="L2")])
