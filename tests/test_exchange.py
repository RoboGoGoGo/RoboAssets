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


def test_golf_ball_recesses_preserve_spherical_contact(tmp_path):
    tm = pytest.importorskip("trimesh")
    for name in ("golf_ball", "table_tennis_ball"):
        model = ra.load(name)
        (proxy,) = (p for p in model.parts if p.collision)
        (radius,) = proxy.size
        path = tmp_path / f"{name}.glb"
        ra.export(model, path)
        scene = tm.load_scene(path, process=False)
        _, key = scene.graph["ball"]
        shell = scene.geometry[key]
        assert shell.is_volume
        np.testing.assert_allclose(shell.extents, 2 * radius, atol=1e-8)
        radii = np.linalg.norm(shell.vertices, axis=1)
        assert radii.max() == pytest.approx(radius)
        if name == "golf_ball":
            assert radii.min() == pytest.approx(0.989 * radius)
            assert np.count_nonzero(radii < 0.995 * radius) > 1000
            with pytest.raises(ValueError, match="dimples"):
                ra.export(model, tmp_path / "golf_ball.xml", strict=True)
        else:
            np.testing.assert_allclose(radii, radius, atol=1e-8)
            np.testing.assert_allclose(shell.vertex_normals, shell.vertices / radius, atol=1e-6)


@pytest.mark.parametrize(
    "name",
    [
        "sencha_cup_82mm",
        "tomato_punnet_148mm",
        "flanged_bronze_bushing",
        "phone",
        "table_tennis_ball",
    ],
)
def test_curved_parts_ship_normals(name):
    # A loader can silently synthesize normals. Check the file itself.
    pytest.importorskip("trimesh")
    from roboassets.exchange import _glb

    glb = _glb(ra.load(name))
    header = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
    checked = 0
    for mesh in header["meshes"]:
        if mesh["name"].startswith("print."):
            continue
        for primitive in mesh["primitives"]:
            attrs = primitive["attributes"]
            count = header["accessors"][attrs["POSITION"]]["count"]
            if count == 8:  # Plain boxes use flat shading.
                continue
            normals = header["accessors"][attrs["NORMAL"]]
            assert normals["count"] == count
            checked += 1
    assert checked


@pytest.mark.parametrize("sides", [12, 48])
def test_revolved_sharp_bore_and_outer_wall(sides):
    tm = pytest.importorskip("trimesh")
    from roboassets.surfaces import revolved

    inner, outer, h = 0.006, 0.012, 0.004
    section = ((inner, -h), (outer, -h), (outer, h), (inner, h), (inner, -h))
    points, faces, normals = revolved(section, sides)
    mesh = tm.Trimesh(points, faces, process=False)
    assert mesh.is_volume and mesh.euler_number == 0
    assert mesh.volume == pytest.approx(
        sides * np.sin(2 * np.pi / sides) * h * (outer**2 - inner**2)
    )
    np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1.0)
    # Check the vertical walls right up to the shoulder and the flat rim.
    for radius, sign in ((outer, 1), (inner, -1)):
        wall = np.isclose(np.linalg.norm(points[:, :2], axis=1), radius) & (abs(points[:, 2]) < h)
        assert wall.sum() == sides * 2
        np.testing.assert_allclose(normals[wall, :2], sign * points[wall, :2] / radius, atol=1e-9)
    rim = np.isclose(points[:, 2], h) & (normals[:, 2] == 1)
    assert rim.sum() == sides * 2


def test_bullet_hollow_mug(tmp_path):
    pytest.importorskip("robophysics")
    pb = pytest.importorskip("pybullet")
    client = pb.connect(pb.DIRECT)
    try:
        path = tmp_path / "mug.urdf"
        ra.export(ra.reference("mug"), path)
        pb.loadURDF(str(path), useFixedBase=True, physicsClientId=client)
        pb.setGravity(0, 0, -9.81, physicsClientId=client)
        sphere = pb.createCollisionShape(pb.GEOM_SPHERE, radius=0.02, physicsClientId=client)
        ball = pb.createMultiBody(0.003, sphere, basePosition=[0, 0, 0.14], physicsClientId=client)
        for _ in range(240):
            pb.stepSimulation(physicsClientId=client)
        position, _ = pb.getBasePositionAndOrientation(ball, physicsClientId=client)
        assert position[2] == pytest.approx(0.024, abs=0.003)
        pb.resetBaseVelocity(ball, [0, 1, 0], physicsClientId=client)
        for _ in range(80):
            pb.stepSimulation(physicsClientId=client)
        position, _ = pb.getBasePositionAndOrientation(ball, physicsClientId=client)
        assert np.linalg.norm(position[:2]) < 0.025
        assert position[2] == pytest.approx(0.024, abs=0.003)
    finally:
        pb.disconnect(client)


def test_segmented_contacts(tmp_path):
    pytest.importorskip("robophysics")
    model = ra.load("bowl", fidelity="L1")
    for ext in ("urdf", "sdf"):
        path = tmp_path / ("bowl." + ext)
        ra.export(model, path)
        data = ET.parse(path)
        walls = data.findall(".//collision/geometry/box")
        assert len(walls) == model.radial.sides * (len(model.radial.sections) - 1)
        assert len(data.findall(".//collision/geometry/cylinder")) == 1
        assert len(data.findall(".//visual/geometry/box")) == len(walls)
        model2 = ra.reference("wrench")
        ra.export(model2, path)
        assert len(ET.parse(path).findall(".//collision/geometry/box")) == sum(
            p.visible for p in model2.parts
        )


def test_usd_tapered_bowl(tmp_path):
    pytest.importorskip("robophysics")
    pytest.importorskip("pxr.Usd")
    from pxr import Usd, UsdGeom, UsdPhysics

    model = ra.load("bowl", fidelity="L1")
    path = tmp_path / "bowl.usda"
    ra.export(model, path)
    stage = Usd.Stage.Open(str(path))
    contacts = [p for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI)]
    assert len(contacts) == 1 + model.radial.sides * (len(model.radial.sections) - 1)
    wall = next(p for p in contacts if p.GetName() == "contact_radial_wall_0_0")
    transform = np.array(UsdGeom.Xformable(wall).GetLocalTransformation())
    assert transform[2, 0] > 0 and transform[2, 2] > 0
