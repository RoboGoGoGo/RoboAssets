import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.assembler import build

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "dining_room.yaml"


def test_relative_room_roundtrip(tmp_path):
    pytest.importorskip("yaml")
    scene = ra.assembler.build(EXAMPLE, strict=True)
    assert len(scene.objects) == 14
    table = scene.objects["table"]
    cup = scene.objects["cup"]
    np.testing.assert_allclose((table.rotation.T @ (cup.center - table.center))[:2], [-0.5, 0.18])
    assert cup.bounds[0, 2] == pytest.approx(table.bounds[1, 2])
    for name in ["chair_01", "chair_02", "chair_03", "chair_04", "armchair"]:
        obj = scene.objects[name]
        facing = -obj.rotation[:, 1]
        delta = table.center[:2] - obj.center[:2]
        np.testing.assert_allclose(facing[:2], delta / np.linalg.norm(delta), atol=1e-9)
    assert scene.objects["lamp"].bounds[0, 0] - scene.objects["shelves"].bounds[
        1, 0
    ] == pytest.approx(0.28)
    path = scene.export(tmp_path / "resolved.json")
    resolved = build(path, strict=True)
    for name, obj in scene.objects.items():
        np.testing.assert_allclose(resolved.objects[name].bounds, obj.bounds, atol=1e-9)
    with ZipFile(scene.export(tmp_path / "layout.zip")) as z:
        index = json.loads(z.read("index.json"))
        assert len(index["sets"]["room"]) == 14
        assert len([f for f in z.namelist() if f.endswith("spindle_chair.ggg")]) == 1


def test_foreign_key_and_cycle():
    with pytest.raises(ValueError, match="missing"):
        build({"objects": {"cup": {"asset": "camp_cup", "on": "missing"}}})
    with pytest.raises(ValueError, match="a -> b -> a"):
        build({"objects": {"a": {"asset": "book", "on": "b"}, "b": {"asset": "book", "on": "a"}}})
    with pytest.raises(ValueError, match="conflicting"):
        build({"objects": {"a": {"asset": "book", "xy": [1, 2], "center": [0, 0, 0]}}})


def test_relations_rotated_and_fitted():
    scene = build(
        {
            "room": {"dimensions": [4, 4, 3]},
            "objects": {
                "seat": {"asset": "reading_armchair", "against": "left_wall", "gap": 0.1},
                "table": {"asset": "dining_table", "xy": [0.6, 0], "yaw": 40},
                "p": {"asset": "camp_cup", "on": "table", "offset": [0.7, 0.3]},
            },
        },
        strict=True,
    )
    chair = scene.objects["seat"]
    assert chair.bounds[0, 0] == pytest.approx(-1.9)
    np.testing.assert_allclose(-chair.rotation[:, 1], [1, 0, 0], atol=1e-7)
    for obj, place in zip(scene.objects.values(), scene.places, strict=True):
        np.testing.assert_allclose(place.bounds, obj.bounds, atol=1e-9)


def test_disjoint_oriented_boxes_and_overlap():
    p = {"panel": "paint", "size": [2, 0.1, 0.2], "color": "999999", "yaw": 45}
    plan = {"objects": {"one": dict(p, xy=[0, 0]), "two": dict(p, xy=[0, 0.2])}}
    assert not build(plan).validate()
    plan["objects"]["two"]["xy"] = [0, 0.1]
    issues = build(plan).validate()
    assert len(issues) == 1 and issues[0].kind == "intersection"
    assert issues[0].distance_m == pytest.approx(0.1 - 0.1 / np.sqrt(2))
    with pytest.raises(ValueError, match="one, two"):
        build(plan, strict=True)


def test_check_parts_not_whole_bounds():
    scene = build(
        {
            "objects": {
                "table": {"asset": "dining_table", "xy": [0, 0]},
                "cup": {"asset": "camp_cup", "xy": [0, 0]},
                "edge": {"asset": "book", "on": "table", "offset": [0.83, 0]},
            }
        }
    )
    issues = scene.validate()
    assert [(i.kind, i.objects) for i in issues] == [("overhang", ("edge", "table"))]


def test_repeats_and_native_limitations():
    plan = {
        "objects": {
            "block": {
                "asset": "book",
                "size": [0.2, 0.25, 0.03],
                "xy": [0, 0],
                "repeat": {"count": 2, "delta": [0.3, 0], "palette": ["ffffff", "ff0000"]},
            }
        }
    }
    scene = build(plan, strict=True)
    assert list(scene.objects) == ["block_01", "block_02"]
    assert scene.objects["block_02"].center[0] == pytest.approx(0.3)
    with pytest.raises(ValueError, match="resized"):
        _ = scene.places
    with pytest.raises(ValueError, match="No catalog match"):
        ra.assembler.match("television")
    assert ra.assembler.match("dining table") == "dining_table"


def test_glb_physics_poses(tmp_path):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("PIL")
    plan = {
        "objects": {
            "a": {"type": "spindle chair", "xy": [-1, 0], "yaw": 61},
            "b": {"asset": "book", "rotation": [0, 90, 0], "xy": [1, 1], "mass": 0.65},
        }
    }
    scene = build(plan, strict=True)
    mesh = tm.load_scene(scene.export(tmp_path / "room.glb"), process=False)
    spec = scene.physics()
    assert [b["mass_kg"] for b in spec["bodies"]] == pytest.approx([5.2, 0.65])
    for body in spec["bodies"]:
        pose, _ = mesh.graph[body["name"]]
        np.testing.assert_allclose(pose[:3, 3], body["position"], atol=1e-7)
        np.testing.assert_allclose(pose[:3, :3], body["rotation"], atol=1e-7)


def test_strict_validation_and_overhang(tmp_path):
    plan = {
        "objects": {
            "desk": {"asset": "dining_table", "xy": [0, 0]},
            "cloth": {
                "panel": "cloth",
                "size": [1.7, 0.92, 0.01],
                "color": "ffee88",
                "on": "desk",
                "overhang_m": 0.02,
            },
        }
    }
    s = build(plan, strict=True)
    build(s.resolved(), strict=True)
    plan["objects"]["cloth"]["overhang_m"] = 0.005
    with pytest.raises(ValueError, match="overhang"):
        build(plan, strict=True)
    path = tmp_path / "duplicate.json"
    path.write_text('{"objects": {}, "objects": {}}')
    with pytest.raises(ValueError, match="Duplicate plan key"):
        build(path)


def test_missing_surface_and_outside():
    objects = {
        "table": {"asset": "dining_table", "xy": [0, 0]},
        "dish": {"asset": "camp_cup", "on": "table", "surface": "missing"},
    }
    with pytest.raises(ValueError, match="support surface"):
        build({"objects": objects})
    scene = build({"room": {"dimensions": [1, 1, 1]}, "objects": {"table": objects["table"]}})
    assert any(issue.kind == "outside_room" for issue in scene.validate())


def test_furniture_motion_and_attached_cover():
    plan = {
        "objects": {
            "table": {"asset": "dining_table", "mass": 32, "xy": [0.5, 0.5], "yaw": 90},
            "cover": {
                "panel": "cloth",
                "color": "efbcac",
                "size": [0.8, 1.6, 0.01],
                "on": "table",
                "attached_to": "table",
            },
            "book": {"asset": "book", "on": "cover"},
        }
    }
    layout = build(plan, strict=True)
    table, cover, book = layout.physics()["bodies"]
    assert table["role"] == book["role"] == "dynamic"
    assert cover["attached_to"] == "table" and cover["decor"]
    assert len(table["boxes"]) == len(ra.load("dining_table").parts) + 1
    np.testing.assert_allclose(table["boxes"][-1]["center"], [0, 0.388, 0], atol=1e-8)
    np.testing.assert_allclose(table["boxes"][-1]["size"], [1.6, 0.01, 0.8])
    assert "attached_to" not in book
    assert build(layout.resolved()).physics()["bodies"][1]["attached_to"] == "table"
    plan["objects"]["cover"]["attached_to"] = "missing"
    with pytest.raises(ValueError, match="existing root"):
        build(plan)


def test_dining_room_has_native_movable_furniture():
    pytest.importorskip("yaml")
    layout = build(EXAMPLE, strict=True)
    places = {p.name: p for p in layout.places}
    for key, kg in (("armchair", 24), ("table", 32)):
        model = places[key].asset
        assert model.movable and model.compound
        assert sum(p.mass for p in model.parts) == kg
        assert not ra.load(model.name).movable
        assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
