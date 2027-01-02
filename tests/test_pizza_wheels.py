"""Pinned, handheld and mounted pizza wheels share a dimensional reference."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import pizza_wheels as cutters
from roboassets.collection import tool_contact
from roboassets.exchange import _glb
from roboassets.model_info import item_info

STUDIO = Path(__file__).parents[1] / "studio"
# Overall width, length, height, mass, diameter and clear pad span (mm and g).
PRODUCTS = {
    cutters.OXO: (112.3, 239.5, 34, 207, 101.6, 36.14),
    cutters.HAVSTULPAN: (96.52, 222, 20.14, 130, 96, 27.24),
    cutters.UPPFYLLD: (72, 178, 12.7, 48, 72, 25.44),
}
EYES = {
    cutters.OXO: (-3.1, 19.35, 4.69),
    cutters.HAVSTULPAN: (0, 13.5, 3.61),
    cutters.UPPFYLLD: (0, 14.4, 6.12),
}
ORIGINAL = {
    cutters.OXO: (
        "47f64575f6dc546acd13f1efdc7d77fa9d22ee255355d72d2130143a32664d8d",
        "ab37591797abc84122be11281d9ff061901754c9d176c59b4813e44fc09bcefb",
    ),
    cutters.HAVSTULPAN: (
        "786ef3baf8196d02bd5ff65de1ad21d7d8440b3587f5eae34d9f4730e6bfe94e",
        "f1c018f728abc027f8fc56943196ecc1ff326bb05a3daea4642413185f9d1c66",
    ),
    cutters.UPPFYLLD: (
        "41b4dc9d29ee62db37cfa77af8543395806ab7f0f48f4b16b8f3c1cfbe961fbb",
        "2786098e9e1a14b7eeb790a9028ff887f4de53a53873bd7870596acaed55a1f0",
    ),
}


@pytest.mark.parametrize("key", PRODUCTS)
def test_dimensions_grip_and_selection(key):
    width, length, height, mass, diameter, grasp = PRODUCTS[key]
    free = ra.load_variant("pizza_wheel", key, fidelity="L1")
    assert free.movable and free.compound
    assert set(ra.variants_for("pizza_wheel", interaction="roll")) == PRODUCTS.keys()
    assert ra.variants_for("pizza_wheel", grasp_mm=(grasp - 0.1, grasp + 0.1)) == (key,)
    info = ra.model_info("pizza_wheel", variant=key)
    assert info["size_mm"] == pytest.approx([width, length, height], abs=0.01)
    assert info["mass_g"] == mass
    assert info["blade"]["diameter_mm"] == diameter
    assert info["eye_mm"] == pytest.approx(2 * EYES[key][2])
    assert info["mechanism"]["pivot_mm"] == info["blade"]["center_mm"]
    grip = ra.ParallelGrip().bind(free)
    assert grip.span * 1000 == pytest.approx(grasp)
    assert grip.cycle()[280].height == pytest.approx(0.08, abs=0.0001)
    rig = ra.load_variant("pizza_wheel", key, fidelity="L2")
    assert not rig.movable and rig.behavior == "rolling_wheel"
    assert _glb(rig) == _glb(free) == _glb(ra.load(key))
    assert ra.ggg.loads(ra.ggg.dumps(rig, inline=True)) == rig
    assert ra.Place("cut", rig).interaction_points()["rim"] == pytest.approx(
        np.array(rig.joints[0].pivot) + [0, diameter / 2000, 0]
    )
    larger = item_info(ra.customize(free, scale=1.2))
    assert larger["blade"]["diameter_mm"] == pytest.approx(1.2 * diameter)
    assert "mechanism" not in larger and "roll" not in larger["interactions"]


@pytest.mark.parametrize("key", PRODUCTS)
@pytest.mark.parametrize("level", [0, 1])
def test_previous_recipe_is_still_loadable(key, level):
    doc = json.loads(ra.ggg.to_text(ra.ggg.recipe(design=key, fidelity=f"L{level}")))
    doc["sha256"] = ORIGINAL[key][level]
    old = ra.ggg.loads(json.dumps(doc))
    assert ra.ggg._digest(old).hex() == doc["sha256"]
    assert tool_contact.scale(old) is None
    assert "rim" not in ra.Place("old", old).interaction_points()
    doc["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="checksum"):
        ra.ggg.loads(json.dumps(doc))


@pytest.mark.parametrize("key", PRODUCTS)
def test_axle_hole_and_exposed_grip_surfaces(key):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("rtree")
    pytest.importorskip("fcl")
    rig = cutters.rolling_rig(key)
    (joint,) = rig.joints
    geometry = tool_contact.shells(rig)
    fixed = tm.collision.CollisionManager()
    moving = tm.collision.CollisionManager()
    meshes = []
    x, y, r = EYES[key]
    center = (np.array([x, y, 0]) - cutters.recipe(key).root) / 1000
    peg = tm.creation.cylinder(radius=(r - 0.25) / 1000, height=0.06, sections=72)
    peg.apply_translation(center)
    for p in rig.parts:
        if p.visible:
            vertices, faces, *_ = geometry[p.name]
            surface = tm.Trimesh(vertices + p.center, faces, process=False)
            assert surface.is_volume
            meshes.append(surface)
            if p.link == joint.name:
                moving.add_object(p.name, surface)
                rotor = p.name
            else:
                fixed.add_object(p.name, surface)
        elif p.link == "fixed":
            delta = np.maximum(np.abs(p.center[:2] - center[:2]) - p.half[:2], 0)
            assert np.linalg.norm(delta) * 1000 >= r - 1e-6
    gaps = []
    for angle in np.linspace(0, joint.travel, 49):
        moving.set_transform(rotor, joint.transform(angle))
        gaps.append(fixed.min_distance_other(moving))
    assert min(gaps) * 1000 == pytest.approx(0.16, abs=0.002)
    mesh = tm.Trimesh(*tool_contact.contact_mesh(key), process=False)
    assert mesh.is_volume
    assert all(part.is_convex for part in mesh.split(only_watertight=False))
    fixed.add_object("contacts", mesh)
    assert fixed.min_distance_single(peg) > 0.00015
    pair = [
        point for name, point in ra.Place("c", rig).interaction_points().items() if name != "rim"
    ]
    # A site inside a second part can have zero distance from its own mesh.
    # The first surface hit from outside must be the declared grasp point.
    for body in (tm.util.concatenate(meshes), mesh):
        for pt, side in zip(pair, (-1, 1), strict=True):
            hits = body.ray.intersects_location([pt + [side, 0, 0]], [[-side, 0, 0]])[0]
            assert np.max(side * hits[:, 0]) == pytest.approx(side * pt[0], abs=1e-7)


@pytest.mark.parametrize("key", PRODUCTS)
def test_native_rim_and_two_turn_limits(key):
    pytest.importorskip("robophysics")
    rig = cutters.rolling_rig(key)
    (j,) = rig.joints
    with pytest.raises(ValueError, match="axle"):
        replace(rig, joints=[replace(j, axis=(0, 1, 0))])
    world = ra.make_world([ra.Place("tool", rig, (0.1, 0.1, 0.2), yaw=0.47)])
    q = world.key("tool.wheel", "q")
    effort = world.key("tool.wheel", "effort")
    assert world.step({}, steps=5)[q] == 0
    assert 0 < world.step({effort: 0.005}, steps=3)[q] < 0.1
    assert world.step({effort: 0.005}, steps=180)[q] == pytest.approx(4 * np.pi)
    assert world.step({effort: -0.005}, steps=180)[q] == 0
    world.step({effort: 0.01}, steps=15)
    world.reset()
    assert world.observe()[q] == 0
    free = ra.Place("tool", ra.simulation_asset(key), (0, 0, 0.005), yaw=0.54)
    rest = ra.make_world([free])
    points = free.interaction_points(rest)
    rest.step({}, steps=110)
    for name, pt in free.interaction_points(rest).items():
        np.testing.assert_allclose(pt - points[name], [0, 0, -0.005], atol=0.0005)


@pytest.mark.parametrize("key", PRODUCTS)
def test_recorded_roll_and_lifted_control(key):
    raw = (STUDIO / "public/tools" / (key + ".ggg")).read_bytes()
    data = json.loads((STUDIO / "data/wheel-tests.json").read_bytes())[key]
    assert hashlib.sha256(raw).hexdigest() == data["sha256"]
    assert ra.ggg.loads(raw) == ra.load(key, fidelity="L2")
    expected = np.array(data["samples"])
    assert expected.shape == (191, 5)
    assert 2 * np.pi < expected[-1, 2] < 4 * np.pi
    assert 0.00025 < expected[-1, 3:].min() <= expected[-1, 3:].max() < 0.003
    assert data["contacts"] == ["board", "far", "near"]
    assert max(np.abs(expected[:, 0] - data["radius"] * expected[:, 2])) < 0.00025
    pytest.importorskip("mujoco")
    from examples import guide_wheel

    for lift in (0.0, 0.022):
        result = guide_wheel.simulate(key, lift=lift)
        assert result["guideErrorMm"] < 0.2
        assert result["overlapMm"] < 0.05
        samples = np.array(result["samples"])
        if lift:
            assert not result["contacts"]
            assert samples[-1, 0] == pytest.approx(data["stroke"], abs=1e-5)
            assert not samples[:, 2:].any()
        else:
            assert result["contacts"] == data["contacts"]
            assert result["slipMm"] < 0.25
            np.testing.assert_allclose(samples, expected, atol=0.00015)


@pytest.mark.parametrize("kind", ("xml", "sdf", "urdf", "usda"))
def test_fixed_handle_exchange(tmp_path, kind):
    if kind == "usda":
        pytest.importorskip("pxr")
    rig = cutters.rolling_rig(cutters.HAVSTULPAN)
    path = tmp_path / f"cutter.{kind}"
    ra.export(rig, path)
    assert ra.import_asset(path) == rig
    if kind == "xml":
        body = ET.parse(path).find(".//body[@name='wheel']")
        assert body.find("geom[@group='3']").get("type") == "cylinder"
        inertia = np.fromstring(body.find("inertial").get("fullinertia"), sep=" ")
        assert inertia[2] == pytest.approx(rig.parts[-1].mass * 0.048**2 / 2)
