"""Real-scale cookware stays centred on a burner and has an open cooking floor."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.cooking import PAN_OFFSETS
from roboassets.kitchen_design import ORDER, slots
from roboassets.kitchen_stock import item_info
from roboassets.solids import body_frame

PANS = {
    "pbr_cast_iron_skillet": ("L8SK3", 409.4, 271.3, 50.8, 5.2, 28, "honey"),
    "pbr_frying_pan": ("605.807.08", 560, 320, 60, 5, 30, "fluted"),
    "pbr_steel_wok": ("705.807.17", 580, 320, 110, 5, 30, "roma"),
}


@pytest.mark.parametrize("name", PANS)
def test_reference_dimensions_and_grip(name):
    sku, length, width, rim, floor, grip, _ = PANS[name]
    model = ra.simulation_asset(name)
    raw = ra.load(name)
    np.testing.assert_allclose(model.bounds, raw.bounds, atol=1e-8)
    assert not raw.radial and model.attachments
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    info = item_info(model)
    assert info["size_mm"][:2] == pytest.approx([length, width], abs=0.1)
    pan = info["cookware"]
    assert pan["sku"] == sku and pan["rim_height_mm"] == rim
    assert info["size_mm"][2] >= rim
    assert pan["depth_mm"] == pytest.approx(rim - floor)
    assert pan["floor_height_mm"] == pytest.approx(model.radial.sections[0][0] * 1000)
    assert pan["interior_ml"] == round(1e6 * model.radial.capacity)
    assert pan["burner_x_m"] == pytest.approx(model.parts[0].center[0])
    assert 0 < pan["flat_diameter_mm"] < pan["opening_mm"] < pan["diameter_mm"]
    assert info["grip_width_mm"] == grip
    points = ra.Place("pan", model).interaction_points()
    for label, sign in (("left_side", -1), ("right_side", 1)):
        x, y, z = points[label]
        assert x > pan["burner_x_m"] + pan["diameter_mm"] / 2000
        assert y == pytest.approx(sign * grip / 2000)
        assert 0 < z < model.bounds[1, 2]


def test_burner_centre_is_invariant_in_all_plans():
    for plan in ORDER:
        inventory = slots(*plan)
        items = [slot.choices[0] for slot in inventory]
        oven = next(p for p in items if p.name == "oven")
        burner = oven.interaction_points()["pan_front_left"]
        name = ra.pans_on_hob(items)["front_left"]
        slot = next(s for s in inventory if s.choices[0].name == name)
        assert slot.swappable and slot.minimum == 0
        assert {p.asset.name for p in slot.choices} == set(PANS)
        for place in slot.choices:
            base = (place.root @ [PAN_OFFSETS[place.asset.name], 0, 0, 1])[:3]
            np.testing.assert_allclose(base, burner, atol=1e-6)
            assert ra.pans_on_hob([oven, place]) == {"front_left": name}


def test_pinned_pan_does_not_move_or_replace_neighbours():
    room = ra.kitchen(706812, template="townhouse_bar", size="standard", household=87)
    original = room.recipe()
    name = ra.pans_on_hob(room.places)["front_left"]
    choices = ra.kitchen_options(**original)[name]
    assert choices["support"] == ["oven", "zone_0"]
    assert {q["model"] for q in choices["choices"]} == set(PANS)
    for key in PANS:
        recipe = {**original, "swaps": {name: key}}
        changed = ra.kitchen(**recipe)
        assert changed.recipe() == recipe
        for before, after in zip(room.places, changed.places, strict=True):
            if after.name == name:
                assert after.asset.name == key
                match = next(q for q in choices["choices"] if q["model"] == key)
                np.testing.assert_allclose(match["origin_m"], after.center)
                assert match["yaw_rad"] == after.yaw
            else:
                assert before == after


def _pose(world, place):
    body = place.state(world)
    pose = np.eye(4)
    pose[:3, :3] = body["body.rotation"]
    pose[:3, 3] = body["body.position"]
    return pose @ np.linalg.inv(body_frame(place.asset)[0])


@pytest.mark.parametrize("name", PANS)
def test_food_reaches_the_interior_and_resets(name):
    pytest.importorskip("robophysics")
    *_, kind = PANS[name]
    pan = ra.Place("pan", ra.simulation_asset(name))
    meta = item_info(pan.asset)["cookware"]
    start = (meta["burner_x_m"], 0, meta["rim_height_mm"] / 1000 + 0.020)
    fruit = ra.Place("fruit", ra.specimen_info(kind).build(), start)
    world = ra.make_world([pan, fruit], dt=0.002)
    world.step(steps=160)
    relative = np.linalg.inv(_pose(world, pan)) @ _pose(world, fruit)
    expected = (start[0], 0, meta["floor_height_mm"] / 1000)
    np.testing.assert_allclose(relative[:3, 3], expected, atol=0.0005)
    world.reset()
    for item in (pan, fruit):
        np.testing.assert_allclose(_pose(world, item), item.root, atol=1e-8)
