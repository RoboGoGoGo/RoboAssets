"""Type discovery, physical filtering and stable selection pools."""

import json
from collections import defaultdict
from importlib import import_module
from importlib.resources import files

import roboassets as ra


def test_native_index_is_total_unambiguous_and_consistent_with_search():
    data = files("roboassets").joinpath("data")
    detailed = json.loads(data.joinpath("object_types.json").read_text("utf-8"))
    catalog = json.loads(data.joinpath("catalog_types.json").read_text("utf-8"))
    ids = set()
    members = defaultdict(list)
    for pool in (detailed["produce"], detailed["objects"], catalog):
        for key, names in pool.items():
            assert key.isidentifier() and names
            assert ra.object_type(key) in (None, key)
            for name in names:
                assert name not in ids, name
                ids.add(name)
                members[key].append(name)
    entries = ra.search()
    assert ids == {e.name for e in entries}
    assert ra.list_object_types() == tuple(sorted(members))
    for key, names in members.items():
        assert tuple(names) == ra.models_for(key, catalog=True)
        assert set(names) == {e.name for e in ra.search(object_type=key)}
    for e in entries:
        assert e.object_type == ra.object_type(e.name)
    for design in ra.designs():
        assert len({ra.object_type(k) for k in design.preset_ids}) == 1, design.key


def test_catalog_filter_combines_scope_action_and_stock_width():
    for scope in ("all", "active", "extended"):
        assert ra.list_object_types(scope=scope) == tuple(
            sorted({e.object_type for e in ra.search(scope=scope)})
        )
    assert "garlic_press" in ra.list_object_types(interaction="clean", scope="active")
    assert [e.name for e in ra.search(object_type="Garlic PRESS", interaction="clean")] == [
        "pbr_garlic_press"
    ]
    assert ra.search(object_type="table-lamp") == ra.search(object_type="table_lamp")
    assert not ra.search(object_type="unknown_model_type")
    ids = {e.name for e in ra.search(object_type="spice mill", width_mm=46)}
    assert "walnut_pepper_mill_46mm" in ids
    assert not ra.search(object_type="spice_mill", family="spice_mills", width_mm=47)
    lines = ra.designs(object_type="spice mill", width_mm=47)
    assert "walnut_pepper_mill_58mm" in {t.default_id for t in lines}
    assert all(ra.object_type(t.default_id) == "spice_mill" for t in lines)


def test_broader_discovery_does_not_silently_expand_kitchen_sampling():
    for model, kind in {
        "ikea_40577943": "food_container_lid",
        "ikea_20578123": "pot_lid",
        "refrigerator_french_door": "refrigerator",
        "ginger_ale": "soda_multipack",
        "ginger_ale_bottle": "soda_bottle",
        "prop_lemon": "lemon",
        "ikea_20512938": "ice_cube_tray",
        "scan_cole_hardware_electric_pot_cabana_55": "plant_pot",
    }.items():
        assert ra.object_type(model) == kind
        assert model in ra.models_for(kind, catalog=True)
    assert "prop_lemon" not in ra.models_for("lemon")
    assert "ikea_20512938" not in ra.variants_for("ice_cube_tray")
    assert "ikea_20512938" in ra.model_alternatives("ice_cube_tray", catalog=True)
    assert len(ra.models_for("mug", catalog=True)) > len(ra.models_for("mug")) == 15
    assert not ra.models_for("missing_type", catalog=True)


def test_action_filter_skips_mesh_loading_and_reuses_physical_measurements(monkeypatch):
    info = import_module("roboassets.model_info")
    real = info.model_info
    seen = []

    def record(name):
        seen.append(name)
        return real(name)

    monkeypatch.setattr(info, "model_info", record)
    info._measurements.cache_clear()
    try:
        assert ra.variants_for("garlic_press", interaction="clean") == ("pbr_garlic_press",)
        assert not ra.variants_for("plant_pot", interaction="nonexistent")
        assert not seen
        assert not ra.variants_for("garlic_press", interaction="clean", max_mass_g=300)
        assert ra.variants_for("garlic_press", interaction="clean", grasp_mm=(45, 46)) == (
            "pbr_garlic_press",
        )
        assert seen == ["pbr_garlic_press"]
    finally:
        info._measurements.cache_clear()
