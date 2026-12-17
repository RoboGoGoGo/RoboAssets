"""Landing stance and fit of the ground equipment."""

import numpy as np
import pytest

import roboassets as ra


def test_pad_supports_both_skids():
    deck = ra.load("drone_landing_deck")
    aircraft = ra.load("inspection_drone")
    crossbar = next(p for p in deck.parts if p.name == "top")
    top = crossbar.center[2] + crossbar.half[2]
    patches = [p for p in deck.parts if p.visible and p.center[2] + p.half[2] == pytest.approx(top)]
    skids = [p for p in aircraft.parts if p.visible and abs(p.center[2] - p.half[2]) < 1e-9]
    assert len(skids) == 2
    for skid in skids:
        assert any(
            (abs(np.subtract(p.center, skid.center)[:2]) + skid.half[:2] < p.half[:2]).all()
            for p in patches
        )


def test_aircraft_pack_fits_all_three_bays():
    flight = ra.load("inspection_drone")
    installed = next(p for p in flight.parts if p.name == "battery")
    pack = ra.load("flight_battery")
    shell = next(p for p in pack.parts if p.name == "shell")
    np.testing.assert_allclose(shell.size, installed.size)
    charger = ra.load("three_bay_charger")
    bed = next(p for p in charger.parts if p.name == "bed")
    for x in (-0.106, 0, 0.106):
        at = np.add(bed.center, [x, 0, bed.half[2]])
        for p in charger.parts:
            if p.visible and p.center[2] + p.half[2] > at[2] + 1e-9:
                assert any(abs(np.subtract(p.center, at)[:2]) > p.half[:2] + shell.half[:2])
