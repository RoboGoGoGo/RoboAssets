"""Both cheese planes must pass a physical strip through the actual opening."""

import json
from pathlib import Path

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import cheese_planes as planes
from roboassets.collection.cheese_planes import FRANMARA, KONCIS, PLANES
from roboassets.collection.tool_contact import contact_mesh, scale, shells

REPLAYS = Path(__file__).resolve().parents[1] / "studio/data/slide-tests.json"


def test_only_the_selected_drawer_tool_changes():
    slot = "drawers_2__drawer_2_bottom__125_m80"
    base = ra.kitchen_recipe(seed=334964, density="busy")
    assert ra.kitchen_variants(base)[slot] == tuple(PLANES)
    assert ra.kitchen_variants(base, grasp_mm=(0, 17))[slot] == (FRANMARA,)
    rooms = []
    for seed, expected in enumerate((KONCIS, FRANMARA)):
        recipe = ra.sample_variants(base, seed=seed, slots=slot)
        assert recipe == {**base, "swaps": {slot: expected}}
        room = ra.kitchen(**recipe)
        assert ra.kitchen(**json.loads(json.dumps(room.recipe()))) == room
        rooms.append(room.places)
    changes = [(a, b) for a, b in zip(*rooms, strict=True) if a != b]
    [(first, second)] = changes
    assert first.name == second.name == slot
    assert first.center == second.center and first.yaw == second.yaw


def test_fit_by_slot_handle_and_mass():
    assert ra.variants_for("cheese_plane") == (FRANMARA, KONCIS)
    assert ra.variants_for("cheese_plane", grasp_mm=(0, 18)) == (FRANMARA,)
    assert ra.variants_for("cheese_plane", max_mass_g=60) == (KONCIS,)
    assert ra.variants_for("cheese_plane", max_size_mm=(80, 220, 21)) == (FRANMARA,)
    assert ra.variants_for("cheese_plane", max_size_mm=(77, 230, 32)) == (KONCIS,)
    assert ra.variants_for("cheese_plane", grasp_mm=(0, 14)) == ()
    a = ra.reference(FRANMARA)
    q = ra.Place("plane", a).interaction_points()
    np.testing.assert_allclose(q["grip"], (q["left_side"] + q["right_side"]) / 2)
    np.testing.assert_allclose(q["blade"], [0, 0.0517, 0], atol=1e-10)


@pytest.mark.parametrize("name", PLANES)
def test_open_sheet_solid_grip_and_measured_edge(name):
    tm = pytest.importorskip("trimesh")
    d = PLANES[name]
    model = ra.load_variant("cheese_plane", name, fidelity="L1")
    assert model == ra.simulation_asset(name)
    assert model.compound and scale(model) == 1
    assert scale(ra.customize(model, scale=1.3)) == pytest.approx(1.3)
    info = ra.model_info(name)
    assert "slide" in info["interactions"]
    assert info["blade"]["width_mm"] == d.cutting_width
    assert info["blade"]["drop_mm"] == d.drop
    assert info["materials"] == ["stainless steel"]
    points = ra.Place("plane", model).interaction_points()
    np.testing.assert_allclose(points["blade"] * 1000, info["blade"]["center_mm"], atol=1e-6)
    visual = shells(model)
    meshes = []
    for part in model.parts[1:]:
        v, f, normal, _ = visual[part.name]
        mesh = tm.Trimesh(v + part.center, f, process=False)
        assert mesh.is_volume and mesh.area_faces.min() > 0
        np.testing.assert_allclose(
            np.linalg.norm(mesh.vertex_normals if normal is None else normal, axis=1), 1, atol=1e-6
        )
        meshes.append(mesh)
    grip, press = meshes
    assert grip.euler_number == 2 and press.euler_number == 0
    together = tm.util.concatenate(meshes)
    np.testing.assert_allclose(together.bounds, model.bounds, atol=1e-9)
    for site in model.sites:
        _, distance, _ = tm.proximity.closest_point_naive(together, points[site.name][None, :])
        assert distance[0] < 0.000001
    for coarse in (False, True):
        lo, hi, tri = planes._grid(d, coarse)
        a, b, c = lo[tri].transpose(1, 0, 2)
        assert np.all(np.cross(b - a, c - a)[:, 2] > 0)
        assert (hi[:, 2] > lo[:, 2]).all()
    # The two faces are closed around the throat. Check a gauge in both
    # representations, including the coarser shape sent to the simulator.
    contact = tm.Trimesh(*contact_mesh(name), process=False)
    assert contact.is_volume
    assert contact.volume * 7.85e6 == pytest.approx(d.grams, abs=1.5)
    pytest.importorskip("fcl")
    manager = tm.collision.CollisionManager()
    manager.add_object("handle", grip)
    assert manager.in_collision_single(press)
    manager.add_object("press", press)
    manager.add_object("contact", contact)
    for key, sign in [("left_side", -1), ("right_side", 1)]:
        pad = tm.creation.box([0.004, 0.012, 0.012])
        pad.apply_translation(points[key] + np.array([0.00225 * sign, 0, 0]))
        assert pad.bounds[0, 2] > 0.004
        assert not manager.in_collision_single(pad)
    gauge = tm.creation.box([0.036, 0.0026, 0.01])
    gauge.apply_translation([0, (d.slot_start + d.blade - d.length) * 0.0005, 0.001])
    assert not manager.in_collision_single(gauge)
    gauge.apply_translation([0, 0.006, 0])
    assert manager.in_collision_single(gauge)


@pytest.mark.parametrize(
    ("params", "checksum"),
    [
        (
            {"design": FRANMARA, "fidelity": "L0"},
            "7fffbddacab4c1bf7b7ef78d17a06c1864fcefe205435fe44603f78758f06219",
        ),
        (
            {"design": FRANMARA, "fidelity": "L1"},
            "769fae16fa820754e7c6544b7e9a44c831e3746f0a9d4b53cfc27410b2565add",
        ),
        (
            {"reference": FRANMARA},
            "026d8850817191f6a82b6b2b5b766840830e4295e0a67cf8eb07001706e8cf33",
        ),
        (
            {"design": KONCIS, "fidelity": "L1"},
            "8981751094d4beb779af6a3190f2c3c6bfc9d026d389da03e6f7ae68b704c75d",
        ),
    ],
)
def test_original_recipes_recover_their_own_geometry(params, checksum):
    doc = json.loads(ra.ggg.to_text(ra.ggg.recipe(**params)))
    doc["sha256"] = checksum
    old = ra.ggg.loads(json.dumps(doc))
    assert ra.ggg._digest(old).hex() == checksum
    assert scale(old) is None and not shells(old)
    assert round(np.ptp(old.bounds, axis=0).max() * 1000) == (267 if old.name == FRANMARA else 229)


@pytest.mark.parametrize("name", PLANES)
def test_strip_and_limited_drive(name):
    pytest.importorskip("mujoco")
    from examples.guide_slice import STROKE, fixture, simulate

    with pytest.raises(ValueError, match="under the sole"):
        fixture(name, thickness_mm=2.35)
    for key, val in (
        ("force_limit", float("inf")),
        ("thickness_mm", float("nan")),
        ("friction", -0.1),
    ):
        with pytest.raises(ValueError):
            fixture(name, **{key: val})
    stalled = simulate(name, force_limit=0.001)
    assert stalled["peakN"] <= 0.001
    assert abs(stalled["samples"][-1][0]) < 2
    fresh = simulate(name)
    replay = json.loads(REPLAYS.read_bytes())[name]
    assert len(fresh["samples"]) == len(replay["samples"]) == 87
    assert fresh["penetrationMm"] < 0.05 and 0.01 < fresh["peakN"] < 0.4
    assert fresh["samples"][-1][0] == pytest.approx(STROKE * 1000, abs=0.002)
    np.testing.assert_allclose(
        np.array(fresh["samples"])[:, 0], np.array(replay["samples"])[:, 0], atol=0.05
    )
    assert fresh["tipMm"] == pytest.approx(replay["tipMm"], abs=0.05)
