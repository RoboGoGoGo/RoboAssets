"""A free tool, its fixed-pin mechanism and independent tomato transfers."""

import hashlib
import json
from dataclasses import replace
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import locking_tongs, serving_tongs
from roboassets.collection.tongs import TONGS
from roboassets.collection.tool_contact import contact_mesh
from roboassets.exchange import _glb

KEY = locking_tongs.OXO
SHORT = serving_tongs.TILLAMPAD
BOTH = pytest.mark.parametrize("name,tool", tuple(TONGS.items()))
STUDIO = Path(__file__).parents[1] / "studio"
FILES = STUDIO / "public/tools"


def test_stock_lock_and_pad_sites():
    stock = ra.load_variant("tongs", KEY)
    assert stock.movable
    info = ra.model_info(KEY)
    assert info["size_mm"] == pytest.approx([38.26, 279.31, 35.28], abs=0.02)
    assert info["mass_g"] == 142
    assert info["grip_width_mm"] == 37.88
    assert info["jaw_gap_mm"] == pytest.approx(5.38, abs=0.01)
    assert info["mechanism"]["open_gap_mm"] == pytest.approx(103.19, abs=0.01)
    assert {"squeeze", "pinch", "lock", "unlock"} <= set(info["interactions"])
    assert KEY in ra.variants_for("tongs", grasp_mm=(10, 38), interaction="unlock")
    assert KEY not in ra.variants_for("tongs", grasp_mm=(10, 37))
    assert KEY not in ra.variants_for("tongs", max_mass_g=141)
    assert stock.sites[0].part != stock.sites[1].part
    old = ra.surface_grasp(KEY)
    assert [s.part for s in old.sites[-2:]] == [s.part for s in stock.sites[:2]]
    for m in (stock, old):
        grip = ra.ParallelGrip().bind(m)
        assert grip.span == pytest.approx(0.03788)
        assert grip.cycle()[280].height == pytest.approx(0.08, abs=0.0001)


def test_small_pair_has_individual_dimensions_mass_and_stock_fit():
    info = ra.model_info(SHORT)
    assert info["units_per_pack"] == 2
    assert info["size_mm"] == pytest.approx([25.1, 180.17, 21.08], abs=0.02)
    assert info["mass_g"] == 25
    assert info["grip_width_mm"] == 20.30
    assert info["jaw_gap_mm"] == pytest.approx(1.686, abs=0.001)
    assert info["mechanism"]["open_gap_mm"] == pytest.approx(85.293, abs=0.01)
    assert {"squeeze", "pinch", "lock", "unlock"} <= set(info["interactions"])
    assert ra.variants_for("tongs", interaction="pinch") == (KEY, SHORT)
    assert ra.variants_for("tongs", interaction="pinch", grasp_mm=(18, 22)) == (SHORT,)
    assert ra.variants_for("tongs", interaction="pinch", max_mass_g=30) == (SHORT,)
    stock = ra.load_variant("tongs", SHORT)
    grip = ra.ParallelGrip().bind(stock)
    assert grip.span == pytest.approx(0.0203)
    assert grip.cycle()[280].height == pytest.approx(0.08, abs=0.0001)


@BOTH
def test_pierced_lock_and_scallops_do_not_cross(name, tool):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    shapes = [tm.Trimesh(*tool._mesh(i), process=False) for i in range(len(tool.MEMBERS))]
    assert all(s.is_volume for s in shapes)
    bores = (1, 2, 3, 6, 7, 10, 11) if name == KEY else (1, 4, 5, 8, 9)
    assert all(shapes[i].euler_number == 0 for i in bores)
    free = ra.simulation_asset(name)
    sites = np.asarray(list(ra.Place("tool", free).interaction_points().values())) * 1000
    for mesh in (
        tm.util.concatenate(shapes),
        tm.Trimesh(*contact_mesh(name), process=False).apply_scale(1000),
    ):
        np.testing.assert_allclose(
            tm.proximity.closest_point_naive(mesh, sites)[1],
            0,
            atol=1e-6 if name == KEY else 0.0003,
        )
        if name == SHORT:
            continue
        rod = tm.creation.cylinder(radius=4.2, height=26)
        rotation, _ = tool.base()
        rod.vertices = rod.vertices @ rotation.T + tool.place([0, tool.EYE, 0])
        assembly = tm.collision.CollisionManager()
        assembly.add_object("assembly", mesh)
        assert assembly.min_distance_single(rod) > 1.2
        assert assembly.in_collision_single(rod.apply_translation([2.0, 0, 0]))
    rig = ra.load(name, fidelity="L2")
    links = {name: tm.collision.CollisionManager() for name in set(tool.MEMBERS)}
    for i, link in enumerate(tool.MEMBERS):
        links[link].add_object(str(i), shapes[i])
    angles = np.linspace(0, tool.ANGLE, 17)
    assert np.min(np.diff([tool.jaw_gap(a) for a in angles])) > 0
    for u in np.linspace(0, 2, 33):
        q = tool.coordinates(min(u, 1) * tool.PULL * 0.001, max(0, u - 1) * tool.ANGLE)
        for j in rig.joints:
            m = j.transform(q[j.name])
            m[:3, 3] *= 1000
            for i, key in enumerate(tool.MEMBERS):
                if key == j.name:
                    links[key].set_transform(str(i), m)
        for a, b in combinations(links.values(), 2):
            assert a.min_distance_other(b) > 0.04
    assert (
        tool.coordinates(round(tool.PULL * 0.001, 6), tool.ANGLE)["release"] == rig.joints[0].travel
    )
    with pytest.raises(ValueError, match="Close both"):
        tool.coordinates(0, tool.ANGLE)


@BOTH
def test_ring_releases_two_independent_spring_arms(name, tool):
    stroke = tool.PULL * 0.001
    a = ra.load_variant("tongs", name, fidelity="L2")
    assert not a.movable
    assert a == ra.ggg.loads(ra.ggg.dumps(a, inline=True))
    with pytest.raises(ValueError, match="linkage"):
        replace(a, joints=(replace(a.joints[0], travel=0.021), *a.joints[1:]))
    w = ra.make_world([ra.Place("t", a, (0, 0, 0.1))])

    def positions(state):
        return [state[w.key("t." + j.name, "q")] for j in a.joints]

    def drive(pull=0, left=0, right=0):
        s = w.step(
            {
                w.key("t." + j.name, "effort"): f
                for j, f in zip(a.joints, (pull, left, right), strict=True)
            },
            steps=380,
        )
        return positions(s)

    assert drive(0, 0.08, 0.08) == [0, 0, 0]
    assert drive(9) == pytest.approx([stroke, tool.ANGLE, tool.ANGLE], abs=1e-6)
    assert w.observe()[w.key("t.released", "active")]
    assert drive(0, -0.095, 0) == pytest.approx([stroke, 0, tool.ANGLE], abs=1e-6)
    assert drive(0, -0.095, -0.095) == pytest.approx([stroke, 0, 0], abs=1e-6)
    assert drive(-10, -0.095, -0.095) == pytest.approx([0, 0, 0], abs=1e-6)
    assert drive() == [0, 0, 0]
    drive(9)
    assert positions(w.reset()) == [0, 0, 0]
    assert drive() == [0, 0, 0]


@pytest.mark.parametrize("name", (KEY, SHORT))
def test_visible_stock_and_replay_geometry_match_across_tomatoes(name):
    from examples.guide_tongs import LARGE, SMALL

    pair = LARGE if name == KEY else SMALL
    pytest.importorskip("trimesh")
    data = json.loads((STUDIO / "data/tongs-tests.json").read_text())[name]
    native = (FILES / (name + ".ggg")).read_bytes()
    assert hashlib.sha256(native).hexdigest() == data["sha256"]
    rig = ra.ggg.loads(native)
    assert rig == ra.load(name, fidelity="L2")
    assert _glb(rig) == _glb(ra.simulation_asset(name))
    assert hashlib.sha256(_glb(rig)).hexdigest() == data["mesh"]
    archive = FILES / (name + ".zip")
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == data["archive"]
    for j in rig.joints:
        assert data["links"][j.name]["members"] == [
            p.name for p in rig.parts if p.visible and p.link == j.name
        ]
    keys = [v.key for v in ra.alternatives("tomato")]
    assert [t["key"] for t in data["trials"]] == keys
    with ZipFile(archive) as f:
        assert f.namelist() == [k + ".bin" for k in keys]
        for t in data["trials"]:
            key = t["key"]
            assert hashlib.sha256(_glb(ra.load_variant("tomato", key))).hexdigest() == t["surface"]
            poses = np.frombuffer(f.read(key + ".bin"), dtype="<f4").reshape(data["frames"], 16)
            assert np.isfinite(poses).all()
            assert poses[:, 11].max() == pytest.approx(0.065, abs=0.0004)
            np.testing.assert_allclose(poses[0, 9:12], [0, pair.position(key), 0.0001], atol=1e-7)
            np.testing.assert_allclose(poses[-1, 9:12], [0.105, pair.position(key), 0], atol=0.0005)
            np.testing.assert_allclose(np.linalg.norm(poses[:, 12:], axis=1), 1, atol=1e-6)
            assert np.max(np.abs(poses[-1, 4:6])) < 0.002


@pytest.mark.parametrize("name", (KEY, SHORT))
@pytest.mark.parametrize("key", ["cherry", "beefsteak"])
def test_guide_carries_the_free_specimen_without_welds(name, key):
    pytest.importorskip("mujoco")
    from examples.guide_tongs import LARGE, SMALL, check, fixture, simulate

    pair = LARGE if name == KEY else SMALL
    model = fixture(key, pair=pair)
    assert model.neq == 0
    assert model.nu == 6
    assert not set(model.actuator_trnid[:, 0]) & {3, 4, 5, 9}
    r, rows = simulate(key, pair=pair)
    check(r, rows, pair)
    assert r["checked"] == 7901 and r["missed"] == 0
    assert r["mass_g"] == ra.model_info("tomato", variant=key)["mass_g"]
    with ZipFile(FILES / (name + ".zip")) as f:
        saved = np.frombuffer(f.read(key + ".bin"), dtype="<f4").reshape(rows.shape)
        np.testing.assert_allclose(rows, saved, atol=0.0001)


@pytest.mark.parametrize("name,count", [(KEY, 501), (SHORT, 943)])
@pytest.mark.parametrize("extension", ["xml", "sdf", "urdf", "usda"])
def test_interchange_preserves_link_membership(tmp_path, extension, name, count):
    if extension == "usda":
        pytest.importorskip("pxr")
    rig = ra.load(name, fidelity="L2")
    path = tmp_path / ("tongs." + extension)
    report = ra.export(rig, path)
    assert ra.import_asset(path) == rig
    if extension == "xml":
        root = ET.parse(path)
        assert len(root.findall(".//geom[@group='3']")) == count
        # Only the fixed pin is excluded. The slide locks by contact with both heels.
        assert {(n.get("body1"), n.get("body2")) for n in root.findall("contact/exclude")} == {
            ("fixed", j.name) for j in rig.joints
        }
        assert not any("controller" in s for s in report.losses)
    else:
        assert any("controller" in s for s in report.losses)


def test_exported_steel_heels_mechanically_block_the_slide(tmp_path):
    mj = pytest.importorskip("mujoco")
    path = tmp_path / "tongs.xml"
    ra.export(ra.load(KEY, fidelity="L2"), path)
    m = mj.MjModel.from_xml_path(str(path))
    m.opt.timestep = 0.0002
    m.opt.cone = mj.mjtCone.mjCONE_ELLIPTIC
    m.opt.impratio = 10
    d = mj.MjData(m)

    def drive(push, torque, steps):
        d.ctrl[:] = [push, torque, torque]
        mj.mj_step(m, d, steps)
        return d.qpos.copy()

    assert max(drive(0, 0, 900)[1:]) < 0.002
    drive(10, 0, 250)
    assert min(drive(0, 0, 2500)[1:]) > 0.28
    # Pulling on the eye alone with open jaws hits both arms.
    blocked = drive(-5, 0, 500)
    assert blocked[0] > 0.007 and min(blocked[1:]) > 0.22
    pairs = m.geom_bodyid[d.contact.geom]
    for arm in ("left", "right"):
        assert {m.body("release").id, m.body(arm).id} in [set(c) for c in pairs]
    drive(5, 0, 500)
    assert max(abs(drive(0, -0.111, 1800)[1:])) < 0.0001
    drive(-10, -0.111, 310)
    assert np.max(abs(drive(0, 0, 1600))) < 0.002


def test_stock_pair_can_change_by_action_or_size_without_changing_the_kitchen():
    slot = "slotted_spatula"
    room = ra.kitchen_recipe(17237, density="everyday", swaps={slot: KEY})
    assert ra.kitchen_variants(room, interaction="pinch")[slot] == (KEY, SHORT)
    assert ra.sample_variants(room, seed=3, interaction="pinch")["swaps"][slot] == KEY
    picked = ra.sample_variants(room, seed=3, slots=slot, interaction="pinch", max_mass_g=50)
    assert picked == {**room, "swaps": {slot: SHORT}}
    assert ra.kitchen(**picked).recipe() == picked
    assert ra.kitchen_variants(picked, interaction="pinch", max_size_mm=(42, 200, 32))[slot] == (
        SHORT,
    )


def test_collar_only_crosses_closed_arms_in_export(tmp_path):
    mj = pytest.importorskip("mujoco")
    path = tmp_path / "wire.xml"
    ra.export(ra.load(SHORT, fidelity="L2"), path)
    model = mj.MjModel.from_xml_path(str(path))
    model.opt.timestep = 0.0002
    model.opt.cone = mj.mjtCone.mjCONE_ELLIPTIC
    model.opt.impratio = 10
    d = mj.MjData(model)

    def drive(pull, torque, steps):
        d.qfrc_applied[:] = [pull, torque, torque]
        mj.mj_step(model, d, nstep=steps)
        return d.qpos.copy()

    assert max(drive(0, 0, 900)[1:]) < 0.002
    drive(1.65, 0, 625)
    stop = serving_tongs.PULL * 0.001
    assert drive(0, 0, 2500) == pytest.approx(
        [stop, serving_tongs.ANGLE, serving_tongs.ANGLE], abs=1e-6
    )
    assert max(abs(drive(0, -0.042, 1800)[1:])) < 0.0001
    drive(-1.65, -0.042, 650)
    locked = drive(0, 0, 1600)
    assert abs(locked[0]) < 1.0e-5 and np.max(abs(locked[1:])) < 0.002
    pairs = [set(p) for p in model.geom_bodyid[d.contact.geom]]
    assert all({model.body("release").id, model.body(key).id} in pairs for key in ("left", "right"))
