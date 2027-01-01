"""The wire head and grip belong to each whisk, in and out of a kitchen."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import dough_whisk as dough
from roboassets.collection.tool_contact import WHISK_TOOLS, contact_mesh, shells
from roboassets.collection.whisks import KONCIS, OXO, WHISKS, _placed, _rest
from roboassets.model_info import item_info


def test_whisk_choices_use_the_actual_grip_and_size():
    assert ra.models_for("balloon_whisk") == ra.variants_for("balloon_whisk") == (OXO, KONCIS)
    assert ra.variants_for("balloon_whisk", max_mass_g=80) == (KONCIS,)
    assert ra.variants_for("balloon_whisk", max_size_mm=(70, 300, 70)) == (OXO,)
    assert ra.variants_for("balloon_whisk", grasp_mm=(0, 20)) == (KONCIS,)
    with pytest.raises(ValueError):
        ra.load_variant("balloon_whisk", "pbr_vardagen_dough_whisk")


@pytest.mark.parametrize(
    "name,n,opening,length",
    [(OXO, 10, 21.72, 279.4), (KONCIS, 7, 19.56, 304.8), (dough.VARDAGEN, 3, 20.08, 260)],
)
def test_handle_and_crown_scale_together(name, n, opening, length):
    spiral = name == dough.VARDAGEN
    group = "dough_whisk" if spiral else "balloon_whisk"
    a = ra.load_variant(group, name, fidelity="L1")
    assert a == ra.simulation_asset(name)
    assert ra.model_info(name)["wires"]["loops"] == n
    for factor in (0.9, 1, 1.1):
        m = ra.customize(a, scale=factor)
        info = item_info(m)
        wires = info["wires"]
        assert wires["loops"] == n
        assert wires["length_mm"] == pytest.approx(length * factor)
        gauge = dough.GAUGE if spiral else WHISKS[name].gauge
        assert wires["diameter_mm"] == pytest.approx(gauge * factor)
        assert np.linalg.norm(wires["axis"]) == pytest.approx(1)
        target = "hoop" if spiral else "crown"
        site = next(s for s in m.sites if s.name == target)
        assert site.actions == (("mix",) if spiral else ("whisk",))
        part = next(p for p in m.parts if p.name == site.part)
        crown = (part.center + np.multiply(site.offset, part.half)) * 1000
        np.testing.assert_allclose(crown, wires["crown_mm"], atol=0.000501)
        assert info["grip_sites"] == ["left_side", "right_side"]
        bound = ra.ParallelGrip().bind(m)
        assert bound.span * 1000 == pytest.approx(opening * factor)
        assert bound.cycle()[280].height == pytest.approx(0.08, abs=1e-4)


@pytest.mark.parametrize("name", WHISKS)
def test_no_intersecting_wires_or_solid_cage(name):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    a = ra.simulation_asset(name)
    d = WHISKS[name]
    surfaces = shells(a)
    group = tm.collision.CollisionManager()
    wires = tm.collision.CollisionManager()
    parts = []
    for i, p in enumerate(a.parts[1:]):
        v, f, *_ = surfaces[p.name]
        piece = tm.Trimesh(v, f, process=False).apply_translation(p.center)
        assert piece.is_volume and piece.area_faces.min() > 1e-13
        group.add_object(str(i), piece)
        parts.append(piece)
        if i >= 2:
            wires.add_object(str(i), piece)
    assert len(parts) == d.count + 2
    # Each wire terminates at the ferrule and nowhere else.
    _, pairs = group.in_collision_internal(return_names=True)
    assert {tuple(sorted(map(int, pair))) for pair in pairs} == {(0, 1)} | {
        (1, i) for i in range(2, len(parts))
    }
    assert wires.min_distance_internal() > 0.00030
    assert sum(abs(m.bounds[0, 2]) < 1e-7 for m in parts) == 3
    v, f = contact_mesh(name)
    coarse = tm.Trimesh(v, f, process=False)
    assert coarse.is_volume
    # A 50 mm sphere fits inside. A 6 mm rod passes all the way through
    # two opposing gaps, including in the compound collision model.
    middle = _placed(d, np.array([0, d.shoulder, 0])) * 0.001
    sphere = tm.creation.icosphere(radius=0.025).apply_translation(
        middle - 0.022 * _rest(d)[0][:, 1]
    )
    phase = 0 if d.count % 2 == 0 else np.pi / (2 * d.count)
    axis = _rest(d)[0] @ [np.cos(phase), 0, np.sin(phase)]
    rod = tm.creation.cylinder(0.003, segment=[middle - 0.05 * axis, middle + 0.05 * axis])
    physics = tm.collision.CollisionManager()
    physics.add_object("compound", coarse)
    for g in (physics, group):
        assert not g.in_collision_single(rod)
        assert not g.in_collision_single(sphere)
    pts = (
        np.vstack([ra.model_info(name)["grip_points_mm"], ra.model_info(name)["wires"]["crown_mm"]])
        * 0.001
    )
    for model in (tm.util.concatenate(parts), coarse):
        assert tm.proximity.closest_point(model, pts)[1].max() < 0.00002


def test_prep_inventory_accepts_spiral_but_balloon_variants_stay_together():
    for name in (OXO, KONCIS, dough.VARDAGEN):
        base = ra.kitchen_recipe(294490, density="everyday", swaps={OXO: name})
        options = ra.kitchen_variants(base)
        if name == dough.VARDAGEN:
            assert OXO not in options
            assert ra.sample_variants(base, seed=45)["swaps"][OXO] == name
        else:
            assert options[OXO] == (OXO, KONCIS)


def test_dough_whisk_clear_openings_and_sockets():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    name = dough.VARDAGEN
    a = ra.simulation_asset(name)
    assert ra.variants_for("dough_whisk") == (name,)
    assert "mix" in ra.model_info(name)["interactions"]
    surfaces = shells(a)
    group = tm.collision.CollisionManager()
    parts = []
    for i, part in enumerate(a.parts[1:]):
        v, f, *_ = surfaces[part.name]
        piece = tm.Trimesh(v, f, process=False).apply_translation(part.center)
        assert piece.is_volume and piece.area_faces.min() > 1e-13
        group.add_object(str(i), piece)
        parts.append(piece)
    # Handle meets steel collar and pins. The collar holds the clip and
    # double spiral. Only the clip should catch the outer ring.
    _, pairs = group.in_collision_internal(return_names=True)
    assert {tuple(sorted(map(int, pair))) for pair in pairs} == {
        (0, 1),
        (0, 2),
        (0, 3),
        (1, 5),
        (1, 6),
        (4, 5),
    }
    assert sum(abs(m.bounds[0, 2]) < 1e-7 for m in parts) == 2
    axis = dough._rest()[0][:, 2]
    physics = tm.collision.CollisionManager()
    coarse = tm.Trimesh(*contact_mesh(name), process=False)
    assert coarse.is_volume
    physics.add_object("compound", coarse)
    # Through the 9.9 mm hanging hole, the two coil centers and the large opening.
    for (x, y), radius in [((0, 15.02), 3), *((eye, 11) for eye in dough.EYES), ((-4, 233), 18)]:
        center = dough._place([x, y, 0]) * 0.001
        rod = tm.creation.cylinder(
            radius * 0.001, segment=[center - 0.05 * axis, center + 0.05 * axis]
        )
        assert not group.in_collision_single(rod)
        assert not physics.in_collision_single(rod)
    info = ra.model_info(name)
    pts = np.vstack([info["grip_points_mm"], info["wires"]["crown_mm"]]) * 0.001
    for model in (tm.util.concatenate(parts), coarse):
        assert tm.proximity.closest_point(model, pts)[1].max() < 0.00002


def test_guided_crown_twist_and_translation_are_continuous():
    from examples.whisk_water import _path

    dt = 1e-6
    for t in np.linspace(0, 2.6, 67):
        p, r, v, omega = _path(t)
        after, a, *_ = _path(t + dt)
        before, b, *_ = _path(t - dt)
        np.testing.assert_allclose((after - before) / (2 * dt), v, atol=1e-5)
        np.testing.assert_allclose((a - b) / (2 * dt), np.cross(omega, r.T).T, atol=2e-5)
        assert np.linalg.det(r) == pytest.approx(1)
        assert np.linalg.norm(p[:2]) == pytest.approx(0.026)
        assert p[2] >= 0.0209


@pytest.mark.parametrize("name", sorted(WHISK_TOOLS))
def test_only_the_current_wire_geometry_can_mix(name):
    pytest.importorskip("robophysics")
    from dataclasses import replace

    from examples.whisk_water import setup
    from roboassets.collection.tool_contact import recorded_asset

    scene, hold = setup(name)
    if name == dough.VARDAGEN:
        assert scene.water.viscosity == pytest.approx(0.00347)
        control, grip = setup(None, batter_control=True)
        assert grip is None
        assert control.water.viscosity == scene.water.viscosity
        assert control.volumes() == scene.volumes()
    before = scene.volumes()
    assert before[0].keys() == {"bowl"}
    assert before[0]["bowl"] == pytest.approx(0.000955)
    assert before[1] == 0
    scene.step(0.0002, grip=hold)
    assert scene.volumes() == before
    for wrong in (ra.load(name, fidelity="L0"), replace(recorded_asset(name), compound=True)):
        with pytest.raises(ValueError, match="whisk"):
            ra.LiquidScene(
                [scene.places[0], ra.Place("whisk", wrong, (0, 0, 0.14))],
                origin=(-0.2, -0.2, 0),
                cells=(40, 40, 52),
                dx=0.01,
            )
