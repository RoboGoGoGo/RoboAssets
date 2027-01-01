"""The movable scoops and the fixed-handle release share their stock geometry."""

import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.scoops import ANGLE, IDEALISK, SCOOPS, UPPFYLLD
from roboassets.collection.tool_contact import contact_mesh, shells
from roboassets.exchange import _glb
from roboassets.model_info import item_info

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def test_actuated_and_free_models_share_the_steel_pressings():
    pytest.importorskip("trimesh")
    free = ra.simulation_asset(IDEALISK)
    rig = ra.load(IDEALISK, fidelity="L2")
    assert free.movable and free.compound and not free.joints
    assert not rig.movable and rig.fidelity == "L2"
    assert _glb(free) == _glb(rig)
    assert ra.ggg.loads(ra.ggg.dumps(rig, inline=True)) == rig
    assert ra.ParallelGrip().bind(ra.surface_grasp(IDEALISK)).span == pytest.approx(0.0187)
    assert rig.joints[0].spring and rig.joints[0].pivot
    points = ra.Place("tool", rig).interaction_points()
    assert set(points) == {"thumb", "disc"}
    q = rig.joints[0].transform(ANGLE)
    for k, dz in [("disc", 0.00962), ("thumb", -0.00652)]:
        p = points[k]
        assert ((q @ np.r_[p, 1])[:3] - p)[2] == pytest.approx(dz, abs=0.00001)


def test_studio_lever_and_l2_download_have_the_same_parts_and_pose():
    data = json.loads((STUDIO / "data/tool-tests.json").read_text())[IDEALISK]
    rig = ra.load(IDEALISK, fidelity="L2")
    raw = (STUDIO / "public/tools" / (IDEALISK + ".ggg")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == data["sha256"]
    assert ra.ggg.loads(raw) == rig
    j = rig.joints[0]
    assert data["joint"] == {
        "name": j.name,
        "axis": list(j.axis),
        "pivot": list(j.pivot),
        "travel": j.travel,
        "members": [p.name for p in rig.parts if p.link == j.name and p.visible],
    }
    np.testing.assert_allclose(data["disc"], ra.Place("tool", rig).interaction_points()["disc"])
    assert data["samples"][0] == data["samples"][-1] == 0
    assert data["samples"][data["release"]] == 1


def test_six_moving_parts_clear_the_bowl_and_handle_through_full_travel():
    pytest.importorskip("fcl")
    tm = pytest.importorskip("trimesh")
    a = ra.load(IDEALISK, fidelity="L2")
    groups = {"fixed": [], "eject": []}
    meshes = shells(a)
    manager = tm.collision.CollisionManager()
    for p in a.parts:
        if not p.visible:
            continue
        v, f, *_ = meshes[p.name]
        m = tm.Trimesh(v + np.array(p.center), f, process=False)
        assert m.is_volume
        groups[p.link].append(m)
        if p.link == "fixed":
            manager.add_object(p.name, m)
    assert len(groups["eject"]) == 6
    # The running fit is intentional. Within each side of the pivot, every
    # shell must meet a neighbour and belong to a single connected set.
    for members in groups.values():
        group = members.copy()
        connected = tm.collision.CollisionManager()
        connected.add_object("base", group.pop())
        while group:
            piece = next((m for m in group if connected.min_distance_single(m) < 1e-7), None)
            assert piece is not None
            group.remove(piece)
            connected.add_object(str(len(group)), piece)
    for m in groups["eject"]:
        for q in np.linspace(0, ANGLE, 41):
            assert manager.min_distance_single(m, transform=a.joints[0].transform(q)) > 0.0002


@pytest.mark.parametrize("friction", [0.18, 1.0])
def test_native_press_under_load_and_spring_reset(friction):
    pytest.importorskip("robophysics")
    rig = ra.load(IDEALISK, fidelity="L2")
    b = ra.Asset(
        "ball",
        [ra.Part("probe", (0, 0, 0.018), (0.018,), rig.parts[0].finish, "body", 0.021, friction)],
    )
    w = ra.make_world(
        [ra.Place("tool", rig, (0, 0, 0.05)), ra.Place("probe", b, (0, -0.0789, 0.05288))],
        dt=0.0005,
    )

    def advance(effort):
        state = w.step({w.key("tool.eject", "effort"): effort}, steps=200)
        return state[w.key("tool.eject", "q")], state[w.key("probe.body", "position")][2]

    q0, z0 = advance(0)
    q1, z1 = advance(0.018)
    q2, z2 = advance(0.038)
    q, z = advance(0.048)
    assert q0 < q1 < q2 < q and q0 == pytest.approx(0) and q == pytest.approx(ANGLE)
    assert z0 < z1 < z2 < z and 0.0085 < z - z0 < 0.0097
    assert advance(0)[0] == pytest.approx(0)
    w.reset()
    np.testing.assert_allclose(advance(0), [q0, z0], atol=1e-10)


def test_mujoco_lever_carries_a_small_ball_and_returns(tmp_path):
    mj = pytest.importorskip("mujoco")
    rig = ra.load(IDEALISK, fidelity="L2")
    path = tmp_path / "lever.xml"
    report = ra.export(rig, path)
    assert not any("ejector" in note for note in report.losses)
    assert ra.import_asset(path) == rig
    r = ET.parse(path).getroot()
    ET.SubElement(r, "option", timestep=".0002", impratio="5", cone="elliptic")
    w = r.find("worldbody")
    probe = ET.SubElement(w, "body", name="probe", pos="0 -.0789 .02088")
    ET.SubElement(
        probe, "inertial", mass=".021", pos="0 0 0", diaginertia="2.72e-6 2.72e-6 2.72e-6"
    )
    ET.SubElement(probe, "freejoint", name="ball")
    ET.SubElement(
        probe,
        "geom",
        type="sphere",
        name="test",
        size=".018",
        friction="1 .0005 .0001",
        solref=".002 1",
        solimp=".97 .99 .0001",
        priority="2",
    )
    m = mj.MjModel.from_xml_string(ET.tostring(r, encoding="unicode"))
    spring = rig.joints[0].spring
    assert m.jnt_stiffness[0] == spring.stiffness
    assert m.qpos_spring[0] == spring.rest
    assert m.dof_damping[0] == rig.joints[0].damping + spring.damping
    d = mj.MjData(m)

    def advance(effort):
        d.ctrl[0] = effort
        mj.mj_step(m, d, 500)
        return d.qpos[0], d.qpos[3]

    _, z0 = advance(0)
    advance(0.018)
    advance(0.038)
    q, z = advance(0.048)
    assert abs(q - ANGLE) < 0.0004 and 0.0085 < z - z0 < 0.0097
    assert abs(advance(0)[0]) < 0.0004


def test_scoop_options_keep_their_material_and_operation():
    assert ra.models_for("ice_cream_scoop") == ra.variants_for("ice_cream_scoop") == SCOOPS
    assert ra.variants_for("ice_cream_scoop", grasp_mm=(0, 20)) == (IDEALISK,)
    assert ra.variants_for("ice_cream_scoop", max_mass_g=60) == (UPPFYLLD,)
    assert ra.variants_for("ice_cream_scoop", max_size_mm=(50, 200, 40)) == (UPPFYLLD,)
    for name, length, grams, span in [(IDEALISK, 210, 96, 18.7), (UPPFYLLD, 180, 48, 25.532)]:
        assert ra.load_variant("ice_cream_scoop", name, fidelity="L1") == ra.simulation_asset(name)
        info = ra.model_info(name)
        assert info["size_mm"][1] == length
        assert info["mass_g"] == grams
        assert info["grip_width_mm"] == span
        assert bool(info.get("mechanism")) == (name == IDEALISK)
    assert ra.model_info(UPPFYLLD)["materials"] == ["ABS plastic"]
    assert ra.model_info(IDEALISK)["mechanism"]["joint"] == "eject"


@pytest.mark.parametrize("name", SCOOPS)
def test_handle_and_bore_resize_with_the_movable_tool(name):
    a = ra.simulation_asset(name)
    stock = ra.model_info(name)
    for factor in (0.9, 1.0, 1.1):
        model = ra.customize(a, scale=factor)
        info = item_info(model)
        trial = ra.ParallelGrip().bind(model)
        assert trial.span * 1000 == pytest.approx(stock["grip_width_mm"] * factor, abs=0.001)
        assert trial.cycle()[280].height == pytest.approx(0.08, abs=1e-4)
        assert info["eye_mm"] == pytest.approx(stock["eye_mm"] * factor, abs=0.005)
        assert bool(info.get("mechanism")) == (name == IDEALISK and factor == 1)
        assert ("eject" in info["interactions"]) == bool(info.get("mechanism"))
        assert "scoop" in info["interactions"]


@pytest.mark.parametrize(
    "name,eye,y,z", [(IDEALISK, 0.097, -0.0789, 0.0214), (UPPFYLLD, 0.07665, -0.0576, 0.022)]
)
def test_open_eyes_and_cups_and_opposed_contact_points(name, eye, y, z):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    pytest.importorskip("rtree")
    a = ra.simulation_asset(name)
    peg = tm.creation.cylinder(0.003, 0.07).apply_translation([0, eye, 0.015])
    ball = tm.creation.icosphere(radius=0.017).apply_translation([0, y, z])
    points = np.asarray(ra.model_info(name)["grip_points_mm"]) * 0.001
    parts = []
    neighbors = tm.collision.CollisionManager()
    for p, (v, f, *_) in zip(a.parts[1:], shells(a).values(), strict=True):
        m = tm.Trimesh(v, f, process=False).apply_translation(p.center)
        assert m.is_volume and m.area_faces.min() > 1e-13
        parts.append(m)
        if p.name != a.sites[0].part:
            neighbors.add_object(p.name, m)
    for pt in points:
        pad = tm.creation.box([0.004, 0.012, 0.012])
        pad.apply_translation(pt + [0.002 * np.sign(pt[0]), 0, 0])
        assert neighbors.min_distance_single(pad) > 0.0024
    if name == UPPFYLLD:
        # One eye through two walls of the same tube.
        assert [m.euler_number for m in parts] == [2, -2]
        both = tm.collision.CollisionManager()
        both.add_object("cup", parts[0])
        assert both.in_collision_single(parts[1])
    physics = tm.Trimesh(*contact_mesh(name), process=False)
    assert all(p.is_volume and p.is_convex for p in physics.split(only_watertight=False))
    for mesh in (tm.util.concatenate(parts), physics):
        mgr = tm.collision.CollisionManager()
        mgr.add_object("tool", mesh)
        assert mgr.min_distance_single(peg) > 0.001
        assert mgr.min_distance_single(ball) > 0.00088
        assert np.max(mesh.nearest.on_surface(points)[1]) < 0.00001
