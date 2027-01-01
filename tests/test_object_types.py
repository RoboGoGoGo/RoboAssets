"""Semantic identity is separate from a model's design, product and placement."""

import csv
import json
from dataclasses import replace
from importlib.resources import files
from pathlib import Path

import pytest

import roboassets as ra


def test_registry_is_unambiguous_and_resolves_across_families():
    registry = json.loads(files("roboassets").joinpath("data/object_types.json").read_text())
    seen = set()
    assert not registry["produce"].keys() & registry["objects"].keys()
    for groups in ("produce", "objects"):
        for key, ids in registry[groups].items():
            assert ids
            assert ra.models_for(key) == tuple(ids)
            for name in ids:
                assert name not in seen
                seen.add(name)
                assert ra.object_type(name) == key
                assert ra.model_alternatives(name) == tuple(m for m in ids if m != name)
                assert ra.model_info(name)["object_type"] == key
    assert registry["details"].keys() <= seen
    assert ra.object_type("tomato") == ra.object_type("salad_tomato") == "tomato"
    assert ra.object_type("tomato_juice") != "tomato"
    assert ra.object_type("vine_tomato") != "tomato"
    assert ra.object_type("complexion_sponge") != "dish_sponge"
    assert ra.model_alternatives("sponge") == (
        "pbr_svampig_sponge",
        "scan_big_o_sponges_assorted_cellulose_12_pack",
    )
    assert "scan_razer_naga_mmo_gaming_mouse" in ra.model_alternatives("mouse")
    assert ra.model_alternatives("tomato_juice") == ()


def test_public_catalog_reflects_the_named_models_and_actions():
    from examples.sync_model_index import INDEX, updates

    stale = [name for name, _, _ in updates(INDEX.read_text("utf-8"))]
    assert not stale, f"Run python examples/sync_model_index.py for {stale}"


def test_every_movable_kitchen_model_has_a_type_even_outside_swap_menus():
    from roboassets.kitchen_design import ORDER, slots

    names = {
        p.asset.name
        for plan in ORDER
        for slot in slots(*plan)
        for p in slot.choices + slot.saved_only
        if p.asset.movable
    }
    for name in sorted(names):
        kind = ra.object_type(name)
        assert kind and name in ra.models_for(kind), name
        # A type can share a catalog name only with a member of that group.
        assert ra.object_type(kind) in (None, kind)
    assert ra.object_type("pbr_eklatera_black_jar") == "storage_jar"
    assert ra.object_type("cutting_board") == "cutting_board"
    assert ra.object_type("tomato_juice") == "tomato_juice"
    assert ra.variants_for("dinner_fork") == ("dinner_fork",)
    assert ra.model_alternatives("dinner_fork") == ()
    assert ra.variants_for("dairy_cream") == ("heavy_cream",)
    assert ra.variants_for("dairy_cream", include_extended=True) == ("cream_carton", "heavy_cream")
    assert "scan_cole_hardware_mini_honey_dipper" in ra.variants_for("honey_dipper")
    assert ra.variants_for("honey_dipper", grasp_mm=(0, 85)) == ("honey_dipper",)


def test_a_shared_product_word_does_not_qualify_an_unrepaired_substitute():
    review = Path(__file__).parents[1] / "docs/reviews/kitchen-substitutions.csv"
    with review.open() as file:
        for row in csv.DictReader(file):
            if row["verdict"] == "hold":
                assert row["id"] not in ra.models_for(row["type"]), row["finding"]


def test_portion_marks_do_not_create_a_grip_inside_a_stick_of_butter():
    assert ra.model_info("butter_stick")["label"] == "Bare butter stick"
    assert ra.model_info("pbr_butter_stick")["label"] == "Butter stick on paper"
    assert ra.variants_for("butter_stick", grasp_mm=(0, 35)) == ("pbr_butter_stick",)
    for key, span in (("pbr_butter_stick", 34), ("butter_stick", 36)):
        info = ra.model_info("butter_stick", variant=key)
        assert info["mass_g"] == 113
        assert info["grip_width_mm"] == span
        left, right = info["grip_points_mm"]
        assert left[0] == right[0] and abs(left[0]) < 8
        assert left[1] == -span / 2 and right[1] == span / 2
        for level in ("L0", "L1"):
            model = ra.load_variant("butter_stick", key, fidelity=level)
            trial = ra.ParallelGrip().bind(model)
            assert trial.span * 1000 == pytest.approx(span, abs=0.0005)
            assert trial.cycle()[280].state == "holding"


def test_kitchen_variants_follow_the_food_on_the_shelf():
    recipe = ra.kitchen_recipe(
        706812,
        template="townhouse_bar",
        size="standard",
        stock="breakfast",
        density="everyday",
        household=87,
        placement=19,
    )
    variants = ra.kitchen_variants(recipe, grasp_mm=(0, 85), max_mass_g=500)
    assert variants["kefir"] == ("cream_carton", "heavy_cream")
    assert variants["butter_stick"] == ("butter_stick", "pbr_butter_stick")
    assert ra.kitchen_variants(recipe)["cheddar_block"] == ("cheddar_block", "pbr_cheese_wedge")
    shot = ra.sample_variants(recipe, seed=17, slots=["butter_stick"], grasp_mm=(0, 35))
    assert shot["swaps"] == {"butter_stick": "pbr_butter_stick"}
    assert ra.kitchen(**shot).recipe() == shot
    assert "swaps" not in recipe


def test_all_grouped_models_have_studio_metadata_without_duplicating_kitchen_stock():
    from examples.export_kitchen_items import DESTINATION, OTHER_MODELS, catalog_items
    from roboassets.grip import _variant_contacts
    from roboassets.model_info import item_info

    stock = json.loads(DESTINATION.read_bytes())
    other = json.loads(OTHER_MODELS.read_bytes())
    assert not stock.keys() & other.keys()
    assert other == catalog_items(stock)
    registry = json.loads(files("roboassets").joinpath("data/object_types.json").read_text())
    for kind, names in (registry["produce"] | registry["objects"]).items():
        for name in names:
            info = stock[name] if name in stock else other[name]
            assert info["object_type"] == kind
            if name in stock and kind in registry["produce"]:
                # Stock fruit uses L1 with the reviewed surface contacts.
                assert info == item_info(_variant_contacts(ra.load(name, fidelity="L1")))
            else:
                assert info == ra.model_info(name)


def test_imported_box_proxies_are_excluded_by_grip_even_for_extended_members():
    key = "prop_vintage_stapler"
    assert key in ra.variants_for("stapler", include_extended=True)
    assert key not in ra.variants_for("stapler", grasp_mm=(0, 85), include_extended=True)
    info = ra.model_info(key)
    assert info["scan"]["license"] == "CC0 1.0"
    assert info["scan"]["credit"] == "Mateusz Sadek"
    assert "grip_width_mm" not in info


def test_vary_one_kind_at_a_time_and_save_the_actual_choices():
    base = ra.kitchen_recipe(706812, template="townhouse_bar", size="standard", density="everyday")
    saved = json.loads(json.dumps(base))
    shots = [ra.sample_variants(base, seed=i, slots=["tomato", "sponge"]) for i in range(3)]
    assert base == saved
    assert len({v["produce"]["tomato"] for v in shots}) == 3
    assert len({v["swaps"]["sponge"] for v in shots}) == 3
    for index, shot in enumerate(shots):
        assert shot == {**base, "produce": shot["produce"], "swaps": shot["swaps"]}
        assert set(shot["produce"]) == {"tomato"}
        assert set(shot["swaps"]) == {"sponge"}
        assert ra.specimen_info(shot["produce"]["tomato"]).food == "tomato"
        assert ra.object_type(shot["swaps"]["sponge"]) == "dish_sponge"
        assert ra.kitchen(**shot).recipe() == shot
        assert ra.sample_variants(base, seed=index, slots="tomato")["produce"] == shot["produce"]
        more = ra.sample_variants(shot, seed=index + 1)
        assert shot["swaps"].items() <= more["swaps"].items()
        assert shot["produce"].items() <= more["produce"].items()
    with pytest.raises(ValueError, match="placement"):
        ra.sample_variants(base, seed=1, slots="missing")
    with pytest.raises(ValueError, match="variant seed"):
        ra.sample_variants(base, seed=True)


def test_variant_follows_the_installed_model_instead_of_the_placement_name():
    base = ra.kitchen_recipe(706812, template="townhouse_bar", swaps={"apple": "plum"})
    shot = ra.sample_variants(base, seed=42, slots="apple")
    assert shot["swaps"] == {"apple": "plum"}
    assert ra.specimen_info(shot["produce"]["apple"]).food == "plum"
    assert ra.kitchen_variants(base)["apple"] == ra.variants_for("plum")


def _breakfast():
    return ra.kitchen_recipe(
        706812,
        template="townhouse_bar",
        size="standard",
        stock="breakfast",
        density="everyday",
        household=87,
        placement=19,
    )


def test_kitchen_variants_apply_limits_to_actual_models_after_room_fit():
    base = _breakfast()
    options = ra.kitchen_variants(base)
    assert "beefsteak" in ra.variants_for("tomato")
    assert "beefsteak" not in options["tomato"]
    assert options["apple"] == ("long_pear",)
    assert len(options["cortado_mug"]) == 15
    limits = {"grasp_mm": (0, 85), "max_mass_g": 500}
    fits = ra.kitchen_variants(base, **limits)
    assert fits["cortado_mug"] == ra.variants_for("mug", **limits)
    assert len(fits["cortado_mug"]) == 8
    assert "sponge" not in fits
    for name, keys in fits.items():
        assert keys == tuple(k for k in options[name] if k in keys)
    assert ra.kitchen_variants(base, max_size_mm=(106, 70, 36))["sponge"] == ("sponge",)
    assert ra.kitchen_variants(base, grasp_mm=(39, 65), max_mass_g=80)["tomato"] == (
        "honey",
        "campari",
        "cocoa",
        "baby_roma",
        "roma",
        "vine",
    )
    assert ra.kitchen_variants(base, max_mass_g=0) == {}


def test_kitchen_sampling_preserves_pins_and_fails_on_an_impossible_request():
    base = _breakfast()
    original = json.loads(json.dumps(base))
    limits = {"grasp_mm": (0, 85), "max_mass_g": 100}
    eligible = ra.kitchen_variants(base, **limits)
    assert eligible["cortado_mug"] == ("pbr_camping_mug",)
    shot = ra.sample_variants(base, seed=17, **limits)
    chosen = {**shot["produce"], **shot["swaps"]}
    assert chosen.keys() == eligible.keys()
    assert all(key in eligible[name] for name, key in chosen.items())
    assert shot == ra.sample_variants(base, seed=17, slots=list(reversed(eligible)), **limits)
    assert base == original
    assert ra.kitchen(**shot).recipe() == shot
    pinned = {**base, "produce": {"tomato": "sunrise"}, "swaps": {"cortado_mug": "cortado_mug"}}
    protected = ra.sample_variants(pinned, seed=17, **limits)
    assert protected["produce"]["tomato"] == "sunrise"
    assert protected["swaps"]["cortado_mug"] == "cortado_mug"
    reroll = ra.sample_variants(pinned, seed=17, slots=["cortado_mug", "tomato"], **limits)
    assert reroll["swaps"] == {"cortado_mug": "pbr_camping_mug"}
    assert reroll["produce"] == {"tomato": shot["produce"]["tomato"]}
    with pytest.raises(ValueError, match="variant.*sponge"):
        ra.sample_variants(base, seed=1, slots=["tomato", "sponge"], **limits)
    assert ra.sample_variants(base, seed=1, max_mass_g=0) == base
    for invalid in [{"max_mass_g": float("nan")}, {"grasp_mm": (85, 40)}, {"max_size_mm": [0]}]:
        with pytest.raises(ValueError):
            ra.sample_variants(base, seed=1, slots=[], **invalid)
        with pytest.raises(ValueError):
            ra.kitchen_variants(base, **invalid)


def test_action_must_belong_to_the_actual_choice():
    assert ra.variants_for("ice_cream_scoop", interaction="scoop") == (
        "ikea_80584512",
        "ikea_80620341",
    )
    assert ra.variants_for("ice_cream_scoop", interaction="eject") == ("ikea_80584512",)
    assert ra.pick_variant("ikea_80620341", 133, interaction="eject") == "ikea_80584512"
    assert "ikea_80584512" in {entry.name for entry in ra.search(interaction="eject")}
    assert ra.variants_for("ice_cream_scoop", interaction="eject", max_mass_g=50) == ()
    with pytest.raises(ValueError, match="No compatible"):
        ra.pick_variant("ice_cream_scoop", 0, interaction="ej")
    assert len(ra.variants_for("peeler", interaction="peel")) == 5
    assert ra.variants_for("peeler", interaction="core", grasp_mm=(30, 33)) == (
        "pbr_swivel_peeler",
    )
    assert "ikea_40578259" not in ra.variants_for("peeler", interaction="core")
    assert len(ra.variants_for("soup_ladle", interaction="pour")) == 3
    assert (
        sum(k.startswith("picardie") for k in ra.variants_for("drinking_glass", interaction="pour"))
        == 6
    )
    assert ra.variants_for("tomato", interaction="grasp") == ra.variants_for("tomato")
    assert ra.variants_for("tomato", interaction="pour") == ()
    assert ra.alternatives("tomato", interaction="cut") == ()
    for bad in ("", " ", 7, ["peel"]):
        with pytest.raises(ValueError, match="interaction"):
            ra.variants_for("tomato", interaction=bad)
        with pytest.raises(ValueError, match="interaction"):
            ra.variants_for("unknown", interaction=bad)


def test_kitchen_action_follows_installed_type_and_respects_pins():
    k = "drawers_2__drawer_1_bottom__82_m73"
    room = ra.kitchen_recipe(seed=320043, density="everyday", swaps={k: "ikea_80620341"})
    assert ra.kitchen_variants(room, interaction="eject") == {k: ("ikea_80584512",)}
    assert ra.sample_variants(room, seed=2, interaction="eject") == room
    updated = ra.sample_variants(room, seed=2, slots=k, interaction="eject")
    assert updated == {**room, "swaps": {k: "ikea_80584512"}}
    assert ra.kitchen_variants(room, interaction="eject", max_mass_g=50) == {}
    with pytest.raises(ValueError, match="No compatible"):
        ra.sample_variants(room, slots=k, seed=3, interaction="pour")
    with pytest.raises(ValueError, match="interaction"):
        ra.kitchen_variants(room, interaction=True)


def test_variant_lookup_resolves_the_exact_model_outside_a_room():
    registry = json.loads(files("roboassets").joinpath("data/object_types.json").read_text())
    for group in registry["produce"]:
        keys = ra.variants_for(group)
        assert keys and keys == tuple(sample.key for sample in ra.alternatives(group))
        for key in keys:
            sample = ra.specimen_info(key)
            actual = ra.load_variant(group, key)
            assert actual.specimen == key
            assert actual == sample.build()
            assert actual == ra.ggg.loads(ra.ggg.dumps(actual))
            info = ra.model_info(group, variant=key)
            assert info["object_type"] == group
            assert info["model"] == sample.model == actual.name == ra.models_for(group)[0]
            assert ra.load_variant(sample.model, key) == actual
            assert key in ra.variants_for(sample.model)
            assert info["label"] == sample.label
            assert info["size_mm"] == list(sample.size_mm)
            assert info["size_source"] == info["mass_source"] == "estimated"
            assert info["mass_g"] == sample.mass_g
            assert info["grip_width_mm"] == sample.diameter_mm
            assert info["grip_height_mm"] == sample.grip_height_mm
            assert info["state"] == "whole"
            assert "example" not in info
    for group, ids in registry["objects"].items():
        assert ra.variants_for(group, include_extended=True) == tuple(ids)
        assert ra.variants_for(group) == tuple(k for k in ids if ra.catalog_status(k) == "active")
        for key in ids:
            stock, selected = ra.load(key), ra.load_variant(group, key)
            assert replace(selected, sites=stock.sites) == stock
            if selected.sites != stock.sites:
                assert selected == ra.surface_grasp(key)
                assert selected == ra.ggg.loads(ra.ggg.dumps(selected, inline=True))
            assert ra.model_info(group, variant=key) == {**ra.model_info(key), "variant": key}
    assert ra.variants_for("sponge") == ra.variants_for("dish_sponge")
    assert ra.variants_for("granny_smith") == ("green_apple",)
    assert ra.load_variant("salad_tomato", "roma").name == "salad_tomato"
    assert ra.load_variant("tomato", "vine", fidelity="L0").radial is None
    assert ra.load("tomato").specimen is None
    assert ra.variants_for("tomato_juice") == ()


def test_variant_filters_use_each_objects_actual_grip_and_mass():
    assert len(ra.variants_for("tomato")) == 12
    assert "beefsteak" not in ra.variants_for("tomato", grasp_mm=(0, 85))
    assert ra.variants_for("dish_sponge", grasp_mm=(0, 120)) == ("pbr_svampig_sponge",)
    assert ra.variants_for("sponge", max_mass_g=15) == ("pbr_svampig_sponge",)
    assert ra.variants_for("sponge", max_size_mm=[106, 70, 36]) == ("sponge",)
    assert not ra.variants_for("sponge", grasp_mm=(0, 85))
    assert not ra.variants_for("mug", max_mass_g=0)
    for key in ra.variants_for("mug", grasp_mm=(5, 85)):
        assert not key.startswith("scan_")
        assert 5 <= ra.model_info(key)["grip_width_mm"] <= 85
    for seed in range(12):
        key = ra.pick_variant("tomato", seed, slot="board", max_mass_g=110)
        assert key == ra.pick_specimen("tomato", seed, slot="board", max_mass_g=110).key
        assert key == ra.pick_variant("tomato", seed, slot="board", max_mass_g=110)
    assert {ra.pick_variant("dish_sponge", i) for i in range(3)} == set(
        ra.models_for("dish_sponge")
    )


@pytest.mark.parametrize("group", ["mug", "tomato", "unknown"])
def test_variant_rejects_invalid_requests(group):
    for args in [
        {"max_mass_g": float("inf")},
        {"max_mass_g": False},
        {"grasp_mm": (40, 20)},
        {"max_size_mm": [5, 5]},
        {"max_size_mm": [5, 5, -1]},
    ]:
        with pytest.raises(ValueError):
            ra.variants_for(group, **args)
    with pytest.raises(ValueError):
        ra.pick_variant(group, True)
    with pytest.raises(ValueError):
        ra.pick_variant(group, 4, slot="🍅")
    with pytest.raises(ValueError, match="No compatible"):
        ra.pick_variant(group, 2, max_size_mm=[0, 0, 0])
    with pytest.raises(ValueError):
        ra.load_variant(group, "green_apple")
    with pytest.raises(ValueError):
        ra.load_variant("granny_smith", "gala")
