"""Delivery checks against the archive served by Studio."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import ACCESS200, HOME200, MOTION200, OBJECTS200, SPACES200, STUDIO200
from roboassets.kitchen_knives import KNIVES

PACK = Path(__file__).parents[1] / "docs" / f"studio200-{version('roboassets')}.zip"
IDS = (*KNIVES, *STUDIO200)
HOME_PACK = PACK.with_name(f"home200-{version('roboassets')}.zip")
SPACES_PACK = PACK.with_name(f"spaces200-{version('roboassets')}.zip")
OBJECTS_PACK = PACK.with_name(f"objects200-{version('roboassets')}.zip")
MOTION_PACK = PACK.with_name(f"motion200-{version('roboassets')}.zip")
ACCESS_PACK = PACK.with_name(f"access200-{version('roboassets')}.zip")
PACKS = {
    ACCESS_PACK: tuple(ACCESS200),
    PACK: IDS,
    HOME_PACK: tuple(HOME200),
    SPACES_PACK: tuple(SPACES200),
    OBJECTS_PACK: tuple(OBJECTS200),
    MOTION_PACK: tuple(MOTION200),
}


@pytest.mark.parametrize("pack", PACKS)
def test_archive(pack):
    ids = PACKS[pack]
    assert len(set().union(*PACKS.values())) == 1200
    with ZipFile(pack) as archive:
        assert archive.testzip() is None
        inventory = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode())))
        index = json.loads(archive.read("index.json"))["models"]
        assert tuple(r["id"] for r in inventory) == tuple(e["name"] for e in index) == ids
        assert len(set(ids)) == len(ids) == 200
        assert sorted(Counter(r["category"] for r in inventory).values()) == [25] * 8
        files = archive.namelist()
        assert len(files) == len(set(files))
        for suffix in (".glb", ".ggg", ".webp"):
            assert sum(f.endswith(suffix) for f in files) == 200
        unique = set()
        for number, row in enumerate(inventory, 1):
            name = row["id"]
            assert int(row["number"]) == number
            model = ra.load(name)
            if pack in (MOTION_PACK, ACCESS_PACK):
                # The GLB is at rest. Clients need the correct node groups
                # and native transforms to move the same links as GGG.
                assert index[number - 1]["joints"] == [
                    {
                        "name": joint.name,
                        "axis": list(joint.axis),
                        "pivot": None if joint.pivot is None else list(joint.pivot),
                        "travel": joint.travel,
                        "members": [
                            p.name for p in model.parts if p.visible and p.link == joint.name
                        ],
                    }
                    for joint in model.joints
                ], name
            assert row["source"] == model.product.source
            assert row["product"] == model.product.name
            assert ra.ggg.loads(archive.read(row["ggg"])) == model
            assert archive.read(row["preview"])[8:12] == b"WEBP"
            data = archive.read(row["glb"])
            assert data[:4] == b"glTF" and len(data) == int.from_bytes(data[8:12], "little")
            unique.add(sha256(data).digest())
            content = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
            assert {node["name"] for node in content["nodes"] if "mesh" in node} == {
                p.name for p in model.parts if p.visible
            }
            assert all("bufferView" in image for image in content["images"])
            assert any(
                "normalTexture" in mat
                and "baseColorTexture" in mat["pbrMetallicRoughness"]
                and "metallicRoughnessTexture" in mat["pbrMetallicRoughness"]
                for mat in content["materials"]
            )
        assert len(unique) == 200


@pytest.mark.parametrize("pack", [HOME_PACK, SPACES_PACK, OBJECTS_PACK, MOTION_PACK, ACCESS_PACK])
def test_product_references(pack):
    catalog = (PACK.parent / "catalog.md").read_text()
    sources = set()
    for name in PACKS[pack]:
        product = ra.product(name)
        assert product.source.startswith("https://")
        assert product.source not in sources
        sources.add(product.source)
        assert f"[{product.name}]({product.source})" in catalog
        assert name in {entry.name for entry in ra.search(product.name)}
        assert name in {entry.default_id for entry in ra.designs(product.name)}
    with ZipFile(pack) as archive:
        assert (
            archive.read("inventory.csv").decode().splitlines()
            == (pack.parent / (pack.name.split("-")[0] + ".csv")).read_text().splitlines()
        )


@pytest.mark.parametrize("pack", PACKS)
def test_exported_surfaces(pack):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("PIL")
    shapes = {}
    with ZipFile(pack) as archive:
        for row in json.loads(archive.read("index.json"))["models"]:
            name = row["name"]
            raw = archive.read(f"{row['family']}/{name}.glb")
            scene = tm.load_scene(io.BytesIO(raw), file_type="glb", process=False)
            model = ra.load(name)
            if pack != PACK:
                # Compare positions without material, scale, order or UV seam duplicates.
                vertices = scene.to_geometry().vertices
                normalized = (vertices - vertices.min(axis=0)) / np.ptp(vertices, axis=0)
                points = np.unique(np.rint(normalized * 10000).astype("i4"), axis=0)
                digest = sha256(points.tobytes()).digest()
                assert digest not in shapes, (name, shapes.get(digest))
                shapes[digest] = name
            expected = model.bounds[:, [0, 2, 1]].copy()
            expected[:, 2] = -expected[::-1, 2]
            np.testing.assert_allclose(scene.bounds, expected, atol=2e-7, err_msg=name)
            for mesh in scene.geometry.values():
                assert np.isfinite(mesh.vertex_normals).all(), name
                mesh.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=8)
                assert mesh.is_volume and mesh.area_faces.min() > 0, name


@pytest.mark.parametrize("name", (*IDS, *HOME200, *SPACES200, *OBJECTS200))
def test_contact_and_reset(name):
    pytest.importorskip("robophysics")
    model = ra.simulation_asset(name)
    assert model.fidelity == "L1"
    obj = ra.Place("sample", model, (0, 0, 0.01))
    start = obj.interaction_points()
    expected = {"left_side", "right_side"}
    if name == "pbr_swivel_peeler":
        expected.update({"edge", "eyer"})
    if name == "pbr_garlic_press":
        expected.update({"arm", "plate", "cleaner", "outlet"})
    if name in {"pbr_serving_tongs", "pbr_tillampad_grill_tongs"}:
        expected.update({"left_jaw", "right_jaw"})
        expected.add("eye" if name == "pbr_serving_tongs" else "collar")
    if name == "pbr_koncis_cheese_plane":
        expected.add("blade")
    if name == "pbr_havstulpan_pizza_cutter":
        expected.add("rim")
    if name in {"pbr_balloon_whisk", "pbr_koncis_whisk"}:
        expected.add("crown")
    if name == "pbr_vardagen_dough_whisk":
        expected.add("hoop")
    assert set(start) == expected
    world = ra.make_world([obj])
    world.step(steps=150)
    after = obj.interaction_points(world)
    world.reset()
    for key, point in start.items():
        assert np.isfinite(after[key]).all()
        np.testing.assert_allclose(point, obj.interaction_points(world)[key], atol=1e-9)


def test_exported_openings():
    """Count actual tunnels after welding UV and normal seams on each closed part."""
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("PIL")
    expected = {
        "pbr_garlic_press": ("sculpt_4", [44]),
        "pbr_colander": ("strainer", [360]),
        "pbr_bagel": ("sculpt", [1]),
        "pbr_baseball_cap": ("sculpt", [1, 0]),
        "pbr_smartwatch": ("drilled", [8]),
        "pbr_spur_gear": ("sculpt", [1]),
        "pbr_shaft_collar": ("sculpt", [0]),
        "pbr_door_hinge": ("drilled", [3, 3]),
        "pbr_swivel_caster": ("drilled", [4]),
        "pbr_pipe_elbow": ("elbow", [1]),
        "pbr_combination_wrench": ("box_end", [1]),
        "pbr_folded_towel": ("towel", [0]),
    }
    with ZipFile(PACK) as archive:
        for name, (kind, counts) in expected.items():
            raw = archive.read(f"{STUDIO200[name][0]}/{name}.glb")
            scene = tm.load_scene(io.BytesIO(raw), file_type="glb", process=False)
            openings = []
            for label, mesh in scene.geometry.items():
                if label != kind and not label.startswith(kind + "_"):
                    continue
                mesh.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=8)
                assert mesh.is_volume and mesh.body_count == 1
                openings.append((2 - mesh.euler_number) // 2)
            assert openings == counts, name
            if name == "pbr_combination_wrench":
                # Keep the handle and its trim outside the cutout on the ring end.
                parts = [p for p in ra.load(name).parts if p.visible]
                ring = next(p for p in parts if p.name.startswith("box_end_"))
                for part in parts:
                    if part is not ring:
                        assert part.center[1] - part.half[1] > ring.center[1] + 0.010


def test_transmission_and_ink():
    with ZipFile(PACK) as archive:
        for name in (
            "french_press",
            "measuring_jug",
            "glass_coffee_table",
            "scented_candle",
            "sunglasses",
            "camera_flash",
            "laser_printer",
        ):
            asset = "pbr_" + name
            raw = archive.read(f"{STUDIO200[asset][0]}/{asset}.glb")
            data = json.loads(raw[20 : 20 + int.from_bytes(raw[12:16], "little")])
            key = "KHR_materials_transmission"
            has_glass = name not in ("camera_flash", "laser_printer")
            assert (key in data.get("extensionsUsed", [])) == has_glass
            transmitting = [m for m in data["materials"] if key in m.get("extensions", {})]
            assert bool(transmitting) == has_glass
            for material in transmitting:
                assert material["name"] in ("smoke", "glass")
                assert material["pbrMetallicRoughness"].get("metallicFactor", 1) == 0
                assert material["extensions"][key]["transmissionFactor"] >= 0.75
            if name == "measuring_jug":
                ink = next(m for m in data["materials"] if m["name"] == "graduations")
                assert ink["alphaMode"] == "MASK"


@pytest.mark.parametrize(
    "name",
    [
        "pbr_banana",
        "pbr_tennis_ball",
        "pbr_spring_washer",
        "pbr_compression_spring",
        "pbr_folded_towel",
    ],
)
def test_continuous_surfaces_keep_compound_contact(name):
    from roboassets.collection.contact import contact_parts

    model = ra.simulation_asset(name)
    (surface,) = [p for p in model.parts if p.visible]
    pieces = contact_parts(name, surface)
    assert len(pieces) > 1
    lo = np.array([p.center - p.half for p in pieces])
    hi = np.array([p.center + p.half for p in pieces])
    np.testing.assert_allclose([lo.min(axis=0), hi.max(axis=0)], model.bounds, atol=1e-9)
    if name in ("pbr_spring_washer", "pbr_compression_spring"):
        assert not np.any(np.all((lo[:, :2] < 0) & (hi[:, :2] > 0), axis=1))
