"""Every example reached from Models must keep the selected stock and its physical data."""

import json

import numpy as np

import roboassets as ra
from examples.export_model_kitchens import DESTINATION, examples
from roboassets.kitchen_design import ORDER, slots
from roboassets.kitchen_stock import _CHOCOLATE


def test_wrappers_face_the_open_side_of_each_door_rack():
    doors = set()
    for plan in ORDER:
        inventory = slots(*plan)
        units = {s.choices[0].name: s.choices[0] for s in inventory}
        for slot in inventory:
            if slot.choices[0].asset.name not in _CHOCOLATE:
                continue
            owner, joint = slot.carrier
            door = units[owner]
            doors.add((door.asset.name, joint))
            assert {p.asset.name for p in slot.choices} == set(_CHOCOLATE)
            for bar in slot.choices:
                # Relative to the moving door, each printed -Y face points
                # away from the liner throughout its travel.
                np.testing.assert_allclose(-bar.root[:3, 1], door.root[:3, 1], atol=1e-10)
    assert doors == {
        ("refrigerator_french_door", "door"),
        ("refrigerator_french_door", "door_right"),
        ("refrigerator_panel_ready", "door"),
        ("refrigerator_top_freezer", "door"),
    }


def test_model_examples_fit_and_replay_without_rescaling():
    pages = json.loads(DESTINATION.read_bytes())
    assert pages == examples()
    assert len({page["seed"] for page in pages.values()}) > 1
    assert {pages[key]["slot"] for key in ra.models_for("mug")} == {"cortado_mug"}
    options_by_room = {}
    for key, page in pages.items():
        slot = page["slot"]
        seed, density = page["seed"], page["density"]
        base = ra.kitchen_recipe(seed, density=density)
        recipe = {**base, "swaps": {slot: key}}
        room = ra.kitchen(**recipe)
        assert room.recipe() == recipe
        placement = next(place for place in room.places if place.name == slot)
        assert placement.asset.name == key and not placement.asset.specimen
        if key in ("dinner_fork", "butter_spreader", "soup_bowl"):
            support = slot.rsplit("__", 1)[0] + "__"
            occupants = [p.asset.name for p in room.places if p.name.startswith(support)]
            assert occupants.count(key) == 1
            if key in ("dinner_fork", "butter_spreader"):
                assert {"dinner_fork", "butter_spreader"} <= set(occupants)
        np.testing.assert_allclose(placement.asset.bounds, ra.load(key).bounds, atol=1e-12, rtol=0)
        source = ra.model_info(key)
        if (seed, density) not in options_by_room:
            options_by_room[seed, density] = ra.kitchen_options(**base)
        options = options_by_room[seed, density][slot]["choices"]
        choice = next(o for o in options if o["model"] == key)
        for field in ("size_mm", "mass_g", "grip_points_mm", "grip_width_mm", "interactions"):
            assert choice.get(field) == source.get(field), (key, field)
