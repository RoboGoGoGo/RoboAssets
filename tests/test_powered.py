import numpy as np
import pytest

import roboassets as ra
from roboassets.powered import POWERED


@pytest.mark.parametrize("name", POWERED)
def test_mechanical_assembly(name):
    a = ra.load(name)
    assert a.bounds[0, 2] == pytest.approx(0), name
    assert len(a.parts) >= 6
    for joint in a.joints:
        for q in np.linspace(0, joint.travel, 23):
            matrix = joint.transform(q)
            r = matrix[:3, :3]
            for part in a.parts:
                if part.link != joint.name:
                    continue
                center = r @ part.center + matrix[:3, 3]
                for other in a.parts:
                    if other.link == part.link:
                        continue
                    delta = center - other.center
                    assert np.any(abs(delta) >= abs(r) @ part.half + other.half - 1e-8) or np.any(
                        abs(r.T @ delta) >= part.half + abs(r.T) @ other.half - 1e-8
                    ), (q, part.name, other.name)


@pytest.mark.parametrize("name", POWERED)
def test_live_controls(name):
    pytest.importorskip("robophysics")
    device = ra.Device(name)
    assert device.screen == "OFF"
    spec = POWERED[name]
    kind = spec["kind"]
    if kind == "pulse":
        assert device.step({"control": 5}, steps=22)["load.current"] > 0
        assert device.step({"control": 0}, steps=90)["load.current"] == pytest.approx(0)
        return
    device.switch()
    state = device.step(steps=120)
    assert device.running and device.screen != "OFF"
    assert state["supply.charge"] < 14400
    if kind == "heat":
        assert state["plate.temperature"] > 293.15
    elif kind == "pump":
        assert state["brew.flow"] > 0
        assert state["drink.volume"] + state["reservoir.volume"] == pytest.approx(0.001)
    elif kind == "motor":
        assert state["shaft.v"] > 0
    elif kind == "linear":
        assert state["carriage.q"] > 0
    elif kind == "sound":
        before = device.screen
        device.step({"tuner": 1.2}, steps=75)
        assert device.screen != before
    elif kind == "meter":
        assert 0 < state["load.voltage"] < 1.5
    elif kind == "light":
        assert device.snapshot().asset.parts != device.place.asset.parts
    if spec["guard"]:
        assert device.step({"lid": 3}, steps=75)["load.current"] == pytest.approx(0, abs=1e-9)
    device.switch(False)
    assert not device.running
    device.reset()
    assert device.screen == "OFF"
    assert device.place.state(device.world)["supply.charge"] == 14400
