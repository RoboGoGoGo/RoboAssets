"""Semantic identity is separate from a model's design, product and placement."""

import json
from dataclasses import replace
from importlib.resources import files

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
