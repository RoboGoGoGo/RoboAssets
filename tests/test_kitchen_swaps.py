"""An inventory choice pins a full placement, independently of other household choices."""

import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.kitchen_design import ORDER, SIZES, contents, slots
from roboassets.kitchen_plans import PLANS

TOWNHOUSE = {
    "seed": 706812,
    "template": "townhouse_bar",
    "size": "standard",
    "stock": "breakfast",
    "density": "tidy",
    "household": 87,
    "placement": 19,
}


def test_change_one_ingredient_then_pin_the_specimen():
    recipe = ra.kitchen_recipe(**TOWNHOUSE, produce=True)
    options = ra.kitchen_options(**recipe)
    assert options["apple"]["installed"] == "conference_pear"
    assert options["apple"]["support"] == ["refrigerator_panel_ready", "floor_partition"]
    assert options["soup_tin"]["support"] == ["wall_cabinet_3", "shelf_1"]
    assert options["tomato"]["support"] == ["cutting_board", "slab"]
    assert options["tomato"]["specimen"] == recipe["produce"]["tomato"]
    assert options["tomato"]["choices"] == []
    keys = {row["key"] for row in options["tomato"]["specimens"]}
    assert len(keys) == 11 and "roma" in keys and "beefsteak" not in keys
    assert all(row["source"] == "estimated" for row in options["tomato"]["specimens"])
    assert "plum" in {q["model"] for q in options["apple"]["choices"]}
    before = ra.kitchen(**recipe)
    swaps = {"apple": "plum"}
    with pytest.raises(ValueError, match="does not fit"):
        ra.kitchen_recipe(**recipe, swaps=swaps)
    recipe["produce"]["apple"] = "ruby_plum"
    after = ra.kitchen(**recipe, swaps=swaps)
    swaps.clear()
    changed = [a for a, b in zip(after.places, before.places, strict=True) if a != b]
    assert len(changed) == 1
    assert changed[0].name == "apple" and changed[0].asset.name == "plum"
    assert changed[0].asset.specimen == "ruby_plum"
    saved = json.loads(json.dumps(after.recipe()))
    assert saved["swaps"] == {"apple": "plum"}
    row = ra.kitchen_options(**saved)["apple"]
    assert row["installed"] == "plum"
    assert row["specimen"] == "ruby_plum"
    assert {v["food"] for v in row["specimens"]} == {"plum"}
    assert row["origin_m"] == list(changed[0].center)
    assert row["yaw_rad"] == changed[0].yaw
    picked = next(m for m in row["choices"] if m["model"] == "plum")
    assert picked["origin_m"] == row["origin_m"]
    assert picked["yaw_rad"] == row["yaw_rad"]
    assert ra.kitchen(**saved) == after


def test_carry_the_whole_authored_transform():
    # A pie server placed in the same envelope as a spatula may face the other way.
    template, index = ORDER[2]
    slot = next(
        s
        for s in slots(template, index)
        if s.swappable and any(q.yaw != s.choices[0].yaw for q in s.choices)
    )
    candidate = next(p for p in slot.choices if p.yaw != slot.choices[0].yaw)
    changes = {candidate.name: candidate.asset.name}
    for household in (0, 1, 19, 255):
        places = contents(template, index, household, "cluttered", changes)
        assert next(q for q in places if q.name == candidate.name) == candidate


def test_only_available_independent_placements():
    options = ra.kitchen_options(**TOWNHOUSE)
    assert "station_tool_0" not in options
    assert any(s["carrier"] for s in options.values())
    for swaps in (
        False,
        [],
        {"apple": "pbr_cast_iron_skillet"},
        {"nonexistent": "pear"},
        {"station_tool_0": "apple"},
        {"apple": ["plum"]},
    ):
        with pytest.raises(ValueError):
            ra.kitchen_recipe(**TOWNHOUSE, swaps=swaps)
    empty = next(
        key
        for key in options
        if key not in ra.kitchen_options(**{**TOWNHOUSE, "density": "sparse"})
    )
    with pytest.raises(ValueError, match="empty"):
        ra.kitchen_recipe(
            **{**TOWNHOUSE, "density": "sparse"}, swaps={empty: options[empty]["installed"]}
        )
    assert ra.kitchen_recipe(**TOWNHOUSE, swaps={}) == ra.kitchen(**TOWNHOUSE).recipe()
    assert "swaps" not in ra.kitchen_recipe(3)


def test_catalog_and_every_plan_agree():
    from examples.export_kitchen_items import DESTINATION, kitchen_items

    released = json.loads(DESTINATION.read_bytes())
    assert released == kitchen_items()
    assert len(released) == 379
    for key, item in released.items():
        assert key == item["model"] and min(item["size_mm"]) > 0 and item["mass_g"] > 0
        assert item["movable"]
        expected = "product_spec" if key == "pbr_cast_iron_skillet" else "estimated"
        assert item["mass_source"] == expected
        assert item["size_source"] == "model_bounds"
    assert sum("grip_width_mm" in item for item in released.values()) == 246
    assert released["dinner_fork"]["grip_width_mm"] == 6.96
    assert released["butter_spreader"]["grip_width_mm"] == 5.96
    from roboassets.kitchen_stock import supports

    for template, index in ORDER:
        inventory = slots(template, index)
        surfaces = supports(inventory)
        installed = {s.choices[0].name: s.choices[0] for s in inventory}
        chosen = {}
        for s in inventory:
            if not s.swappable:
                continue
            name = s.choices[0].name
            assert name not in {PLANS[template].appliance, "station_tool_0", "station_tool_1"}
            assert all(p.name == name and p.asset.name in released for p in s.choices)
            owner, key = surfaces[name]
            unit = installed[owner]
            part = next(b for b in unit.asset.parts if b.name == key)
            if s.carrier:
                assert (owner, part.link) == s.carrier
            for item in s.choices:
                x, y, z = unit.root[:3, :3].T @ (item.center - unit.root[:3, 3]) - part.center
                assert abs(x) < part.half[0] and abs(y) < part.half[1]
                assert abs(z - part.half[2]) < 1e-5
            assert len({p.asset.name for p in s.choices}) == len(s.choices)
            chosen[name] = s.choices[-1]
        places = contents(
            template, index, 43, "cluttered", {k: p.asset.name for k, p in chosen.items()}
        )
        assert [p for p in places if p.name in chosen] == list(chosen.values())


def test_saved_cookware_and_utensils_still_load_without_sampling_block_models():
    recipe = ra.kitchen_recipe(**{**TOWNHOUSE, "density": "cluttered"})
    choices = ra.kitchen_options(**recipe)
    pan = next(
        k
        for k, s in choices.items()
        if any(q["model"] == "pbr_klippfisk_saucepan" for q in s["choices"])
    )
    tool = next(
        k
        for k, s in choices.items()
        if s["carrier"] and any(q["model"] == "pbr_serving_tongs" for q in s["choices"])
    )
    old = {pan: "saucepan", tool: "slotted_spatula"}
    for k, model in old.items():
        assert model not in {q["model"] for q in choices[k]["choices"]}
    for household in range(12):
        actual = contents(recipe["template"], SIZES.index(recipe["size"]), household, "cluttered")
        assert not {p.asset.name for p in actual}.intersection(old.values())
    saved = ra.kitchen_recipe(**recipe, swaps=old)
    for k, model in old.items():
        row = ra.kitchen_options(**saved)[k]
        assert row["installed"] == model == row["choices"][-1]["model"]
        assert row["carrier"] == choices[k]["carrier"]
    assert ra.kitchen(**saved).recipe() == saved
    with pytest.raises(ValueError, match="independent"):
        ra.kitchen_recipe(**recipe, swaps={tool: "saucepan"})


def test_cli_exports_exact_stock_and_rejects_duplicate_slots(tmp_path, monkeypatch):
    import sys

    from examples.generate_kitchens import main

    path = tmp_path / "one"
    command = ["generate_kitchens", str(path)]
    for key, value in TOWNHOUSE.items():
        command += [f"--{key}", str(value)]
    command += ["--swap", "apple=plum", "--swap", "soup_tin=lentil_soup_tin", "--produce"]
    monkeypatch.setattr(sys, "argv", command)
    main()
    result = json.loads((path / "recipes.jsonl").read_text())
    wanted = {"apple": "plum", "soup_tin": "lentil_soup_tin"}
    assert result == ra.kitchen_recipe(**TOWNHOUSE, swaps=wanted, produce=True)
    assert result["produce"]["apple"] == "ruby_plum"
    monkeypatch.setattr(sys, "argv", [*command, "--swap", "apple=apple"])
    with pytest.raises(SystemExit) as err:
        main()
    assert err.value.code == 2


def test_support_depends_on_stock_and_placement():
    recipe = {**TOWNHOUSE, "stock": "produce", "placement": 0}
    options = ra.kitchen_options(**recipe)
    assert options["tomato"]["support"][1] == "cap"
    assert options["wash_sink_0"]["support"] == ["sink", "basin"]
    assert options["wash_sink_0"]["specimen"] is None
    assert options["wash_sink_0"]["specimens"]
    assert "produce" not in ra.kitchen_recipe(**recipe)


def test_kitchen_grip_points_touch_the_released_mesh():
    tm = pytest.importorskip("trimesh")
    studio = Path(__file__).parents[1] / "studio"
    items = json.loads((studio / "data/kitchen-items.json").read_bytes())
    paired = {k: v for k, v in items.items() if "grip_points_mm" in v}
    checked = set()
    with ZipFile(studio / "public/kitchens.zip") as archive:
        for key, record in json.loads(archive.read("index.json"))["models"].items():
            name = record["name"]
            if name not in paired:
                continue
            points = np.asarray(paired[name]["grip_points_mm"])
            raw = archive.read(key + ".glb")
            mesh = tm.load_scene(
                BytesIO(raw), file_type="glb", process=False, skip_materials=True
            ).to_mesh()
            # GLBs use Y up and metres. Grip metadata uses Z up and mm.
            mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
            mesh.update_faces(mesh.nondegenerate_faces(height=1e-6))
            _, distances, _ = tm.proximity.closest_point_naive(mesh, points)
            tolerance = 0.01 if paired[name]["object_type"] == "mug" else 1
            assert max(distances) <= tolerance, (name, distances)
            checked.add(name)
    assert checked == set(paired)
