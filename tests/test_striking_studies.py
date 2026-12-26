"""One active striking tool retains every head and length ID."""

import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.finishes import OAK
from roboassets.stock.striking import BUILDERS, GRIP_MATERIALS, candidate, striking_tool

NAMES = [entry.name for entry in ra.search(family="mallets")]
PACK = Path(__file__).resolve().parents[1] / "studio/public/reviews/striking-studies.zip"


def test_review_pack_manifest():
    with ZipFile(PACK) as archive:
        manifest = json.loads(archive.read("index.json"))
        assert len(archive.namelist()) == len(set(archive.namelist()))
        assert set(archive.namelist()) == set(manifest["sha256"]) | {"index.json"}
        for path, digest in manifest["sha256"].items():
            assert sha256(archive.read(path)).hexdigest() == digest
        rows = manifest["models"]
        assert len(rows) == len(NAMES)
        assert {row["sourcePreset"] for row in rows} == set(NAMES)
        for row in rows:
            model = candidate(row["sourcePreset"])
            assert row["name"] == model.name
            assert striking_tool(**row["parameters"]) == model
            assert row["status"] == "active"
            assert archive.read("previews/" + model.name + ".webp")[8:12] == b"WEBP"
            np.testing.assert_allclose(row["size"], np.ptp(model.bounds, axis=0) * 1000, atol=0.005)
            for key, value in ra.Place("item", model).interaction_points().items():
                np.testing.assert_allclose(row["sites"][key], value * 1000, atol=0.00005)


def test_active_tool_keeps_all_preset_ids():
    assert len(NAMES) == 50
    assert {n.rsplit("_", 1)[0] for n in NAMES} == set(BUILDERS)
    (tool,) = ra.designs(family="mallets", scope="active")
    assert set(tool.preset_ids) == set(NAMES)
    assert set(tool.heads) == set(BUILDERS)
    for name in NAMES:
        model = candidate(name)
        assert model.name == name
        assert ra.simulation_asset(name) == model
        assert ra.catalog_status(name) == "active"
        assert model.movable and model.compound
        assert model.parts[0].mass == ra.load(name).parts[0].mass
        assert model.affordances() == ("grasp", "strike")
        assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
        assert model.bounds[0, 2] == pytest.approx(0)
        assert np.ptp(model.bounds[:, 0]) == pytest.approx(np.ptp(ra.load(name).bounds[:, 0]))


@pytest.mark.parametrize("name", NAMES)
def test_surfaces_and_sites(name):
    trimesh = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    from test_product_meshes import _check_grasps, _connected, _distance

    model = candidate(name)
    with ZipFile(PACK) as archive:
        stem = "mallets/" + model.name
        data = archive.read(stem + ".glb")
        assert ra.ggg.loads(archive.read(stem + ".ggg")) == model

    scene = trimesh.load_scene(io.BytesIO(data), file_type="glb", process=False)
    np.testing.assert_allclose(np.ptp(model.bounds, axis=0), scene.extents[[0, 2, 1]], atol=1e-6)
    assert not _connected(scene, [p.name for p in model.parts if p.visible])
    _check_grasps(scene, model)
    points = ra.Place("tool", model).interaction_points()
    for site in model.sites:
        assert _distance(scene, site.part, points[site.name]) < 1e-5


@pytest.mark.parametrize("name", NAMES)
def test_drop_reset_and_both_strikes(name):
    pytest.importorskip("robophysics")
    model = candidate(name)
    tool = ra.Place("tool", model, (0, 0, 0.005))
    world = ra.make_world([tool], dt=0.002)
    key = world.key("tool.body", "position")
    initial = world.observe()[key].copy()
    state = world.step(steps=250)
    assert world.contacts and 0 < state[key][2] < initial[2]
    assert np.linalg.norm(state[world.key("tool.body", "velocity")]) < 0.01
    world.reset()
    np.testing.assert_allclose(world.observe()[key], initial)
    # Isolate rigid impact from table friction. Accelerate the head towards a
    # 60 g sliding block 10 mm beyond each marked face in turn.
    pin = ra.Asset(
        "pin", (ra.Part("block", (0, 0, 0), (0.014, 0.028, 0.014), OAK, link="body", mass=0.06),)
    )
    tool = ra.Place("tool", model, (0, 0, 0.1))
    for face, sign in (("strike_front", -1), ("strike_back", 1)):
        tip = tool.interaction_points()[face]
        target = ra.Place("target", pin, tip + [0, sign * 0.024, 0])
        world = ra.make_world([tool, target], dt=0.001, gravity=(0, 0, 0))
        speed = world.key("target.body", "velocity")
        force = sign * model.parts[0].mass * 80
        state = world.step({"forces": [[0, force, 0], [0, 0, 0]]}, steps=23)
        assert sign * state[speed][1] > 0.1
        world.reset()
        np.testing.assert_allclose(world.observe()[speed], 0)


@pytest.mark.parametrize("key", BUILDERS)
def test_parameterized_study(key):
    from roboassets.robots.bodywork import casings
    from roboassets.series import RECIPES

    line = RECIPES.lines[key]
    design = "mallets/" + key
    assert candidate(design) == candidate(f"{key}_{line.middle}mm")
    for length in range(line.widths[0], line.widths[-1] + 1):
        model = candidate(design, width_mm=length)
        assert np.ptp(model.bounds[:, 0]) * 1000 == pytest.approx(length)
        assert model.parts[0].mass * 1000 == pytest.approx(line.at(length).grams)
        assert len(model.sites) == 4
        assert "grip" in casings(model.name)
    for bad in (199, 361, 275.5, True):
        with pytest.raises(ValueError):
            candidate(design, width_mm=bad)
    custom = candidate(design, width_mm=273)
    assert custom == candidate(f"{key}_200mm", width_mm=273)
    assert custom == ra.ggg.loads(ra.ggg.dumps(custom, inline=True))


@pytest.mark.parametrize("head", BUILDERS)
def test_grip_is_a_parameter(head):
    original = striking_tool(head=head, width_mm=273)
    for material, stock in GRIP_MATERIALS.items():
        tool = striking_tool(head=head, width_mm=273, grip_material=material)
        assert tool.name == original.name
        assert tool.sites == original.sites
        assert next(p for p in tool.parts if p.name == "grip").finish == stock.finish
        assert ra.ggg.loads(ra.ggg.dumps(tool, inline=True)) == tool
    with pytest.raises(ValueError):
        striking_tool(head=head, grip_material="unknown")
