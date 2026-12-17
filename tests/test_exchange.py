import json
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra


def test_native_and_strict(tmp_path):
    m = ra.reference("microwave")
    path = tmp_path / "unit.json"
    assert not ra.export(m, path, strict=True).losses
    assert ra.import_asset(path) == m
    for ext in ("xml", "urdf", "usd", "glb", "sdf"):
        path = tmp_path / f"unit.{ext}"
        with pytest.raises(ValueError):
            ra.export(m, path, strict=True)
        assert not path.exists()
    path = tmp_path / "unit.urdf"
    report = ra.export(m, path)
    assert any("microwave" in s for s in report.losses)
    assert json.loads(report.sidecar.read_text())["format"] == "urdf"
    assert ra.import_asset(path) == m
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="do not match"):
        ra.import_asset(path)


@pytest.mark.parametrize("name", ra.REFERENCES)
def test_robot_xml(name, tmp_path):
    pytest.importorskip("robophysics")
    m = ra.reference(name)
    for ext in ("urdf", "sdf", "xml"):
        path = tmp_path / f"{name}.{ext}"
        report = ra.export(m, path)
        assert ra.import_asset(path) == m
        root = ET.parse(path)
        if ext == "xml":
            assert len(root.findall("worldbody/body/site")) == len(m.sites)
            assert len(root.findall("worldbody/body/joint")) == len(m.joints)
        else:
            base = "model/" if ext == "sdf" else ""
            assert len(root.findall(base + "link")) == 1 + len(m.joints)
            mass = root.findall(base + "link/inertial/mass")
            assert sum(
                float(elem.text if ext == "sdf" else elem.attrib["value"]) for elem in mass
            ) == pytest.approx(sum(p.mass for p in m.parts))
        if m.behavior:
            assert report.losses


def test_mujoco_load_and_drive(tmp_path):
    pytest.importorskip("robophysics")
    mj = pytest.importorskip("mujoco")
    for name in ra.REFERENCES:
        model = ra.reference(name)
        path = tmp_path / "model.xml"
        ra.export(model, path)
        m = mj.MjModel.from_xml_path(str(path))
        d = mj.MjData(m)
        assert sum(m.body_mass) == pytest.approx(sum(p.mass for p in model.parts), rel=1e-6)
        assert m.nsite == len(model.sites)
        for j in model.joints:
            np.testing.assert_allclose(m.joint(j.name).range, [0, j.travel])
        for _ in range(3):
            mj.mj_step(m, d)
        assert np.isfinite(d.qpos).all()
    ra.export(ra.load("parallel_gripper", fidelity="L2"), path)
    m = mj.MjModel.from_xml_path(str(path))
    d = mj.MjData(m)
    d.ctrl[0] = 1
    for _ in range(45):
        mj.mj_step(m, d)
    assert d.qpos[0] > 0.001
    assert abs(d.qpos[1] - d.qpos[0]) < 0.002


def test_mujoco_hollow_mug(tmp_path):
    pytest.importorskip("robophysics")
    mj = pytest.importorskip("mujoco")
    a = ra.reference("mug")
    path = tmp_path / "mug.xml"
    ra.export(a, path)
    tree = ET.parse(path)
    assert tree.find("asset/mesh[@name='surface_shell']") is not None
    world = tree.find("worldbody")
    ET.SubElement(world, "geom", type="plane", size="1 1 .1")
    b = ET.SubElement(world, "body", pos="0 0 .14")
    ET.SubElement(b, "freejoint")
    ET.SubElement(b, "inertial", pos="0 0 0", mass=".003", diaginertia=".000001 .000001 .000001")
    ET.SubElement(b, "geom", type="sphere", size=".020")
    m = mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))
    d = mj.MjData(m)
    for _ in range(300):
        mj.mj_step(m, d)
    assert d.qpos[9] - d.qpos[2] == pytest.approx(0.024, abs=0.003)


def test_bullet_urdf(tmp_path):
    pytest.importorskip("robophysics")
    pb = pytest.importorskip("pybullet")
    client = pb.connect(pb.DIRECT)
    try:
        for name in ra.REFERENCES:
            m = ra.reference(name)
            path = tmp_path / f"{name}.urdf"
            ra.export(m, path)
            body = pb.loadURDF(str(path), useFixedBase=not m.movable, physicsClientId=client)
            assert pb.getNumJoints(body, physicsClientId=client) == len(m.joints)
            for i, j in enumerate(m.joints):
                info = pb.getJointInfo(body, i, physicsClientId=client)
                assert info[1].decode() == j.name
                assert info[9] == pytest.approx(j.travel)
            pb.removeBody(body, physicsClientId=client)
    finally:
        pb.disconnect(client)


def test_usd_stage(tmp_path):
    pytest.importorskip("robophysics")
    pytest.importorskip("pxr.Usd")
    from pxr import Usd, UsdGeom, UsdPhysics

    for name in ra.REFERENCES:
        model = ra.reference(name)
        path = tmp_path / f"{name}.usda"
        ra.export(model, path)
        stage = Usd.Stage.Open(str(path))
        assert UsdGeom.GetStageUpAxis(stage) == "Z"
        assert UsdGeom.GetStageMetersPerUnit(stage) == 1
        assert stage.GetDefaultPrim().GetName() == model.name
        bodies = [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)]
        assert len(bodies) == len(model.joints) + int(model.movable)
        for j in model.joints:
            prim = stage.GetPrimAtPath("/" + model.name + "/joint_" + j.name)
            schema = UsdPhysics.RevoluteJoint if j.pivot else UsdPhysics.PrismaticJoint
            upper = schema(prim).GetUpperLimitAttr().Get()
            assert upper == pytest.approx(np.degrees(j.travel) if j.pivot else j.travel, rel=1e-5)


def test_visual_import_and_glb(tmp_path):
    for dep in ("robographics", "trimesh", "PIL", "qrcode", "barcode"):
        pytest.importorskip(dep)
    for name in ra.REFERENCES:
        model = ra.reference(name)
        path = tmp_path / (name + ".glb")
        ra.export(model, path)
        assert ra.import_asset(path) == model
        imported = ra.import_mesh(path, name="prop", mass=0.35)
        lo, hi = imported.skin.bounds
        assert lo[2] == pytest.approx(0)
        np.testing.assert_allclose(imported.asset.bounds, [lo, hi], atol=1e-7)
        p = ra.Place("item", imported.asset, yaw=0.2)
        visuals = ra.Visuals([p], skins={"item": imported})
        assert visuals.scene.part_count == sum(p.visible for p in model.parts) + len(model.markings)
        assert set(visuals.labels) == {"item.body"}
