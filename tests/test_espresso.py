"""Espresso cartridge travel, metering and live rim detection."""

from math import pi

import numpy as np
import pytest

import roboassets as ra


def test_cartridge_and_pinned_machines():
    a = ra.reference("espresso_machine")
    machine = ra.Place("brewer", a)
    assert ra.ggg.loads(ra.ggg.dumps(a)) == a
    assert ra.ggg.loads(ra.ggg.dumps(a, inline=True)) == a
    assert np.allclose(machine.interaction_points()["water_tank"], machine.handle("water_tank"))
    assert np.allclose(machine.handle("water_tank", 0.19), (-0.241, 0.16, 0.35))
    for kind, digest in (
        ("design", "771fb373f7657f398e45beb9429e2e66c9fb22d990075135726fc970ed6c2100"),
        ("reference", "f9f377ef24f7926a0c6f5a9d14a296c3e5609ee43b6f4cdd2598e09c692da5a7"),
    ):
        old = ra.ggg.loads(
            '{"schema":"ggg/1","' + kind + '":"espresso_machine","sha256":"' + digest + '"}'
        )
        assert old.joints[-1].name == "steam_wand"


def test_slide_out_refill_and_reseat():
    pytest.importorskip("robophysics")
    d = ra.Device("espresso_machine")
    with pytest.raises(ValueError, match="Slide"):
        d.refill()
    d.switch()
    assert d.step(steps=120)["drink.volume"] > 0
    apart = d.step({"water_tank": 22}, steps=180)
    assert apart["water_tank.q"] == pytest.approx(0.190)
    assert not apart["tank_lock.closed"] and not d.running
    stopped = d.step({"water_tank": 0}, steps=60)
    assert stopped["brew.flow"] == stopped["load.current"] == 0
    assert stopped["drink.volume"] == apart["drink.volume"]
    assert d.refill()["reservoir.volume"] == 0.001
    d.switch(False)
    d.step({"water_tank": -22}, steps=180)
    seated = d.step({"water_tank": 0})
    assert seated["water_tank.q"] == 0 and seated["tank_lock.closed"]
    assert d.empty_cup()["drink.volume"] == 0
    d.reset()
    assert d.switch()["load.current"] > 0


def test_stop_at_dose_and_when_dry():
    pytest.importorskip("robophysics")
    d = ra.Device("espresso_machine", dt=0.005)
    for available in (0.001, 3e-6):
        d.reset()
        record = d.world.state_dict()
        record["state"][d.world.key("device.reservoir", "volume")] = available
        d.world.restore(record)
        d.switch()
        result = d.step(steps=2400 if available > 40e-6 else 350)
        assert result["drink.volume"] == pytest.approx(min(available, 40e-6))
        assert result["load.current"] == result["brew.flow"] == 0
        assert result["reservoir.volume"] + result["drink.volume"] == pytest.approx(available)


def test_sensor_both_jets_live_cup_and_reset():
    pytest.importorskip("robophysics")
    fixture = ra.Place("brewer", ra.load("espresso_machine"), (0.5, 0.3, 0.9144), pi / 2)
    s = ra.EspressoScene(machine=fixture)
    assert s.cup_present
    cup = s.liquid.bodies[0]
    cup.position[1] += 0.030
    assert not s.cup_present
    assert s.step(control=4, steps=24)["delivered"] == 0
    cup.position[1] -= 0.030
    result = s.step(steps=122)
    assert result["vessels"]["cup"] > 0 and result["outside"] > 0
    assert result["reservoir"] + result["delivered"] == pytest.approx(0.001)
    assert result["vessels"]["cup"] + result["outside"] + result["pending"] == pytest.approx(
        result["delivered"]
    )
    cup.position[1] += 0.055
    assert s.step(steps=5)["delivered"] == result["delivered"]
    s.reset()
    assert s.cup_present and s.volumes()["delivered"] == 0


@pytest.mark.parametrize("template", ["studio_alcove", "ranch_corner"])
def test_compact_station_clears_soap_bottles(template):
    from roboassets.kitchen_design import slots

    # The bottle and tank bounding boxes overlap at the final corner.
    # Measure against the round native contact, across the complete slide.
    options = [p for slot in slots(template, 0) for p in slot.choices]
    machine = next(p for p in options if p.asset.name == "espresso_machine")
    slide = next(j for j in machine.asset.joints if j.name == "water_tank")
    tank = next(p for p in machine.asset.parts if p.name == "tank")
    low = tank.center - tank.half + np.array(slide.axis) * slide.travel
    high = tank.center + tank.half
    bottles = [p for p in options if p.name == "dish_soap"]
    assert bottles
    for bottle in bottles:
        frame = np.linalg.inv(machine.root) @ bottle.root
        for p in bottle.asset.parts:
            if p.collision:
                assert len(p.size) == 2
                point = (frame @ [*p.center, 1])[:2]
                edge = np.clip(point, low[:2], high[:2])
                assert np.linalg.norm(edge - point) > p.size[0] + 0.0005
