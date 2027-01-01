"""Semantic identity is separate from a model's design, product and placement."""

import json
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
