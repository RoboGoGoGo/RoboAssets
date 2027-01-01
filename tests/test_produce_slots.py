"""Find compatible placements by ingredient and resolve repeatable, single-slot edits."""

import json
from pathlib import Path

import pytest

import roboassets as ra
from roboassets.fresh import _ITEMS, slot_choices

ROOT = Path(__file__).resolve().parents[1]


def test_single_change_preserves_the_rest_of_a_saved_room():
    original = (ROOT / "examples/townhouse-market.json").read_text()
    recipe = json.loads(original)
    before = ra.kitchen(**recipe)
    choices = ra.specimen_slots(recipe, "gold_kiwi")
    assert tuple(s["slot"] for s in choices) == ("apple", "apple_2")
    assert choices[0]["support"] == ["refrigerator_panel_ready", "floor_partition"]
    assert choices[0]["installed"] == choices[0]["model"] == "kiwi"
    assert ra.swap_specimen(recipe, "gold_kiwi") == recipe
    swapped = ra.swap_specimen(recipe, "white_peach", slot="apple")
    assert recipe == json.loads(original)
    assert swapped["swaps"] == {**recipe["swaps"], "apple": "peach"}
    assert swapped["produce"] == {**recipe["produce"], "apple": "white_peach"}
    after = ra.kitchen(**swapped)
    assert after.recipe() == swapped
    assert [a.name for a, b in zip(before.places, after.places, strict=True) if a != b] == ["apple"]
    assert ra.swap_specimen(recipe, "green_kiwi")["swaps"] == recipe["swaps"]


def test_slot_restrictions_and_partial_recipes():
    recipe = {
        "seed": 706812,
        "template": "townhouse_bar",
        "size": "standard",
        "placement": 19,
        "stock": "breakfast",
        "household": 87,
        "density": "tidy",
    }
    sampled = ra.swap_specimen(recipe, "roma")
    assert sampled["produce"] == {"tomato": "roma"}
    assert "swaps" not in sampled
    moved = ra.swap_specimen(sampled, "white_peach", slot="apple")
    assert moved["produce"] == {"tomato": "roma", "apple": "white_peach"}
    assert moved["swaps"] == {"apple": "peach"}
    assert ra.specimen_slots(recipe, "beefsteak") == ()
    assert ra.specimen_slots(recipe, "butternut") == ()
    for key, slot in (
        ("beefsteak", None),
        ("fuyu", "sink"),
        ("roma", "apple"),
        ("gold_kiwi", "missing"),
    ):
        with pytest.raises(ValueError, match="does not fit"):
            ra.swap_specimen(recipe, key, slot=slot)
    with pytest.raises(ValueError, match="Unknown"):
        ra.specimen_slots(recipe, "unknown")


def test_examples_hold_all_fitting_produce_at_native_size():
    from roboassets.kitchen_design import ORDER

    pages = json.loads((ROOT / "studio/data/produce-kitchens.json").read_text())
    assert set(pages) == {s.food for s in _ITEMS}
    plans = set()
    verified = set()
    for food, location in pages.items():
        recipe = ra.kitchen_recipe(**{k: location[k] for k in ("seed", "stock", "density")})
        plans.add((recipe["template"], recipe["size"]))
        model = ra.models_for(food)[0]
        choices = slot_choices(ra.load(model, fidelity="L1"))
        assert choices
        for sample in choices:
            saved = ra.swap_specimen(recipe, sample.key, slot=location["slot"])
            assert saved.get("swaps", {}) == ({location["slot"]: model} if location["swap"] else {})
            obj = next(p for p in ra.kitchen(**saved).places if p.name == location["slot"])
            assert obj.asset == sample.build()
            verified.add(sample.key)
    assert len(plans) == len(pages)
    assert {template for template, _ in plans} == {template for template, _ in ORDER}
    assert len(verified) == 107
