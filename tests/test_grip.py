"""Vertical grip dynamics and friction-limited cap rotation."""

from dataclasses import replace
from math import inf, nan, sqrt

import pytest

import roboassets as ra


def test_hold_release_reset_and_force_limits():
    tool = ra.load("rubber_mallet_280mm")
    jaws = ra.ParallelGrip()
    trial = jaws.bind(tool)
    assert trial.span == pytest.approx(0.0251797458)
    assert trial.capacity == pytest.approx(20 * sqrt(0.89 * 0.8))
    frames = trial.cycle()
    assert len(frames) == 401
    assert frames[50].gap == trial.span
    assert frames[200].height == pytest.approx(0.08)
    assert frames[280].state == "holding"
    assert frames[280].friction_force == pytest.approx(trial.mass * 9.81)
    assert frames[281].velocity == pytest.approx(-9.81 * trial.dt)
    assert frames[-1].state == "released"
    assert frames[-1].height == frames[-1].velocity == 0
    assert trial.reset() == frames[0]
    assert frames == trial.cycle()
    assert replace(jaws, opening=trial.span).bind(tool).cycle()[-1].state == "released"
    blocked = replace(jaws, opening=0.01).bind(tool)
    assert all(f.state == "blocked" and f.height == 0 for f in blocked.cycle())


def test_slip_does_not_reattach_and_material_round_trips():
    tool = ra.load("rubber_mallet_280mm")
    jaws = ra.ParallelGrip()
    smooth = ra.apply_material(tool, ra.Material("smooth", ra.Reading(0.01)))
    heavy = ra.apply_material(tool, ra.Material("heavy", ra.Reading(0.8)), mass=ra.Reading(3))
    for asset in smooth, heavy:
        trial = jaws.bind(ra.ggg.loads(ra.ggg.dumps(asset, inline=True)))
        frames = trial.cycle()
        assert any(f.state == "slipping" for f in frames)
        assert frames[280].state == "lost"
        assert all(abs(f.friction_force) <= trial.capacity for f in frames)
        assert trial.step(gap=0, lift=0).friction_force == 0
        assert trial.reset().state == "open"
    assert jaws.bind(tool).cycle()[280].state == "holding"


def test_no_fallback_to_an_unmarked_proxy():
    for name in ("olive_oil", "refrigerator"):
        with pytest.raises(ValueError):
            ra.ParallelGrip().bind(ra.load(name))
    for options in ({"opening": 0}, {"force": -1}, {"pad_friction": nan}, {"pad_height": inf}):
        with pytest.raises(ValueError):
            ra.ParallelGrip(**options)
    trial = ra.ParallelGrip().bind(ra.load("picardie_675"))
    for gap, lift in [(-0.1, 0), (0.1, 0), (0, nan)]:
        with pytest.raises(ValueError):
            trial.step(gap=gap, lift=lift)
    assert trial.frame.time == 0


@pytest.mark.parametrize("name", ra.CLOSURES)
def test_cap_traction_is_measured_at_rim(name):
    cap = ra.ScrewCap(name)
    # Enough torque to open if directly applied, but a weak grip slips.
    jaws = ra.ParallelGrip(opening=0.15, force=1)
    assert cap.step(0.5, grip=jaws, steps=50) == 0
    assert cap.step(0.5, grip=replace(jaws, opening=0.005, force=100), steps=50) == 0
    cap.step(0.5, grip=replace(jaws, force=100), steps=2000)
    assert cap.released
    cap.reset()
    assert cap.step(0.5, grip=replace(jaws, force=100, pad_friction=0)) == 0


def test_combined_torque_and_pull_share_the_same_budget():
    c = ra.ScrewCap("olive_oil")
    jaws = ra.ParallelGrip(force=15)
    assert c.step(0.32, grip=jaws) > 0
    c.reset()
    assert c.step(0.32, grip=jaws, axial_force=30) == 0
    assert c.step(0.32, axial_force=30) > 0


def test_lift_acceleration_can_exceed_the_static_margin():
    model = ra.load("pbr_dash_chef_series_hand_blender")
    trial = ra.ParallelGrip().bind(model)
    assert trial.capacity > trial.mass * 9.81
    slow = trial.cycle(height=0.02)
    assert slow[280].state == "holding"
    fast = trial.cycle(height=0.08)
    assert fast[280].state == "slipping"
    assert 0 < fast[280].lift - fast[280].height < trial.jaws.pad_height / 2
    assert fast[280].height == pytest.approx(0.078781, abs=1e-6)
    assert trial.cycle(height=0.16)[280].state == "lost"


def test_surface_grasp_release_and_replay():
    import csv
    from hashlib import sha256
    from pathlib import Path

    ledger = Path(__file__).parents[1] / "docs/reviews/surface-grasps.csv"
    with ledger.open() as file:
        rows = list(csv.DictReader(file))
    assert len({r["id"] for r in rows}) == len(rows) == 1813
    for row in rows:
        name = row["id"]
        stock = ra.load(name)
        fixed = ra.surface_grasp(name)
        assert replace(fixed, sites=stock.sites) == stock
        for asset, field in ((stock, "native_sha256"), (fixed, "corrected_sha256")):
            packet = ra.ggg.dumps(asset, inline=True)
            assert sha256(packet).hexdigest() == row[field]
            assert ra.ggg.loads(packet) == asset
        trial = ra.ParallelGrip().bind(fixed)
        assert trial.span * 1000 == pytest.approx(float(row["span_mm"]), abs=0.00006)
        assert float(row["after_mm"]) <= 0.01
    with pytest.raises(KeyError):
        ra.surface_grasp("unknown")
