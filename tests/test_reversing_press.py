"""The hand-held OXO and the guided working press share one physical design."""

import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import oxo_press as press
from roboassets.collection.tool_contact import GARLIC_PRESS, _prism_faces
from roboassets.model_info import item_info

KEY = press.OXO
STUDIO = Path(__file__).resolve().parents[1] / "studio"


def test_choose_a_cleaner_or_a_basket_and_hold_both_grips():
    asset = ra.load_variant("garlic_press", KEY, fidelity="L1")
    info = ra.model_info("garlic_press", variant=KEY)
    assert asset.movable and asset.compound
    assert info["size_mm"] == pytest.approx([59.53, 178.03, 28.62], abs=0.01)
    assert info["mass_g"] == 389 and info["mass_source"] == "estimated"
    assert info["die"] == {
        "hole_count": 44,
        "inside_mm": 24.88,
        "square_mm": 2.47,
        "cleaner_teeth": 44,
        "thickness_mm": 1.78,
    }
    assert info["mechanism"]["travel_rad"] == pytest.approx(np.deg2rad(292.95))
    assert ra.variants_for("garlic_press", interaction="clean") == (KEY,)
    assert ra.variants_for("garlic_press", interaction="remove") == (GARLIC_PRESS,)
    assert ra.variants_for("garlic_press", interaction="press", max_mass_g=388) == (GARLIC_PRESS,)
    assert ra.variants_for("garlic_press", interaction="press", grasp_mm=(45, 46)) == (KEY,)
    grip = ra.ParallelGrip().bind(asset)
    assert grip.span == pytest.approx(0.045084, abs=1e-6)
    assert grip.cycle()[280].height == pytest.approx(0.08, abs=0.0001)
    scaled = item_info(ra.customize(asset, scale=1.25))
    assert scaled["die"]["square_mm"] == pytest.approx(3.0875, abs=0.001)
    assert "mechanism" not in scaled and "clean" not in scaled["interactions"]


def test_visual_convex_and_native_dies_are_open_in_the_same_places():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("rtree")
    members = [tm.Trimesh(*mesh, process=False) for _, _, mesh in press.surfaces()]
    assert all(m.is_volume for m in members)
    assert members[4].euler_number == 2 - 2 * 44
    assert len(members[10].split()) == 44
    assert min(press.place(m.vertices)[:, 2].min() for m in members) == pytest.approx(0)
    patches = tm.util.concatenate(
        [tm.Trimesh(p, _prism_faces(p), process=False) for p, i in press.blocks() if i == 4]
    )
    fixtures = []
    for member, p in press._fixture_boxes():
        if member == 4:
            box = tm.creation.box(np.ptp(p, axis=0))
            box.apply_translation((p.min(0) + p.max(0)) / 2)
            fixtures.append(box)
    visual = tm.Trimesh(*press._mesh(4), process=False)
    basis = press.rest()[0] @ press.rotate(press.FACE, 1)
    start = press.place(press._face(press.outlets(), press.OUTER + 0.71))
    through = np.tile(-basis[:, 1], (len(start), 1))
    for die in visual, patches, tm.util.concatenate(fixtures):
        assert not die.ray.intersects_any(start, through).any()
        assert die.ray.intersects_any(start + 1.66 * basis[:, 2], through).all()


def test_comb_clears_web_and_bearing_through_reverse_stroke():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    fixed = tm.collision.CollisionManager()
    moving = tm.collision.CollisionManager()
    for i, (link, _, surface) in enumerate(press.surfaces()):
        (fixed if link == "fixed" else moving).add_object(
            str(i), tm.Trimesh(*surface, process=False)
        )
    # Include dense samples as the tapered teeth thread into the die.
    for q in np.r_[
        np.linspace(0, press.TRAVEL, 33), np.linspace(press.TRAVEL - 0.11, press.TRAVEL, 25)
    ]:
        transform = np.eye(4)
        transform[:3, :3] = press.rotate(q, 1)
        for i, (link, _, _) in enumerate(press.surfaces()):
            if link == "lever":
                moving.set_transform(str(i), transform)
        assert fixed.min_distance_other(moving) > 0.10


def test_single_native_pivot_reaches_both_stops_and_resets():
    pytest.importorskip("robophysics")
    asset = ra.load_variant("garlic_press", KEY, fidelity="L2")
    assert not asset.movable and len(asset.joints) == 1
    w = ra.make_world([ra.Place("press", asset, (0.07, -0.1, 0.1), yaw=0.28)])
    effort = w.key("press.lever", "effort")
    q = w.key("press.lever", "q")
    assert w.step({effort: 0.28}, steps=58)[q] == pytest.approx(press.TRAVEL)
    assert w.step({effort: -0.28}, steps=58)[q] == pytest.approx(0)
    assert 0 < w.step({effort: 0.28}, steps=8)[q] < press.TRAVEL
    assert w.reset()[q] == 0


@pytest.mark.parametrize("ext", ["xml", "sdf", "urdf", "usda"])
def test_hinged_export(tmp_path, ext):
    if ext == "usda":
        pytest.importorskip("pxr")
    path = tmp_path / ("press." + ext)
    rig = press.press_rig()
    ra.export(rig, path)
    assert ra.import_asset(path) == rig
    if ext == "xml":
        tree = ET.parse(path)
        assert len(tree.findall(".//geom[@group='3']")) == len(list(press.blocks())) == 498
        assert tree.find(".//body[@name='lever']/joint").get("type") == "hinge"


def test_recording_matches_the_free_tool_and_measured_contacts():
    folder = STUDIO / "public/tools"
    raw = (folder / (KEY + ".ggg")).read_bytes()
    archive = folder / (KEY + ".zip")
    t = json.loads((STUDIO / "data/cleaner-tests.json").read_text())[KEY]
    rig = ra.ggg.loads(raw)
    assert rig == ra.load(KEY, fidelity="L2")
    assert hashlib.sha256(raw).hexdigest() == t["sha256"]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == t["archive"]
    with ZipFile(archive) as pack:
        poses = np.frombuffer(pack.read("residue.bin"), "<f4").reshape(-1, 44, 7).astype(float)
    assert poses.shape == (281, 44, 7)
    np.testing.assert_allclose(np.linalg.norm(poses[:, :, 3:], axis=2), 1, atol=1e-6)
    samples = np.asarray(t["samples"])
    assert samples.shape == (281, 3)
    assert np.all(np.diff(samples[:, 1:], axis=0) >= 0)
    np.testing.assert_array_equal(samples[61, 1:], [0, 44])
    np.testing.assert_array_equal(samples[-1, 1:], [44, 44])
    assert samples[-1, 0] == pytest.approx(press.TRAVEL, abs=0.0005)
    pytest.importorskip("mujoco")
    from examples import guide_cleaner as guide

    guide.check(t["result"])
    assert guide.retained(poses[-1]).all()
    model, normal = guide.setup(t["tilt"], t["step"])
    assert model.nq == 1 + 7 * 44 and model.nv == 1 + 6 * 44
    np.testing.assert_allclose(poses[0], model.qpos0[1:].reshape(-1, 7), atol=1e-7)
    crossed = np.maximum.accumulate([guide.cleared(p, normal) for p in poses], axis=0)
    np.testing.assert_array_equal(crossed.sum(1), samples[:, 1])
    escaped = poses[-1].copy()
    escaped[0, 0] += 1
    assert guide.retained(escaped).sum() == 43
