"""Peelers share their visible parts between a free grip and a guided draw."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import green_peeler, soft_grip, swivel_peeler, vardefull, y_peeler
from roboassets.collection.peeler import ANGLE, VARDAGEN
from roboassets.collection.tool_contact import contact_mesh, shells
from roboassets.exchange import _glb

STUDIO = Path(__file__).parents[1] / "studio"


def replay(name=VARDAGEN):
    return json.loads((STUDIO / "data/peel-tests.json").read_bytes())[name]


def test_free_peeler_and_fixed_grip_share_the_same_pressings():
    pytest.importorskip("trimesh")
    free = ra.simulation_asset(VARDAGEN)
    rig = ra.load(VARDAGEN, fidelity="L2")
    assert free.movable and free.compound and not free.joints
    assert not rig.movable and rig.fidelity == "L2"
    assert _glb(free) == _glb(rig)
    info = ra.model_info(VARDAGEN)
    assert info["object_type"] == "peeler"
    assert info["size_mm"] == [27.32, 180.0, 16.9] and info["mass_g"] == 26
    assert info["blade"]["slot_mm"] == [4.98, 50.0]
    assert ra.ParallelGrip().bind(ra.surface_grasp(VARDAGEN)).span == pytest.approx(
        0.02284, abs=0.000001
    )
    points = ra.Place("tool", rig).interaction_points()
    np.testing.assert_allclose(points["edge"] * 1000, info["blade"]["center_mm"])
    np.testing.assert_allclose(points["tip"] * 1000, [0, 90, 5.84])
    j = rig.joints[0]
    assert j.name == "swivel" and not j.spring and j.travel == ANGLE
    np.testing.assert_allclose(info["mechanism"]["pivot_mm"], np.array(j.pivot) * 1000)
    assert rig == ra.ggg.loads(ra.ggg.dumps(rig, inline=True))
    raw = (STUDIO / "public/tools" / (VARDAGEN + ".ggg")).read_bytes()
    data = replay()
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["swivel"] == {
        "name": j.name,
        "axis": list(j.axis),
        "pivot": list(j.pivot),
        "travel": j.travel,
        "members": ["sculpt_1", "sculpt_2"],
    }
    assert data["specimen"] == "russet_burbank" and data["produce"] == "potato"
    assert (
        data["surface"]
        == hashlib.sha256(_glb(ra.load_variant("potato", data["specimen"]))).hexdigest()
    )


def test_pierced_bearings_and_slotted_blade():
    pytest.importorskip("fcl")
    tm = pytest.importorskip("trimesh")
    rig = ra.load(VARDAGEN, fidelity="L2")
    meshes = shells(rig)
    visible = []
    for p in rig.parts:
        if p.visible:
            v, f, *_ = meshes[p.name]
            visible.append(tm.Trimesh(v + p.center, f, process=False))
    handle, pin, blade = visible
    assert all(m.is_volume for m in visible)
    assert [m.euler_number for m in visible] == [-4, 2, 0]
    pivot = tm.collision.CollisionManager()
    pivot.add_object("spindle", pin)
    assert pivot.in_collision_single(blade)
    fixed = tm.collision.CollisionManager()
    fixed.add_object("handle", handle)
    for angle in np.linspace(0, ANGLE, 51):
        transform = rig.joints[0].transform(angle)
        assert fixed.min_distance_single(pin, transform=transform) > 0.00025
        assert fixed.min_distance_single(blade, transform=transform) > 0.00072
    gauge = tm.creation.box([0.0047, 0.047, 0.016]).apply_translation([0, 0.05338, 0.00845])
    fixed = tm.collision.CollisionManager()
    fixed.add_object("blade", blade)
    assert fixed.min_distance_single(gauge) > 0.00013
    fixed.add_object("contacts", tm.Trimesh(*contact_mesh(VARDAGEN), process=False))
    assert fixed.min_distance_single(gauge) > 0.00013
    assert fixed.in_collision_single(gauge.apply_translation([0.0003, 0, 0]))


def test_native_spindle_stops_and_reset():
    pytest.importorskip("robophysics")
    rig = ra.load(VARDAGEN, fidelity="L2")
    w = ra.make_world([ra.Place("tool", rig, (0, 0, 0.05))], dt=0.0002)

    def advance(effort):
        return w.step({w.key("tool.swivel", "effort"): effort}, steps=350)[
            w.key("tool.swivel", "q")
        ]

    assert advance(0) == pytest.approx(0.0)
    assert 0 < advance(0.00003) < ANGLE
    assert advance(0.00012) == pytest.approx(ANGLE)
    assert advance(-0.00012) == pytest.approx(0.0)
    advance(0.00012)
    w.reset()
    assert advance(0) == pytest.approx(0.0)


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_separated_skin_rides_up_the_rotating_blade(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import simulate

    result = simulate(friction=friction)
    samples = np.asarray(result["samples"])
    assert samples.shape == (87, 36)
    assert result["penetrationMm"] < 0.05
    assert 0 < result["peakN"] < 0.15
    assert result["tipMm"] > 7.0
    assert samples[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert samples[0, 2] - samples[-1, 2] > 0.25
    assert 0 < samples[:, 2].min() < samples[:, 2].max() < ANGLE
    assert samples[-1, 3] > 2.0
    if friction == 0.17:
        # Different hardware may resolve simultaneous contacts in a different order.
        saved = np.array(replay()["samples"])
        np.testing.assert_allclose(samples[:, 0], saved[:, 0], atol=0.03)
        np.testing.assert_allclose(samples[:, 2], saved[:, 2], atol=0.01)
        assert result["tipMm"] == pytest.approx(replay()["tipMm"], abs=0.3)


def test_transverse_peeler_shares_the_free_handle_and_the_recorded_blade():
    pytest.importorskip("trimesh")
    k = y_peeler.OXO
    info = ra.model_info(k)
    assert info["size_mm"] == [76, 127, 25] and info["mass_g"] == 64
    assert info["grip_width_mm"] == 35.94
    assert info["blade"]["slot_mm"] == [4.98, 48.36]
    assert info["blade"]["pull_axis"] == [0, -1, 0]
    assert k in ra.variants_for("peeler", grasp_mm=(35, 36), max_mass_g=65)
    assert k not in ra.variants_for("peeler", grasp_mm=(0, 34))
    free = ra.load_variant("peeler", k, fidelity="L1")
    rig = ra.load_variant("peeler", k, fidelity="L2")
    assert free == ra.simulation_asset(k) and free.movable and free.compound
    assert not rig.movable and rig.fidelity == "L2"
    assert _glb(free) == _glb(rig)
    assert ra.ParallelGrip().bind(free).span == pytest.approx(0.03594)
    offsets = ra.Place("tool", rig).interaction_points()
    np.testing.assert_allclose(offsets["edge"] * 1000, info["blade"]["center_mm"], atol=0.00051)
    np.testing.assert_allclose(
        offsets["eyer"] * 1000, y_peeler.EYE - y_peeler.ROOT + [5.0, 0, 3.59]
    )
    j = rig.joints[0]
    assert j.axis == (-1.0, 0.0, 0.0) and j.travel == y_peeler.ANGLE and not j.spring
    np.testing.assert_allclose(
        np.array(j.pivot) * 1000, info["mechanism"]["pivot_mm"], atol=0.00051
    )
    raw = (STUDIO / "public/tools" / (k + ".ggg")).read_bytes()
    data = replay(k)
    assert data["swivel"]["members"] == ["sculpt_5", "sculpt_6", "sculpt_7"]
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["produce"] == "cucumber" and data["specimen"] == "telegraph"
    assert (
        data["surface"]
        == hashlib.sha256(_glb(ra.load_variant("cucumber", "telegraph"))).hexdigest()
    )


def shaft_clearance(k, minimum_gap):
    pytest.importorskip("fcl")
    tm = pytest.importorskip("trimesh")
    rig = ra.load(k, fidelity="L2")
    fixed, moving = tm.collision.CollisionManager(), tm.collision.CollisionManager()
    all_parts = tm.collision.CollisionManager()
    surfaces = shells(rig)
    for part in rig.parts:
        if not part.visible:
            continue
        v, f, *_ = surfaces[part.name]
        mesh = tm.Trimesh(v + part.center, f, process=False)
        assert mesh.is_volume
        target = fixed if part.link == "fixed" else moving
        target.add_object(part.name, mesh)
        all_parts.add_object(part.name, mesh)
    members = replay(k)["swivel"]["members"]
    assert moving.in_collision_internal(return_names=True)[1] == set(
        zip(members[:-1], members[1:], strict=True)
    )
    j = rig.joints[0]
    for a in np.linspace(0, j.travel, 51):
        for kpart in members:
            moving.set_transform(kpart, j.transform(a))
        assert fixed.min_distance_other(moving) > minimum_gap
    all_parts.add_object("contacts", tm.Trimesh(*contact_mesh(k), process=False))
    return tm, all_parts, j


def test_transverse_shaft_clearance_and_tool_openings():
    tm, all_parts, j = shaft_clearance(y_peeler.OXO, 0.0002)
    peg = tm.creation.cylinder(radius=0.005, height=0.046).apply_translation(
        (np.array([0, soft_grip.EYE, 0]) - y_peeler.ROOT) * 0.001
    )
    gauge = (
        tm.creation.box([0.044, 0.00471, 0.02])
        .apply_transform(tm.transformations.rotation_matrix(y_peeler.PITCH, [1, 0, 0]))
        .apply_translation(j.pivot)
    )
    ball = tm.creation.icosphere(radius=0.0035, subdivisions=2).apply_translation(
        (y_peeler.EYE - y_peeler.ROOT + [0.76, 0.2, 2.91]) * 0.001
    )
    for probe, minimum in ((peg, 0.00045), (gauge, 0.00013), (ball, 0.00018)):
        assert all_parts.min_distance_single(probe) > minimum


@pytest.mark.parametrize(
    "k,travel",
    [
        (y_peeler.OXO, y_peeler.ANGLE),
        (swivel_peeler.OXO, swivel_peeler.ANGLE),
        (vardefull.VARDEFULL, vardefull.ANGLE),
        (green_peeler.UPPFYLLD, green_peeler.ANGLE),
    ],
)
def test_passive_swivel_limits_and_reset(k, travel):
    pytest.importorskip("robophysics")
    rig = ra.load(k, fidelity="L2")
    w = ra.make_world([ra.Place("tool", rig, (0, 0, 0.05))], dt=0.0002)
    q = w.key("tool.swivel", "q")

    def drive(u):
        return w.step({w.key("tool.swivel", "effort"): u}, steps=350)[q]

    assert w.observe()[q] == 0
    assert 0 < drive(0.00003) < travel
    assert drive(0.00012) == pytest.approx(travel)
    assert drive(-0.00012) == pytest.approx(0.0)
    drive(0.00012)
    w.reset()
    assert w.observe()[q] == 0


@pytest.mark.parametrize("fidelity", ["L0", "L1"])
def test_pinned_y_peeler_recovers_the_original_diagonal_supports(fidelity):
    from roboassets.collection.tool_contact import scale
    from roboassets.robots.bodywork import casings, skin

    key = y_peeler.OXO
    doc = json.loads(ra.ggg.to_text(ra.ggg.recipe(design=key, fidelity=fidelity)))
    doc["sha256"] = {
        "L0": "c03bba5ba52ee66bd5d44208a461f500ebadd88b33ec60e31257dc24c1d0fdf4",
        "L1": "6bde63ed9e6cd5f9c70f3c27c00ad2dc9df3da56b6103405169c3d7419bb257d",
    }[fidelity]
    old = ra.ggg.loads(json.dumps(doc))
    assert ra.ggg._digest(old).hex() == doc["sha256"]
    panels = casings(key)
    supports = [skin(p, panels[p.name]) for p in old.parts if p.name in panels]
    assert [s.kind for s in supports] == ["cylinder", "cylinder"]
    assert sum(s.angles[2] for s in supports) == pytest.approx(np.pi)
    assert not {p.name for p in ra.load(key).parts} & panels.keys()
    assert scale(old) is None
    assert ra.ParallelGrip().bind(old).span == pytest.approx(0.025)
    assert np.ptp(old.bounds, axis=0)[1] == pytest.approx(0.152)
    doc["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="checksum"):
        ra.ggg.loads(json.dumps(doc))


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_cucumber_draw_moves_the_blade_around_the_transverse_shaft(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import CUCUMBER, simulate

    r = simulate(guide=CUCUMBER, friction=friction)
    s = np.asarray(r["samples"])
    assert r["penetrationMm"] < 0.05 and r["tipMm"] > 7 and 0 < r["peakN"] < 0.15
    assert r["yaw"] == pytest.approx(-np.pi / 2)
    assert s.shape == (87, 36) and s[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert 0 < s[:, 2].min() < s[:, 2].max() < y_peeler.ANGLE
    assert s[0, 2] - s[-1, 2] > 0.14 and s[-1, 3] > 2
    np.testing.assert_allclose(
        r["angle"] - s[:, 0] * 0.001 / r["radius"] + s[:, 4], y_peeler.PITCH, atol=0.00004
    )
    if friction == 0.17:
        saved = replay(y_peeler.OXO)
        np.testing.assert_allclose(s[:, 2], np.asarray(saved["samples"])[:, 2], atol=0.01)
        assert r["tipMm"] == pytest.approx(saved["tipMm"], abs=0.3)


def test_backed_peeler_uses_the_same_handle_and_edge_in_both_modes():
    pytest.importorskip("trimesh")
    k = swivel_peeler.OXO
    info = ra.model_info(k)
    assert info["size_mm"] == [31.6, 190, 25.4]
    assert info["mass_g"] == 82 and info["mass_source"] == "estimated"
    assert info["grip_points_mm"] == [[-15.8, -32, 12.7], [15.8, -32, 12.7]]
    assert info["blade"]["slot_mm"] == [4.98, 52.08]
    assert info["blade"]["pull_axis"] == [1, 0, 0]
    assert k in ra.variants_for("peeler", grasp_mm=(31, 32), max_mass_g=82)
    assert k not in ra.variants_for("peeler", max_mass_g=80)
    free = ra.load_variant("peeler", k, fidelity="L1")
    rig = ra.load_variant("peeler", k, fidelity="L2")
    assert free == ra.simulation_asset(k) and free.movable and free.compound
    assert not rig.movable and rig.fidelity == "L2"
    assert ra.ParallelGrip().bind(free).span == pytest.approx(0.0316)
    assert _glb(free) == _glb(rig)
    offsets = ra.Place("tool", rig).interaction_points()
    np.testing.assert_allclose(offsets["edge"] * 1000, info["blade"]["center_mm"], atol=0.00051)
    np.testing.assert_allclose(offsets["eyer"] * 1000, [0, 95, 22.94], atol=0.00051)
    j = rig.joints[0]
    assert j.axis == (0.0, 1.0, 0.0) and j.travel == ANGLE and not j.spring
    np.testing.assert_allclose(
        np.array(j.pivot) * 1000, info["mechanism"]["pivot_mm"], atol=0.00051
    )
    data = replay(k)
    raw = (STUDIO / "public/tools" / (k + ".ggg")).read_bytes()
    assert data["swivel"]["members"] == ["sculpt_5", "sculpt_6", "sculpt_7"]
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["produce"] == "carrot" and data["specimen"] == "bolero"
    assert data["surface"] == hashlib.sha256(_glb(ra.load_variant("carrot", "bolero"))).hexdigest()


@pytest.mark.parametrize("yaw", [0.0, np.pi / 4, 1.88])
def test_backed_peeler_lands_on_the_palm_without_twisting(yaw):
    pytest.importorskip("robophysics")
    tool = ra.simulation_asset(swivel_peeler.OXO)
    pose = ra.Place("tool", tool, (0, 0, 0.01), yaw=yaw)
    world = ra.make_world([pose])
    start = pose.interaction_points(world)
    world.step(steps=240)
    # The eyer is 127 mm from the pinch. It amplifies a tilt at the grip.
    for key, point in pose.interaction_points(world).items():
        np.testing.assert_allclose(point - start[key], [0, 0, -0.01], atol=2e-6)


def test_backed_peeler_seats_the_pins_without_blocking_the_eyer_or_slot():
    tm, all_parts, j = shaft_clearance(swivel_peeler.OXO, 0.00028)
    root = swivel_peeler.ROOT
    peg = tm.creation.cylinder(radius=0.005, height=0.046).apply_translation(
        (np.array([0, swivel_peeler.GRIP.eye, 0]) - root) * 0.001
    )
    gauge = (
        tm.creation.box([0.00471, 0.047, 0.0056])
        .apply_transform(tm.transformations.rotation_matrix(-swivel_peeler.PITCH, [0, 1, 0]))
        .apply_translation(j.pivot)
    )
    ball = tm.creation.icosphere(radius=0.0035, subdivisions=3).apply_translation(
        (np.array([0, 183.45, 10.67]) - root) * 0.001
    )
    for probe, minimum in ((peg, 0.00045), (gauge, 0.00013), (ball, 0.00017)):
        assert all_parts.min_distance_single(probe) > minimum


@pytest.mark.parametrize("fidelity", ["L0", "L1"])
@pytest.mark.parametrize(
    "k,span,length,l0,l1",
    [
        (
            swivel_peeler.OXO,
            0.028,
            0.2205,
            "75035b6b11b8dbcb8d9b0a6eb3e0d20b9b138e07316ce171742fe78d41e77eaf",
            "cc41c36703f2544e727b91d10ca9c765301e862610e79c1538c1b24b0e23fbdd",
        ),
        (
            green_peeler.UPPFYLLD,
            0.01316,
            0.102,
            "d88c3698b580d4a3713a83ad5a4c23be9cfb464e60e860daf2f4bbf91adfb41b",
            "461c03c51c8f2eacd85c21d386764e7bfa3d7d2e7a73acce18700a21e752ff4f",
        ),
        (
            vardefull.VARDEFULL,
            0.0226031944,
            0.178,
            "47c0cdc0eb8b78348a3222451dd5f97f418d40983f15f59e91bd1495c939f89b",
            "53c6f3251a891eaf54e04279a5ca2406c80814a12027b03bfadeb35b3de62d0f",
        ),
    ],
)
def test_pinned_tube_geometry(fidelity, k, span, length, l0, l1):
    from roboassets.collection.tool_contact import scale

    doc = json.loads(ra.ggg.to_text(ra.ggg.recipe(design=k, fidelity=fidelity)))
    doc["sha256"] = {"L0": l0, "L1": l1}[fidelity]
    old = ra.ggg.loads(json.dumps(doc))
    assert ra.ggg._digest(old).hex() == doc["sha256"]
    assert scale(old) is None and len(old.parts) == 18
    assert ra.ParallelGrip().bind(old).span == pytest.approx(span)
    assert np.ptp(old.bounds, axis=0)[1] == pytest.approx(length)
    doc["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="checksum"):
        ra.ggg.loads(json.dumps(doc))


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_carrot_draw_turns_the_backed_blade_face_down(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import CARROT, simulate

    r = simulate(guide=CARROT, friction=friction)
    s = np.asarray(r["samples"])
    assert r["penetrationMm"] < 0.05 and r["tipMm"] > 5 and 0 < r["peakN"] < 0.15
    assert r["yaw"] == 0 and r["roll"] == pytest.approx(np.pi)
    assert s.shape == (87, 36) and s[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert 0 < s[:, 2].min() < s[:, 2].max() < ANGLE
    assert s[0, 2] - s[-1, 2] > 0.125
    np.testing.assert_allclose(
        r["angle"] - s[:, 0] * 0.001 / r["radius"] + s[:, 4], swivel_peeler.PITCH, atol=0.00004
    )
    if friction == 0.17:
        saved = replay(swivel_peeler.OXO)
        np.testing.assert_allclose(s[:, 2], np.asarray(saved["samples"])[:, 2], atol=0.01)
        assert r["tipMm"] == pytest.approx(saved["tipMm"], abs=0.3)


def test_vardefull_model_and_guide_use_the_same_offset_edge():
    pytest.importorskip("trimesh")
    k = vardefull.VARDEFULL
    info = ra.model_info(k)
    assert info["size_mm"] == [25.2, 170, 20]
    assert info["mass_g"] == 48 and info["mass_source"] == "estimated"
    assert info["grip_points_mm"] == [[-12.6, -18, 10], [12.6, -18, 10]]
    assert info["blade"]["slot_mm"] == [4.98, 43.72]
    assert info["blade"]["pull_axis"] == [0, 0, 1]
    assert ra.variants_for("peeler", max_size_mm=(26, 170, 21)) == (k,)
    free = ra.load_variant("peeler", k, fidelity="L1")
    rig = ra.load_variant("peeler", k, fidelity="L2")
    assert free == ra.simulation_asset(k) and free.movable and free.compound
    assert not rig.movable and rig.fidelity == "L2"
    assert ra.ParallelGrip().bind(free).span == pytest.approx(0.0252)
    assert _glb(free) == _glb(rig)
    points = ra.Place("tool", rig).interaction_points()
    np.testing.assert_allclose(points["edge"] * 1000, info["blade"]["center_mm"], atol=0.00051)
    np.testing.assert_allclose(points["eyer"] * 1000, [-9.07, 85, 10], atol=0.00051)
    j = rig.joints[0]
    assert j.axis == (0, 1, 0) and j.travel == ANGLE and not j.spring
    np.testing.assert_allclose(
        np.array(j.pivot) * 1000, info["mechanism"]["pivot_mm"], atol=0.00051
    )
    data = replay(k)
    raw = (STUDIO / "public/tools" / (k + ".ggg")).read_bytes()
    assert data["swivel"]["members"] == ["sculpt_4", "sculpt_5", "sculpt_6"]
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["produce"] == "sweet_potato" and data["specimen"] == "covington"
    assert (
        data["surface"]
        == hashlib.sha256(_glb(ra.load_variant("sweet_potato", "covington"))).hexdigest()
    )


def test_vardefull_blade_slot_open_back_and_angled_eye_remover():
    tm, parts, joint = shaft_clearance(vardefull.VARDEFULL, 0.00025)
    root = vardefull.ROOT
    gauge = (
        tm.creation.box([0.0056, 0.039, 0.00471])
        .apply_transform(tm.transformations.rotation_matrix(-vardefull.PITCH, [0, 1, 0]))
        .apply_translation(joint.pivot)
    )
    axis = np.array([0.82, 1, 0])
    center = np.array([0.26, 162.135, 0]) - root + axis * 2.5 / np.linalg.norm(axis)
    ball = tm.creation.icosphere(radius=0.004, subdivisions=3).apply_translation(center * 0.001)
    probe = tm.creation.cylinder(radius=0.00152, height=0.027).apply_translation(
        (np.array([1.95, 132.02, 0]) - root) * 0.001
    )
    for piece, limit in ((gauge, 0.00013), (ball, 0.00023), (probe, 0.00021)):
        assert parts.min_distance_single(piece) > limit


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_sweet_potato_draw_rolls_the_offset_blade_onto_its_side(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import SWEET_POTATO, simulate

    r = simulate(guide=SWEET_POTATO, friction=friction)
    s = np.asarray(r["samples"])
    assert r["penetrationMm"] < 0.05 and r["tipMm"] > 11 and 0 < r["peakN"] < 0.15
    assert r["yaw"] == 0 and r["roll"] == pytest.approx(-np.pi / 2)
    assert s.shape == (87, 36) and s[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert 0 < s[:, 2].min() < s[:, 2].max() < ANGLE
    assert s[0, 2] - s[-1, 2] > 0.18 and s[-1, 3] > 10
    np.testing.assert_allclose(
        r["angle"] - s[:, 0] * 0.001 / r["radius"] + s[:, 4], vardefull.PITCH, atol=0.00004
    )
    if friction == 0.17:
        saved = replay(vardefull.VARDEFULL)
        np.testing.assert_allclose(s[:, 2], np.asarray(saved["samples"])[:, 2], atol=0.01)
        assert r["tipMm"] == pytest.approx(saved["tipMm"], abs=0.3)


def test_compact_peeler_has_a_hanging_eye_and_no_eyer():
    pytest.importorskip("trimesh")
    k = green_peeler.UPPFYLLD
    assert ra.variants_for("peeler", max_size_mm=(60, 115, 15)) == (k,)
    for name in ra.variants_for("peeler"):
        actions = ra.model_info(name)["interactions"]
        assert "peel" in actions
        assert ("core" in actions) == (name != k)
    info = ra.model_info(k)
    assert info["size_mm"] == [59.62, 114, 14.2]
    assert info["mass_g"] == 30 and info["mass_source"] == "estimated"
    assert info["grip_points_mm"] == [[-11.32, -13, 7.1], [11.32, -13, 7.1]]
    assert info["blade"]["pull_axis"] == [0, -1, 0]
    assert info["eye_mm"] == 11.66 and info["blade"]["slot_mm"] == [4.4, 44.34]
    free = ra.load_variant("peeler", k, fidelity="L1")
    rig = ra.load_variant("peeler", k, fidelity="L2")
    assert free == ra.simulation_asset(k) and free.movable and free.compound
    assert not rig.movable and rig.fidelity == "L2"
    assert ra.ParallelGrip().bind(free).span == pytest.approx(0.02264)
    assert _glb(free) == _glb(rig)
    points = ra.Place("tool", rig).interaction_points()
    assert set(points) == {"left_side", "right_side", "edge"}
    np.testing.assert_allclose(points["edge"] * 1000, info["blade"]["center_mm"], atol=0.00051)
    j = rig.joints[0]
    assert j.axis == (-1, 0, 0) and j.travel == ANGLE and not j.spring
    np.testing.assert_allclose(
        np.array(j.pivot) * 1000, info["mechanism"]["pivot_mm"], atol=0.00051
    )
    data = replay(k)
    raw = (STUDIO / "public/tools" / (k + ".ggg")).read_bytes()
    assert data["swivel"]["members"] == ["sculpt_1", "sculpt_2", "sculpt_3"]
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["produce"] == "carrot" and data["specimen"] == "royal_chantenay"
    assert (
        data["surface"]
        == hashlib.sha256(_glb(ra.load_variant("carrot", "royal_chantenay"))).hexdigest()
    )


def test_compact_peeler_socket_peg_and_blade_openings():
    tm, parts, joint = shaft_clearance(green_peeler.UPPFYLLD, 0.00032)
    root = green_peeler.ROOT
    peg = tm.creation.cylinder(radius=0.00525, height=0.036).apply_translation(
        (np.array([0, green_peeler.EYE, 0]) - root) * 0.001
    )
    slot = (
        tm.creation.box([0.039, 0.00412, 0.010])
        .apply_transform(tm.transformations.rotation_matrix(green_peeler.PITCH, [1, 0, 0]))
        .apply_translation(joint.pivot)
    )
    arch = tm.creation.box([0.04, 0.0058, 0.029]).apply_translation(
        (np.array([0, 98, 0]) - root) * 0.001
    )
    for probe, gap in ((peg, 0.00057), (slot, 0.00013), (arch, 0.00048)):
        assert parts.min_distance_single(probe) > gap


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_compact_cross_blade_on_a_short_carrot(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import CHANTENAY, simulate

    r = simulate(guide=CHANTENAY, friction=friction)
    s = np.asarray(r["samples"])
    assert r["penetrationMm"] < 0.05 and r["tipMm"] > 5 and 0 < r["peakN"] < 0.15
    assert r["yaw"] == pytest.approx(-np.pi / 2) and r["roll"] == 0
    assert s.shape == (87, 36) and s[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert 0 < s[:, 2].min() < s[:, 2].max() < ANGLE
    assert s[0, 2] - s[-1, 2] > 0.15 and s[-1, 3] < 0.5
    np.testing.assert_allclose(
        r["angle"] - s[:, 0] * 0.001 / r["radius"] + s[:, 4], green_peeler.PITCH, atol=0.00004
    )
    if friction == 0.17:
        saved = replay(green_peeler.UPPFYLLD)
        np.testing.assert_allclose(s[:, 2], np.asarray(saved["samples"])[:, 2], atol=0.01)
        assert r["tipMm"] == pytest.approx(saved["tipMm"], abs=0.3)
