"""Pins keep optional photographed stock independent of household sampling."""

import json
from pathlib import Path

import pytest

import roboassets as ra
from roboassets import captures
from roboassets.kitchen_design import ORDER, slots


def test_scans_are_explicit_and_keep_full_scale():
    seen = set()
    positions = 0
    for plan in ORDER:
        for slot in slots(*plan):
            if not slot.household_count:
                continue
            n = slot.household_count
            # Optional models also occur in drawers with no photographed stock.
            extra = slot.choices[n:]
            positions += any(p.asset.name.startswith("scan_") for p in extra)
            assert all(not p.asset.name.startswith("scan_") for p in slot.choices[:n])
            for household in (0, 1, 87, 255):
                i = (household + slot.offset) % n if household else 0
                assert slot.pick(household) is slot.choices[i]
            for place in extra:
                if not place.asset.name.startswith("scan_"):
                    if place.name == "sponge":
                        assert place.asset.name == "pbr_svampig_sponge"
                    else:
                        kind = ra.object_type(place.asset.name)
                        assert kind and place.asset == ra.load_variant(
                            kind, place.asset.name, fidelity="L1"
                        )
                    continue
                assert place.asset.name in captures.MODELS
                assert place.asset == ra.load(place.asset.name)
                x, y, z = slot.choices[0].center
                if place.name == "cortado_mug":
                    y += 0.025
                assert place.center == (x, y, z)
                seen.add(place.asset.name)
    assert (positions, len(seen)) == (4335, 33)


def test_sample_scans_is_replayable_and_keeps_existing_pins():
    recipe = json.loads((Path(__file__).parents[1] / "examples/townhouse-market.json").read_bytes())
    saved = json.loads(json.dumps(recipe))
    additions = {
        "tea_cup_5": "scan_cole_hardware_mug_classic_blue",
        "plate_3": "scan_threshold_salad_plate_square_rim_porcelain",
        "plate_4": "scan_room_essentials_salad_plate_turquoise",
        "tea_cup_4": "scan_ace_coffee_mug_kristen_16_oz_cup",
    }
    result = ra.sample_scans(recipe)
    assert recipe == saved
    assert result == {**recipe, "swaps": {**recipe["swaps"], **additions}}
    assert ra.kitchen(**result).recipe() == result
    assert ra.sample_scans(recipe, count=0) == recipe
    for bad in (-1, True, 0.5):
        with pytest.raises(ValueError):
            ra.sample_scans(recipe, count=bad)
    more = ra.sample_scans(result, count=20)
    assert more["swaps"].items() >= result["swaps"].items()
    options = ra.kitchen_options(**more)
    for name, key in more["swaps"].items():
        if key.startswith("scan_"):
            info = next(row for row in options[name]["choices"] if row["model"] == key)
            assert info["scan"]["sha256"] == captures.MODELS[key]["sha256"]
            assert info["scan"]["contact"] == "solid_box"
            assert "grip_width_mm" not in info


def test_single_sponge_uses_the_counter_and_retains_its_identity_on_replay():
    recipe = ra.kitchen_recipe(seed=706812, template="townhouse_bar", density="everyday")
    key = "scan_big_o_sponges_assorted_cellulose_12_pack"
    slot = ra.kitchen_options(**recipe)["sponge"]
    assert slot["installed"] == "sponge"
    assert slot["support"] == ["dishwasher", "top"]
    scan = next(option for option in slot["choices"] if option["model"] == key)
    assert scan["scan"]["name"] == "Big O cellulose sponge (single)"
    assert scan["materials"] == ["cellulose"]
    assert scan["size_mm"] == [70.15, 125.75, 18.75]
    assert scan["origin_m"] == slot["origin_m"]
    assert scan["scan"]["contact"] == "solid_box"
    pinned = ra.kitchen_recipe(**recipe, swaps={"sponge": key})
    assert ra.kitchen(**pinned).recipe() == pinned
    assert ra.kitchen_options(**{**pinned, "household": 31})["sponge"]["installed"] == key
    assert "sponge" not in ra.kitchen_options(**{**recipe, "density": "tidy"})
