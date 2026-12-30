"""Cooking equipment retains the pickup layout's placement and support contracts."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.cooking import BURNERS, EFFICIENCY, LIDS
from roboassets.kitchen_design import ORDER, plan_seed


def test_cooking_is_opt_in_and_preserves_the_original_layout():
    assert [j.name for j in ra.oven().joints] == [
        "door",
        "lower_rack",
        "upper_rack",
        *BURNERS,
        "temperature",
        "timer",
    ]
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
            if joint.name not in BURNERS:
                continue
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


def test_mixing_taps_and_swinging_spout_are_independent():
    pytest.importorskip("robophysics")
    sink = ra.Device("sink")
    hot = sink.turn(0.15, key="hot", steps=110)
    assert sink.outlet_temperature == pytest.approx(55)
    assert hot["hot_water.flow"] > 0 and hot["cold_water.flow"] == 0
    mixed = sink.turn(0.15, key="cold", steps=110)
    assert sink.outlet_temperature == pytest.approx(35)
    assert mixed["basin.volume"] > hot["basin.volume"]
    assert sink.turn(0.4, key="spout", steps=350)["spout.q"] == pytest.approx(1.05)
    sink.turn(-0.15, key="hot", steps=110)
    assert sink.outlet_temperature == pytest.approx(15)
    stopped = sink.turn(-0.15, key="cold", steps=110)
    assert sink.outlet_temperature is None
    assert sink.step(steps=50)["basin.volume"] == stopped["basin.volume"]


def test_radiant_elements_oven_timer_and_racks():
    pytest.importorskip("robophysics")
    oven = ra.Device("oven")
    for key in BURNERS:
        active = oven.turn(0.15, key=key, steps=110)
        assert active["element_" + key + ".heat_w"] > 1500
        assert active["load.current"] == 0
        oven.turn(-0.15, key=key, steps=110)
    oven.turn(0.15, key="temperature", steps=110)
    assert oven.setpoint == pytest.approx(200)
    oven.turn(0.025, key="timer", steps=3)
    oven.step(steps=30)
    assert 0 < oven.remaining < 4
    start = oven.switch()
    assert start["load.current"] > 0
    end = oven.step(steps=int(oven.remaining / oven.world.dt) + 2)
    assert not oven.running and end["load.current"] == 0
    assert end["inside.temperature"] > start["inside.temperature"]
    oven.step({"door": 35}, steps=400)
    for name in ("lower_rack", "upper_rack"):
        assert oven.step({name: 25}, steps=200)[name + ".q"] == pytest.approx(0.32)
        assert oven.switch()["load.current"] == 0
        assert oven.step({name: -25}, steps=200)[name + ".q"] == pytest.approx(0)


def test_pan_detection_tracks_lift_off():
    pytest.importorskip("robophysics")
    places = ra.cooking_setup(ra.kitchen(0).places)
    assert set(ra.pans_on_hob(places)) == {"front_left", "rear_right"}
    hob, pan = [
        next(p for p in places if p.name == name) for name in ("oven", "pbr_hemlagad_saucepan")
    ]
    w = ra.make_world([hob, pan])
    assert ra.pans_on_hob([hob, pan], w) == {"rear_right": pan.name}
    w.step({"forces": np.array([[0, 0, pan.asset.parts[0].mass * 24]])}, steps=30)
    assert not ra.pans_on_hob([hob, pan], w)


@pytest.mark.parametrize(
    "recipe",
    [
        "47474701440104006f76656e4f9f11c8f788f5188b2ad07e0f51872d7d2150eb686d7d40df30211e5a9257ab595c8315",
        "474747014401040073696e6bb1e55d621f42323399fb84f16ff34a60a9cabf8a592b75b196b3c5d4bfc8965f72c4985f",
    ],
)
def test_original_single_joint_recipes_still_decode(recipe):
    assert len(ra.ggg.loads(bytes.fromhex(recipe)).joints) == 1


def test_open_door_window_matches_the_pinned_rack_scene():
    from dataclasses import replace

    from roboassets.range_mesh import oven

    asset = ra.oven()
    pose = asset.joints[0].transform(np.pi / 2)
    rot = pose[:3, :3]
    frozen = replace(
        asset,
        parts=[
            replace(
                p,
                center=tuple((pose @ [*p.center, 1])[:3]),
                size=tuple(abs(rot) @ p.size),
                link="fixed",
                mass=0.0,
            )
            if p.link == "door"
            else p
            for p in asset.parts
        ],
        joints=asset.joints[1:],
        sites=[],
    )
    closed, opened = oven(asset), oven(frozen)
    for name in ("panel", "inner", "window", "lining"):
        np.testing.assert_allclose(opened[name][0], closed[name][0] @ rot.T, atol=1e-8)
