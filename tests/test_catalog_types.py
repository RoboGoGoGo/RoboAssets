"""Type discovery, physical filtering and stable selection pools."""

import json
from collections import defaultdict
from importlib import import_module
from importlib.resources import files

import pytest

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


def test_size_and_action_filters_do_not_build_meshes(monkeypatch):
    info = import_module("roboassets.model_info")
    selection = import_module("roboassets.selection")

    def unexpected(*args, **kwargs):
        pytest.fail("Filtering the library should not instantiate any geometry")

    monkeypatch.setattr(info, "load", unexpected)
    monkeypatch.setattr(info, "model_info", unexpected)
    selection._measurements.cache_clear()
    assert ra.variants_for("garlic_press", interaction="clean") == ("pbr_garlic_press",)
    assert not ra.variants_for("plant_pot", interaction="nonexistent")
    assert selection._measurements.cache_info().misses == 0

    assert not ra.variants_for("garlic_press", interaction="clean", max_mass_g=300)
    assert ra.variants_for("garlic_press", interaction="clean", grasp_mm=(45, 46)) == (
        "pbr_garlic_press",
    )
    assert not ra.search(object_type="garlic_press", interaction="clean", max_mass_g=300)
    limits = {
        "scope": "active",
        "max_size_mm": (300, 300, 300),
        "max_mass_g": 500,
        "grasp_mm": (0, 85),
    }
    entries = ra.search(**limits)
    assert all(e.motion == "free" for e in entries)
    kinds = ra.list_object_types(**limits)
    assert set(kinds) == {e.object_type for e in entries}
    assert len(kinds) > 400 and len(entries) > 2500
    assert selection._measurements.cache_info().misses == 1


def test_stock_limits_preserve_actual_size_and_exclude_missing_pairs():
    info = ra.model_info("pbr_garlic_press")
    span = info["grip_width_mm"]
    filters = {
        "object_type": "garlic press",
        "max_size_mm": info["size_mm"],
        "grasp_mm": (span, span),
        "max_mass_g": info["mass_g"],
    }
    assert [e.name for e in ra.search(**filters)] == ["pbr_garlic_press"]
    x, y, z = info["size_mm"]
    assert not ra.search(**{**filters, "max_size_mm": (x, y - 0.01, z)})
    assert not ra.search(**{**filters, "max_size_mm": (y, x, z)})
    assert not ra.search(**{**filters, "grasp_mm": (0, span - 0.001)})
    assert not ra.search(**{**filters, "max_mass_g": info["mass_g"] - 0.01})
    assert not ra.search(motion="articulated", max_mass_g=1e9)
    assert not ra.search(source="lightwheel", grasp_mm=(0, 1000))
    assert all(
        "scan" not in ra.model_info(e.name) for e in ra.search(object_type="mug", grasp_mm=(0, 250))
    )
    assert ra.variants_for("tomato", grasp_mm=(0, 45))


@pytest.mark.parametrize(
    "filters",
    [
        {"grasp_mm": (85, 10)},
        {"grasp_mm": (0, float("nan"))},
        {"max_mass_g": True},
        {"max_mass_g": float("inf")},
        {"max_size_mm": (30, 20)},
        {"max_size_mm": (1, -1, 2)},
    ],
)
def test_bad_physical_limits_are_checked_even_when_no_type_matches(filters):
    with pytest.raises(ValueError):
        ra.search(object_type="nonexistent", **filters)


def test_cli_stock_limits(monkeypatch, capsys):
    from roboassets.__main__ import main

    argv = [
        "roboassets",
        "list",
        "--object-type",
        "pizza wheel",
        "--max-size-mm",
        "72",
        "178",
        "12.7",
        "--grasp-mm",
        "25.44",
        "28",
        "--max-mass-g",
        "48",
    ]
    monkeypatch.setattr("sys.argv", argv)
    main()
    assert [line.split("\t")[0] for line in capsys.readouterr().out.splitlines()] == [
        "ikea_20578260"
    ]
    monkeypatch.setattr("sys.argv", [*argv[:-1], "nan"])
    with pytest.raises(SystemExit, match="2"):
        main()
    assert "finite non-negative" in capsys.readouterr().err


def test_fit_index_has_exactly_the_native_models():
    from roboassets.selection import _measurements

    table = _measurements()
    entries = ra.search()
    assert table.keys() == {e.name for e in entries}
    assert all((table[e.name][3] is not None) == (e.motion == "free") for e in entries)
    # A plate without grip sites, a contoured handle, a configured width,
    # an articulated appliance, a scan and a specimen have different metadata.
    for name in (
        "plate",
        "pizza_wheel",
        "rubber_mallet_280mm",
        "microwave",
        "tomato",
        "prop_lemon",
    ):
        info = ra.model_info(name)
        assert table[name] == [
            *info["size_mm"],
            info["mass_g"] if info["movable"] else None,
            info.get("grip_width_mm"),
        ]
