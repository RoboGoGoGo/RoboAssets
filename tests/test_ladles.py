"""One semantic group with three different bowls and reachable handle grips."""

import json
from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import pizza_wheels
from roboassets.collection.cheese_planes import PLANES
from roboassets.collection.ladle_contact import Cavity
from roboassets.collection.ladles import HJALTE, LADLES, OXO, VARDAGEN
from roboassets.collection.scoops import SCOOPS
from roboassets.collection.tool_contact import (
    DOUGH_WHISK,
    GARLIC_PRESS,
    OXO_PRESS,
    POTATO_PEELER,
    TEA_INFUSER,
    TILLAMPAD,
    TOOLS,
    contact_mesh,
    is_recorded,
    recorded_asset,
    scale,
    shells,
)
from roboassets.collection.visual import kitchen_surfaces
from roboassets.collection.whisks import WHISKS
from roboassets.exchange import portable_shapes
from roboassets.model_info import item_info


def test_soup_ladle_group():
    assert ra.models_for("soup_ladle") == ra.variants_for("soup_ladle") == tuple(LADLES)
    assert ra.variants_for("soup_ladle", grasp_mm=(0, 20)) == (HJALTE,)
    assert ra.variants_for("soup_ladle", max_mass_g=150) == (VARDAGEN,)
    assert ra.variants_for("soup_ladle", max_size_mm=(108, 325, 80)) == (OXO,)
    assert ra.model_info(OXO)["nominal_ml"] == 177.44
    assert "beech" in ra.model_info(VARDAGEN)["materials"]
    with pytest.raises(ValueError):
        ra.load_variant("soup_ladle", "ikea_80584512")


@pytest.mark.parametrize(
    "key,length,opening,ml",
    [(HJALTE, 340, 15.5, 149.0), (OXO, 323.85, 20.9, 177.7), (VARDAGEN, 330, 20.3, 115.2)],
)
def test_bowl_dimensions_and_grasp(key, length, opening, ml):
    a = ra.load_variant("soup_ladle", key, fidelity="L1")
    assert ra.ggg.loads(ra.ggg.dumps(a, inline=True)) == a == ra.simulation_asset(key)
    info = ra.model_info(key)
    assert info["size_mm"][1] == length
    assert info["interior_ml"] == ml
    assert info["grip_width_mm"] == opening
    assert info["grip_sites"] == ["left_side", "right_side"]
    if key in (HJALTE, VARDAGEN):
        assert ra.ParallelGrip().bind(ra.surface_grasp(key)).span * 1000 == pytest.approx(opening)
    for size in (0.9, 1.0, 1.1):
        model = ra.customize(a, scale=size)
        assert scale(model) == pytest.approx(size)
        assert item_info(model)["interior_ml"] == pytest.approx(ml * size**3, abs=0.11)
        trial = ra.ParallelGrip().bind(model)
        assert trial.span == pytest.approx(opening * size / 1000)
        assert trial.cycle()[280].height == pytest.approx(0.08, abs=1e-4)
        assert len(kitchen_surfaces(model)) == len(model.parts) - 1
        v, f = contact_mesh(key)
        # The contact wall ends at the lip. Only the half-round polish
        # above it extends the upper bound in the resting orientation.
        d = LADLES[key]
        a0 = np.radians(d.slope)
        angles = np.radians(np.arange(30, 180, 30))
        roll = 0.5 * d.wall * max(np.sin(angles + a0) - np.sin(a0))
        assert 0 < roll < 0.12
        expected = model.bounds.copy()
        expected[1, 2] -= roll * size / 1000
        np.testing.assert_allclose(
            np.stack([v.min(axis=0), v.max(axis=0)]) * size, expected, atol=3e-6
        )
        assert f.shape[1] == 3
    bad = replace(a, parts=(a.parts[0], replace(a.parts[1], center=(0, 0, 0)), *a.parts[2:]))
    assert scale(bad) is None
    assert not kitchen_surfaces(bad)
    assert "interior_ml" not in item_info(bad)


@pytest.mark.parametrize("name", LADLES)
def test_cavity_is_measured_from_the_actual_inner_wall(name):
    d = LADLES[name]
    a = ra.simulation_asset(name)
    cavity = Cavity(a)
    # Every wall patch is visible from the lip. Check either side and
    # project in both directions. Above the rim particles must flow freely.
    rays = cavity.walls.mean(axis=1)

    def points(factor):
        return (rays * factor) @ d.upright + d.rim

    inside = cavity.measure(points(0.999))
    outside = cavity.measure(points(1.001))
    np.testing.assert_allclose(inside[1], 0.999, atol=1e-10)
    np.testing.assert_allclose(outside[1], 1.001, atol=1e-10)
    for before, after, sign in [(inside, 1.001, -1), (outside, 0.999, 1)]:
        ids, corrected = cavity.project(before, points(after))
        assert len(ids) == len(cavity.walls)
        assert np.all(sign * (cavity.measure(corrected)[1] - 1) > 0)
        assert np.linalg.norm(corrected - points(1), axis=1).max() < 1.1e-5
    above = points(-0.01)
    assert not len(cavity.project(inside, above)[0])
    assert not len(cavity.project(cavity.measure(above), points(0.1))[0])
    assert not len(cavity.project(outside, points(0))[0])
    # Even primitive-only exports should leave a passage along the mouth axis.
    path = d.rim + np.linspace(-0.014, 0.03, 13)[:, None] * d.upright[2]
    for part, _, _, _ in portable_shapes(a, a.parts):
        assert not (abs(path - part.center) < part.half).all(axis=1).any()


@pytest.mark.parametrize("name", LADLES)
def test_handle_eye_bowl_and_closed_surfaces(name):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    a = ra.simulation_asset(name)
    d = LADLES[name]
    # Neither the rendered bowl nor its collision hull should block a
    # 34 mm ball, or a 6 mm peg through the eye.
    peg = tm.creation.cylinder(0.003, 0.06)
    peg.apply_translation([0, (d.length / 2 - d.eye) * 0.001, 0.01])
    probe = tm.creation.icosphere(radius=0.017)
    probe.apply_translation(d.rim + d.upright[2] * ((d.wall + 18 - d.height) * 0.001))
    visible = tm.collision.CollisionManager()
    surfaces = shells(a)
    for part in a.parts[1:]:
        v, f, *_ = surfaces[part.name]
        piece = tm.Trimesh(v, f, process=False).apply_translation(part.center)
        assert piece.is_volume and piece.area_faces.min() > 1e-13
        visible.add_object(part.name, piece)
    # Every component is joined, including both rivets or the eyelet.
    _, contacts = visible.in_collision_internal(return_names=True)
    connected = {"sculpt_0"}
    while new := {x for pair in contacts if connected.intersection(pair) for x in pair} - connected:
        connected.update(new)
    assert connected == surfaces.keys()
    physics = tm.collision.CollisionManager()
    mesh = tm.Trimesh(*contact_mesh(name), process=False)
    assert mesh.is_volume
    for i, hull in enumerate(mesh.split(only_watertight=False)):
        assert hull.is_volume and hull.is_convex
        # Ignore shared boundaries, but reject overlapping interiors.
        hull.vertices = (hull.vertices - hull.centroid) * 0.99999 + hull.centroid
        physics.add_object(str(i), hull)
    assert not physics.in_collision_internal()
    for group in (visible, physics):
        assert not group.in_collision_single(probe)
        assert not group.in_collision_single(peg)


@pytest.mark.parametrize("name", sorted(TOOLS))
def test_pinned_tools_use_their_own_recipe(name):
    for fidelity in ("L0", "L1"):
        old = replace(recorded_asset(name), compound=fidelity == "L1")
        doc = json.loads(ra.ggg.to_text(ra.ggg.recipe(design=name, fidelity=fidelity)))
        doc["sha256"] = ra.ggg._digest(old).hex()
        assert ra.ggg.loads(json.dumps(doc)) == old
        if fidelity == "L0":
            # A historical default with the same ID keeps its original pin.
            compact = ra.ggg.dumps(old)
            assert json.loads(ra.ggg.to_text(compact))["sha256"] == doc["sha256"]
            assert ra.ggg.loads(compact) == old
            assert "design" in json.loads(ra.ggg.to_text(compact))
        assert ra.ggg.loads(ra.ggg.dumps(old, inline=True)) == old
        assert scale(old) is None
        if is_recorded(old):
            assert kitchen_surfaces(old)
            assert all(history for _, _, history in kitchen_surfaces(old).values())
        else:
            assert not kitchen_surfaces(old)
        doc["sha256"] = "0" * 64
        with pytest.raises(ValueError, match="checksum"):
            ra.ggg.loads(json.dumps(doc))


# Local support vertices in mm. The UPPFYLLD stop stands 0.10 mm proud of
# the handle. HAVSTULPAN rests on the beech grip, one pin and the guard.
_SUPPORTS = {
    pizza_wheels.UPPFYLLD: ((0, -68.48, 0.1), (-7, 11.52, 0), (7, 11.52, 0)),
    pizza_wheels.HAVSTULPAN: (
        (6.78216, -81, 0.30),
        (17.86218, -22.135, 0),
        (-17.53883, 12.66376, 0.07),
    ),
}


def _landed_points(pose):
    name = pose.asset.name
    if name not in _SUPPORTS:
        return ra.Place("tool", pose.asset, yaw=pose.yaw).interaction_points()
    # Predict the small rigid rotation from the actual contact geometry,
    # independently of the falling body's final transform.
    vertices = np.vstack([v for v, _ in pizza_wheels.blocks(name)])
    points = np.asarray(_SUPPORTS[name])
    for p in points:
        assert np.linalg.norm(vertices - p, axis=1).min() < 1e-5
    a, b, c = np.linalg.solve(np.c_[points[:, :2], np.ones(3)], points[:, 2])
    depths = vertices[:, 2] - vertices[:, :2] @ [a, b] - c
    assert abs(depths.min()) < 0.001
    nx, ny, nz = np.array([-a, -b, 1]) / np.sqrt(1 + a * a + b * b)
    skew = np.array([[0, 0, -nx], [0, 0, -ny], [nx, ny, 0]])
    rotation = np.eye(3) + skew + skew @ skew / (1 + nz)
    turn = pose.root[:3, :3]
    return {
        key: turn @ (rotation @ point - [0, 0, c * nz / 1000])
        for key, point in ra.Place("tool", pose.asset).interaction_points().items()
    }


@pytest.mark.parametrize("name", sorted(TOOLS))
def test_native_landing_and_reset(name):
    pytest.importorskip("robophysics")
    pose = ra.Place("tool", ra.simulation_asset(name), (0, 0, 0.01), yaw=0.13)
    world = ra.make_world([pose])
    start = pose.interaction_points(world)
    expected = _landed_points(pose)
    world.step(steps=240)
    for k, point in pose.interaction_points(world).items():
        np.testing.assert_allclose(
            point, expected[k], rtol=0, atol=4e-5 if name in SCOOPS else 3e-5
        )
    world.reset()
    for k, point in pose.interaction_points(world).items():
        np.testing.assert_allclose(point, start[k])


@pytest.mark.parametrize(
    "names, initial, direction, gap",
    [
        (tuple(LADLES), 7, -1, 0.0319),
        ((OXO_PRESS, GARLIC_PRESS), 4, 1, 0.0319),
        (("pbr_serving_tongs",), 7, 1, 0.0319),
        ((TILLAMPAD,), 7, 1, 0.0319),
        ((TILLAMPAD,), 3, 1, 0.0319),
        (SCOOPS, 4, -1, 0.0319),
        (tuple(PLANES), 3, 1, 0.0126),
        (tuple(WHISKS), 4, 1, 0.006),
        ((DOUGH_WHISK,), 4, 1, 0.028),
        ((POTATO_PEELER,), 3, 1, 0.0319),
        ((POTATO_PEELER,), 4, 1, 0.0319),
        ((TEA_INFUSER,), 3, 1, 0.0318),
        ((TEA_INFUSER,), 4, 1, 0.0318),
    ],
)
def test_drawer_travel_faces_and_original_choices(names, initial, direction, gap):
    from roboassets.kitchen_design import ORDER, slots

    def frame(p, owner):
        t = np.linalg.inv(owner.root) @ p.root
        lo, hi = p.asset.bounds
        center = t[:3, :3] @ ((lo + hi) / 2) + t[:3, 3]
        half = np.abs(t[:3, :3]) @ ((hi - lo) / 2)
        return np.array([center - half, center + half])

    def separated(a, b):
        return np.maximum(a[0] - b[1], b[0] - a[1]).max() >= gap

    count = 0
    for pair in ORDER:
        inventory = slots(*pair)
        installed = {s.choices[0].name: s.choices[0] for s in inventory}
        for s in inventory:
            tools = [p for p in s.choices if p.asset.name in names]
            if not tools or s.carrier is None:
                continue
            # Some tools fit the shallow and the deeper utensil drawer.
            if (
                names in ((POTATO_PEELER,), (TEA_INFUSER,), (TILLAMPAD,))
                and s.household_count != initial
            ):
                continue
            assert tuple(p.asset.name for p in tools) == names
            assert s.household_count == initial
            assert s.pick(0) is s.choices[0]
            for h in range(1, initial + 1):
                assert s.pick(h) is s.choices[(h + s.offset) % initial]
            unit, link = s.carrier
            owner = installed[unit]
            j = next(j for j in owner.asset.joints if j.name == link)
            neighbors = [
                frame(q, owner)
                for o in inventory
                if o is not s and o.carrier == s.carrier
                for q in o.choices + o.saved_only
            ]
            for p in tools:
                count += 1
                np.testing.assert_allclose(
                    (owner.root[:3, :3].T @ p.root[:3, 1]), [0, direction, 0], atol=1e-9
                )
                base = frame(p, owner)
                opened = base + np.asarray(j.axis) * j.travel
                swept = np.stack([np.minimum(base[0], opened[0]), np.maximum(base[1], opened[1])])
                for b in owner.asset.parts:
                    if b.name == link + "_bottom":
                        assert base[0, 2] == pytest.approx(b.center[2] + b.half[2])
                        continue
                    block = np.array([np.subtract(b.center, b.half), np.add(b.center, b.half)])
                    assert separated(base if b.link == link else swept, block)
                assert all(separated(base, b) for b in neighbors)
    assert count == 335 * len(names)


def test_liquid_scene_held_tool_and_submerged_volume_partition():
    pytest.importorskip("robophysics")
    d = LADLES[HJALTE]
    # Measure a particle inside both volumes once, with priority to the ladle.
    ladle = ra.Place("dip", ra.simulation_asset(HJALTE), (0, 0, 0.004))
    bowl = ra.Place("source", ra.load("batter_bowl_190mm", fidelity="L3"), (0, d.rim[1], 0))
    options = {"origin": (-0.15, -0.24, 0), "cells": (30, 44, 24)}
    with pytest.raises(ValueError, match="L3 vessel first"):
        ra.LiquidScene([ladle], fill_height=0.05, **options)
    with pytest.raises(ValueError, match="detailed ladle"):
        ra.LiquidScene([ra.Place("coarse", ra.load(HJALTE))], **options)
    scene = ra.LiquidScene([ladle], **options)
    times = []

    def grip(bodies, seconds):
        times.append(seconds)
        assert bodies[0] is scene.bodies[0]

    with pytest.raises(TypeError, match="grip"):
        scene.step(grip="hold")
    scene.step(grip=grip)
    assert scene.time == times[0] == 0.0002
    scene.emit([[0.05, 0, 0.1]])
    scene.step(grip=grip)
    assert times == [0.0002, 0.0004]
    assert scene.volumes()[1] == pytest.approx(scene.water.volume)
    scene = ra.LiquidScene([bowl, ladle], **options)
    assert scene.time == 0
    sample = d.rim - d.upright[2] * 0.014 + ladle.center
    scene.emit([sample, [0.13, 0, 0.007]])
    volumes, outside = scene.volumes()
    assert volumes == {"source": 0, "dip": scene.water.volume}
    assert outside == scene.water.volume
    source = ra.LiquidScene([bowl], **options)
    source.emit([sample])
    assert source.volumes()[0]["source"] == scene.water.volume
