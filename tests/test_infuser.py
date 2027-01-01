"""One infuser. A free steel tool, a guided linkage and a loaded release."""

import hashlib
import json
from dataclasses import replace
from itertools import product
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import infuser as tool
from roboassets.collection.tool_contact import contact_mesh
from roboassets.exchange import _glb

KEY = tool.IDEALISK
STUDIO = Path(__file__).parents[1] / "studio"


def replay():
    return json.loads((STUDIO / "data/squeeze-tests.json").read_bytes())[KEY]


def test_infuser_is_a_size_checked_tool():
    assert ra.variants_for("tea_infuser", max_size_mm=(38, 149, 43)) == (KEY,)
    assert not ra.variants_for(KEY, grasp_mm=(0, 24.8))
    assert ra.pick_variant("tea_infuser", seed=10, max_mass_g=16) == KEY
    asset = ra.load_variant("tea_infuser", KEY, fidelity="L1")
    assert asset.movable and asset.compound
    info = ra.model_info("tea_infuser", variant=KEY)
    assert info["size_mm"] == [37.53, 148.68, 42.55] and info["mass_g"] == 16
    assert info["mechanism"]["spring_return"] and info["mechanism"]["paired_with"] == "right"
    assert info["basket"]["wire_mm"] == 0.163 and info["basket"]["strands_per_half"] == 132
    grip = ra.ParallelGrip().bind(asset)
    assert grip.span == pytest.approx(0.024824, abs=5e-7)
    assert grip.cycle()[280].height == pytest.approx(0.08)
    with pytest.raises(ValueError):
        ra.load_variant("whisk", KEY)


def test_downloads_share_the_free_geometry_and_exact_mechanism():
    pytest.importorskip("trimesh")
    rig = ra.load(KEY, fidelity="L2")
    assert not rig.movable and rig.fidelity == "L2"
    assert ra.ggg.loads(ra.ggg.dumps(rig, inline=True)) == rig
    with pytest.raises(ValueError, match="linkage"):
        replace(rig, joints=(replace(rig.joints[0], travel=0.1), *rig.joints[1:]))
    meta = replay()
    raw = (STUDIO / "public/tools" / (KEY + ".ggg")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["sha256"] and ra.ggg.loads(raw) == rig
    mesh = _glb(rig)
    assert _glb(ra.simulation_asset(KEY)) == mesh
    assert hashlib.sha256(mesh).hexdigest() == meta["mesh"]
    path = STUDIO / "public/tools" / (KEY + ".zip")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == meta["archive"]
    with ZipFile(path) as z:
        assert z.read("glass.glb") == _glb(
            ra.load_variant("drinking_glass", meta["glass"], fidelity="L1")
        )
        points = np.frombuffer(z.read("tea.bin"), dtype="<i2").reshape(
            len(meta["samples"]), meta["count"], 7
        )
        np.testing.assert_allclose(
            np.linalg.norm(points[:, :, 3:] / 32767.0, axis=2), 1, atol=4.0e-5
        )
        poses = points[:, :, :3] * 0.00001
    height = ra.load(meta["glass"]).bounds[1, 2]
    assert poses[0, :, 2].min() > height and poses[-1, :, 2].max() < height * 0.4
    assert np.linalg.norm(poses[-1, :, :2], axis=1).max() < 0.03
    for j in rig.joints:
        saved = meta["links"][j.name]
        assert saved["travel"] == j.travel
        assert saved["members"] == [p.name for p in rig.parts if p.visible and p.link == j.name]


def test_wire_cloth_and_rims_form_two_hollow_cups():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    meshes = [tm.Trimesh(*tool._mesh(i), process=False) for i in range(14)]
    assert all(m.is_volume for m in meshes)
    assert meshes[4].euler_number == meshes[10].euler_number == 264
    # The eye and basket are not filled in by either visual or contact triangles.
    for mesh in (
        tm.util.concatenate(meshes),
        tm.Trimesh(*contact_mesh(KEY), process=False).apply_scale(1000),
    ):
        shell = tm.collision.CollisionManager()
        shell.add_object("shell", mesh)
        ball = tm.creation.icosphere(radius=15)
        ball.apply_translation(tool.place([0, tool.CY, 0]))
        assert shell.min_distance_single(ball) > 2.6
        assert shell.in_collision_single(ball.apply_translation([4, 0, 0]))
        rod = tm.creation.cylinder(radius=4, height=35)
        rod.apply_translation(tool.place([0, tool.END, 0]))
        assert shell.min_distance_single(rod) > 1.3
        assert shell.in_collision_single(rod.apply_translation([3.7, 0, 0]))
    rig = ra.load(KEY, fidelity="L2")

    # Check the moving bores against all three pin shafts and swaged heads.
    def link(index, fraction):
        name = rig.parts[index].link
        if name == "fixed":
            return np.eye(4)
        j = next(j for j in rig.joints if j.name == name)
        m = j.transform(fraction * j.travel)
        m[:3, 3] *= 1000
        return m

    for i, n in ((0, 2), (0, 8), (5, 6), (11, 12), (3, 9), (2, 8), (2, 7), (8, 13)):
        base = tm.collision.CollisionManager()
        base.add_object("fixed", meshes[i])
        for u in np.linspace(0, 1, 25):
            relative = np.linalg.inv(link(i, u)) @ link(n, u)
            assert base.min_distance_single(meshes[n], relative) > 0.059


def test_all_five_moving_links_obey_the_pin_constraints_and_fit_the_sweep():
    rig = ra.load(KEY, fidelity="L2")
    j = {a.name: a for a in rig.joints}
    signs = np.array(list(product((-1, 1), repeat=3)))
    corners = {
        name: np.vstack([p.center + signs * p.half for p in rig.parts if p.link == name])
        for name in j
    }
    pose = ra.Place("jig", rig, (0.016, -0.08, 0.03), yaw=-0.7)
    lo, hi = pose.swept_bounds
    for u in np.linspace(0, 1, 121):
        links = {name: q.transform(q.travel * u) for name, q in j.items()}
        for s, key in ((-1, "left"), (1, "right")):
            jaw = np.r_[tool.place([s * tool.PIN_X, tool.PIN_Y, 0]) * 0.001, 1]
            heel = np.r_[tool.place([s * tool.COIL, tool.END, 0]) * 0.001, 1]
            arm = links[key + "_arm"]
            np.testing.assert_allclose(arm @ jaw, links[key] @ jaw, atol=1e-12)
            np.testing.assert_allclose(arm @ heel, links["coil"] @ heel, atol=1e-12)
        for name, link in links.items():
            t = pose.root @ link
            pts = corners[name] @ t[:3, :3].T + t[:3, 3]
            assert (pts >= lo - 1e-10).all() and (pts <= hi + 1e-10).all()
            if name.endswith("_arm") or name == "coil":
                q = j[name]
                approximation = ra.Joint(
                    q.name, q.axis, q.travel, q.handle, tool.contact_pivot(q) if q.pivot else None
                )
                delta = approximation.transform(u * q.travel) - link
                err = np.linalg.norm(corners[name] @ delta[:3, :3].T + delta[:3, 3], axis=1)
                assert err.max() < 0.00088


def test_native_squeeze_and_spring_return():
    pytest.importorskip("robophysics")
    rig = ra.load(KEY, fidelity="L2")
    pose = ra.Place("t", rig, (0.1, -0.03, 0.08), yaw=0.273)
    w = ra.make_world([pose], dt=0.001)

    def squeeze(force, steps):
        state = w.step({w.key("t.left", "effort"): force}, steps=steps)
        progress = [state[w.key("t." + j.name, "q")] / j.travel for j in rig.joints]
        np.testing.assert_allclose(progress, progress[0], atol=1e-8)
        return progress[0]

    assert 0.4 < squeeze(0.028, 180) < 0.6
    assert squeeze(0.065, 130) == pytest.approx(1.0)
    points = pose.interaction_points(w)
    assert np.linalg.norm(points["left_rim"] - points["right_rim"]) > 0.065
    assert abs(squeeze(0.0, 200)) < 1e-8
    squeeze(0.065, 130)
    w.reset()
    assert squeeze(0.0, 5) == pytest.approx(0.0)


def test_squeeze_by_external_pads_only():
    pytest.importorskip("mujoco")
    from examples.guide_infuser import check, simulate

    result, poses = simulate(count=12, seed=7)
    check(result)
    assert poses.shape == (169, 12, 7)
    assert result["count"] == result["held"] == result["samples"][-1][-1] == 12
    assert 3.5 < result["peakN"] < 4.7
    assert result["pinMm"] < 0.003
    assert np.all(np.diff(np.array(result["samples"])[:, -1]) >= 0)
    check(replay())


@pytest.mark.parametrize("extension", ["urdf", "sdf", "usda", "xml"])
def test_interchange_pivots_ride_with_the_spring(tmp_path, extension):
    from xml.etree import ElementTree as ET

    if extension == "usda":
        pytest.importorskip("pxr")
        from pxr import Usd, UsdPhysics
    rig = ra.load(KEY, fidelity="L2")
    path = tmp_path / ("tool." + extension)
    report = ra.export(rig, path)
    assert ra.import_asset(path) == rig
    if extension == "xml":
        xml = ET.parse(path)
        assert len(xml.findall("equality/connect")) == 2
        assert len(xml.findall(".//geom[@group='3']")) == 853
        assert len(xml.findall("worldbody/body[@name='coil']/body")) == 2
        assert not any("controller" in s for s in report.losses)
        return
    assert any("controller" in s for s in report.losses)
    if extension == "usda":
        stage = Usd.Stage.Open(str(path))
    else:
        xml = ET.parse(path)
    with pytest.raises(ValueError):
        tool.coordinates(tool.TRAVEL + 0.01)
    for j in rig.joints[2:4]:
        key = j.name
        if extension == "urdf":
            assert xml.find(f"joint[@name='{key}']/parent").get("link") == "coil"
        elif extension == "sdf":
            assert xml.find(f"model/joint[@name='joint_{key}']/parent").text == "coil"
        else:
            hinge = UsdPhysics.RevoluteJoint.Get(stage, f"/{KEY}/joint_{key}")
            assert str(hinge.GetBody0Rel().GetTargets()[0]) == f"/{KEY}/link_coil"
        for u in np.linspace(0, 1, 15):
            joint = ra.Joint(key, j.axis, j.travel, j.handle, j.pivot)
            true = tool.coordinates(tool.TRAVEL * u)
            parent = ra.Joint("coil", rig.joints[-1].axis, rig.joints[-1].travel, j.handle)
            np.testing.assert_allclose(
                parent.transform(true["coil"]) @ joint.transform(true[key]),
                j.transform(j.travel * u),
                atol=1.0e-12,
            )
