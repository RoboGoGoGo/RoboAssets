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
        assert 0 < state["load.voltage"] < spec["power"][0]
    elif kind == "light":
        assert device.snapshot().asset.parts != device.place.asset.parts
    if spec["guard"]:
        assert device.step({"lid": 3}, steps=75)["load.current"] == pytest.approx(0, abs=1e-9)
    device.switch(False)
    assert not device.running
    device.reset()
    assert device.screen == "OFF"
    assert device.place.state(device.world)["supply.charge"] == 14400


@pytest.mark.parametrize("name", ["cooling_fan", "range_hood", "air_purifier"])
def test_forced_cooling_and_coast(name):
    pytest.importorskip("robophysics")
    fan = ra.Device(name)
    passive = ra.Device(name)
    fan.press("power")
    initial = fan.step(steps=180)
    if "dial.q" in initial:
        fan.turn(3, steps=200)
    active = fan.step(steps=180)
    idle = passive.step(steps=round(fan.world.time / fan.world.dt))
    assert active["air.flow"] > 0 == idle["air.flow"]
    assert active["target.temperature"] < idle["target.temperature"]
    assert 0 <= active["shaft.q"] < 2 * np.pi
    assert active["shaft.v"] > initial["shaft.v"]
    off = fan.switch(False)
    assert 0 < off["air.flow"] < active["air.flow"]
    assert fan.step(steps=100)["air.flow"] < off["air.flow"]
    fan.reset()
    assert fan.step()["air.flow"] == 0


def test_burner_requires_power_and_open_valve():
    pytest.importorskip("robophysics")
    hob = ra.Device("gas_hob")
    assert hob.turn(1)["burner.watts"] == 0
    hob.reset()
    assert hob.press("power")["burner.watts"] == 0
    low = hob.turn(1)
    high = hob.turn(3, steps=200)
    assert 0 < low["burner.watts"] < high["burner.watts"]
    assert high["burner.fuel"] < low["burner.fuel"]
    assert high["pan.temperature"] > 293.15
    assert sum(p.name.startswith("flame_") for p in hob.snapshot().asset.parts) == 20
    closed = hob.turn(-4, steps=195)
    assert closed["burner.watts"] == 0
    assert len(hob.snapshot().asset.parts) == len(hob.place.asset.parts)
    assert hob.step(steps=10)["burner.fuel"] == closed["burner.fuel"]
    hob.turn(2)
    assert hob.switch(False)["burner.watts"] == 0


@pytest.mark.parametrize(
    "name", ["bench_supply", "rotary_dimmer", "electric_griddle", "stand_mixer", "soup_warmer"]
)
def test_dial_modulates_actual_load(name):
    pytest.importorskip("robophysics")
    d = ra.Device(name)
    assert not d.press("power", force=0.01)["switch.closed"]
    low = d.press("power")
    high = d.turn(3, steps=200)
    assert high["regulator.ohms"] < low["regulator.ohms"]
    assert high["load.current"] > low["load.current"]
    assert d.turn(-3, steps=200)["dial.q"] == pytest.approx(0)


def test_press_has_ten_mm_lead_and_returns():
    pytest.importorskip("robophysics")
    d = ra.Device("bench_screw_press")
    assert d.step(steps=40)["ram.q"] == 0
    d.switch()
    s = d.step(steps=120)
    assert 0 < s["ram.q"] < 0.08
    assert s["ram.q"] == pytest.approx(0.01 * s["shaft.q"] / (2 * np.pi))
    assert d.step(steps=600)["ram.q"] == pytest.approx(0.08)
    d.switch(False)
    assert d.step(steps=280)["ram.q"] < 0.08
    with pytest.raises(ValueError):
        d.turn(1, key="shaft")


def test_espresso_group_lock_and_wand():
    pytest.importorskip("robophysics")
    machine = ra.Device("espresso_machine")
    assert machine.switch()["load.current"] > 0
    opened = machine.step({"portafilter": 1, "steam_wand": 1}, steps=140)
    assert opened["portafilter.q"] == pytest.approx(1.05)
    assert opened["steam_wand.q"] == pytest.approx(0.68)
    assert not opened["basket_lock.closed"]
    assert opened["load.current"] == 0 and not machine.running
    closed = machine.turn(-1, key="portafilter", steps=140)
    assert closed["portafilter.q"] == 0 and closed["steam_wand.q"] == pytest.approx(0.68)
    assert closed["basket_lock.closed"] and closed["load.current"] > 0
    machine.reset()
    assert machine.step()["steam_wand.q"] == 0


def test_toaster_browning_control():
    pytest.importorskip("robophysics")
    device = ra.Device("slot_toaster")
    low = device.switch()
    high = device.turn(1, steps=150)
    assert high["dial.q"] == pytest.approx(4.19)
    assert high["regulator.ohms"] < low["regulator.ohms"]
    assert high["load.heat_w"] > low["load.heat_w"] > 0
