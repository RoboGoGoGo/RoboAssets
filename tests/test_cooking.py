"""Cooking equipment retains the pickup layout's placement and support contracts."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.cooking import BURNERS, EFFICIENCY, LIDS
from roboassets.kitchen_design import ORDER, plan_seed


def test_cooking_is_opt_in_and_preserves_the_original_layout():
    assert [j.name for j in ra.oven().joints] == ["door"]
    for number in range(len(ORDER)):
        room = ra.kitchen(plan_seed(number))
        original = {p.name: p for p in room.places}
        upgraded = ra.cooking_setup(room.places)
        places = {p.name: p for p in upgraded}
        assert places.keys() - original.keys() == {"pbr_hemlagad_saucepan_lid"}
        for name, p in original.items():
            assert p.center == places[name].center and p.yaw == places[name].yaw
            if name not in ("oven", "pbr_hemlagad_saucepan"):
                assert p is places[name]
        assert places["oven"].asset.joints[0] == original["oven"].asset.joints[0]
        lid = places["pbr_hemlagad_saucepan_lid"]
        seat = places["oven"].interaction_points()["pan_rear_right"]
        np.testing.assert_allclose(lid.center, seat + [0, 0, 0.094], atol=1e-5)
        assert ra.cooking_setup(upgraded) == upgraded


def test_knobs_clear_panel_and_each_other_through_travel():
    for asset in (
        ra.gas_range(),
        ra.gas_range(next(p.asset for p in ra.kitchen(0).places if p.name == "oven")),
    ):
        assert ra.ggg.loads(ra.ggg.dumps(asset)) == asset
        assert ra.Asset.loads(asset.dumps()) == asset
        dials = [p for p in asset.parts if p.collision and p.link in BURNERS]
        for joint in asset.joints[1:]:
            dial = next(p for p in dials if p.link == joint.name)
            for angle in np.linspace(0, joint.travel, 37):
                pose = joint.transform(angle)
                center = (pose @ np.r_[dial.center, 1])[:3]
                half = np.abs(pose[:3, :3]) @ dial.half
                for other in asset.parts:
                    if other.link == joint.name:
                        continue
                    assert np.any(abs(center - other.center) >= half + other.half - 1e-9), (
                        other.name
                    )


@pytest.mark.parametrize("name", BURNERS)
def test_independent_valve_effort_flame_heat_and_reset(name):
    pytest.importorskip("robophysics")
    p = ra.Place("range", ra.gas_range())
    w = ra.make_world([p])
    effort = w.key("range." + name, "effort")
    burner = "burner_" + name
    assert p.state(w)[burner + ".watts"] == 0
    w.step({effort: 0.04}, steps=50)
    low = p.state(w)
    w.step({effort: 0.04}, steps=90)
    high = p.state(w)
    assert 0 < low[burner + ".watts"] < high[burner + ".watts"]
    assert high[burner + ".watts"] == pytest.approx(BURNERS[name][1] * EFFICIENCY)
    assert low[burner + ".fuel"] > high[burner + ".fuel"]
    assert high["zone_" + name + ".temperature"] > 293.15
    assert high["load.current"] == pytest.approx(0, abs=1e-9)
    assert all(high["burner_" + k + ".watts"] == 0 for k in BURNERS if k != name)
    w.step({effort: -0.04}, steps=140)
    assert p.state(w)[burner + ".watts"] == 0
    w.reset()
    assert p.state(w)["zone_" + name + ".temperature"] == 293.15


@pytest.mark.parametrize("name", LIDS)
def test_lid_is_independent_and_seats_without_drift(name):
    pytest.importorskip("robophysics")
    original = ra.Place("pot", ra.load(name), (0.1, -0.05, 0), np.pi / 2)
    pan, lid = ra.split_lid(original)
    assert sum(p.asset.parts[0].mass for p in (pan, lid)) == pytest.approx(
        original.asset.parts[0].mass
    )
    before = {p.name: original.root @ np.r_[p.center, 1] for p in original.asset.parts if p.visible}
    for piece in (pan, lid):
        assert ra.ggg.loads(ra.ggg.dumps(piece.asset)) == piece.asset
        for part in piece.asset.parts:
            if part.visible:
                np.testing.assert_allclose(
                    piece.root @ np.r_[part.center, 1], before.pop(part.name), atol=1e-9
                )
    assert not before
    w = ra.make_world([pan, lid])
    w.step(steps=30)
    rest = lid.interaction_points()["left_side"]
    np.testing.assert_allclose(lid.interaction_points(w)["left_side"], rest, atol=1e-4)
    w.step({"forces": np.array([[0, 0, 0], [0, 0, lid.asset.parts[0].mass * 24]])}, steps=30)
    assert lid.interaction_points(w)["left_side"][2] > rest[2] + 0.1
    assert abs(pan.state(w)["body.position"][2] - pan.asset.parts[0].center[2]) < 1e-4


def test_two_burners_and_lid_render_independently():
    pytest.importorskip("robophysics")
    pytest.importorskip("robographics")
    places = tuple(
        p
        for p in ra.cooking_setup(ra.kitchen(0).places)
        if p.name == "oven" or p.name.startswith("pbr_hemlagad_saucepan")
    )
    w = ra.make_world(places)
    view = ra.Visuals(places, label_resolution=0)
    assert (
        view.labels["pbr_hemlagad_saucepan.body"] != view.labels["pbr_hemlagad_saucepan_lid.body"]
    )
    active = ["oven.front_left", "oven.rear_right"]
    state = w.step({w.key(key, "effort"): 0.04 for key in active}, steps=20)
    view.update(w, state)
    for key, (live, z, _) in view._flames.items():
        assert (live[2, 3] + 0.014 > z) == (key in active)
    w.reset()
    view.update(w)
    assert all(live[2, 3] + 0.014 < z for live, z, _ in view._flames.values())
