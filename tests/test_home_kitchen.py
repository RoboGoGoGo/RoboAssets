"""Check the independent room bodies, fixture travel and Panda mounting frames."""

import json
from itertools import combinations, pairwise
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pytest
from test_robot_rooms import _boxes, _overlap

import roboassets as ra
from roboassets.robots.mobile_panda import MOUNT


def test_room_support_and_drive():
    places = ra.home_kitchen()
    floor, *rest = places
    assert len({p.name for p in places}) == len(places)
    (robot,) = [p for p in places if "left_axle" in p.interaction_points()]
    assert robot.asset.name == "mobile_panda"
    assert ra.load("mobile_panda") == robot.asset
    supported = {floor.name}
    boxes = {p.name: _boxes(p) for p in places}
    for p in rest:
        assert (p.bounds[0] >= floor.bounds[0] - 1e-9).all()
        assert (p.bounds[1, :2] <= floor.bounds[1, :2] + 1e-9).all()
    for a, b in combinations(boxes, 2):
        overlap = _overlap(boxes[a], boxes[b])
        assert not (overlap > 1e-8).all(axis=2).any(), (a, b)
        contact = (overlap[:, :, :2] > 1e-8).all(2) & (abs(overlap[:, :, 2]) <= 1e-8)
        left = boxes[a][0][:, None, 2]
        right = boxes[b][0][:, 2]
        if (contact & (left > right)).any():
            supported.add(a)
        if (contact & (right > left)).any():
            supported.add(b)
    assert supported == boxes.keys()
    dock, q = ra.mug_approach()["At counter"]
    moved = ra.robots.drive(robot, q["left_wheel"], q["right_wheel"])
    np.testing.assert_allclose(moved.root, dock.root)
    np.testing.assert_allclose(np.subtract(dock.center, robot.center), [0, 0.42, 0], atol=1e-12)


def _obstacles(places, exclude):
    blocks = []
    owners = []
    for p in places[1:]:
        if p.name != exclude:
            blocks.append(_boxes(p))
            owners.extend([p.name] * len(blocks[-1][0]))
    return *map(np.concatenate, zip(*blocks, strict=True)), np.array(owners)


def _hits(obstacles, rotation, center, half):
    # Compare projections on the world and moving box axes. For a hinge
    # around a room axis this covers all separating directions.
    c, h, names = obstacles
    near = np.all(abs(center - c) < h + abs(rotation) @ half - 1e-6, axis=1)
    if not near.any():
        return set()
    contacts = np.all(
        abs((center - c[near]) @ rotation) < h[near] @ abs(rotation) + half - 1e-6, axis=1
    )
    return set(names[near][contacts])


def test_individual_fixture_sweeps():
    places = ra.home_kitchen()
    for p in places:
        if not p.asset.joints:
            continue
        obstacles = _obstacles(places, p.name)
        for j in p.asset.joints:
            parts = [b for b in p.asset.parts if b.link == j.name]
            for t in np.linspace(0, j.travel, 35):
                matrix = p.root @ j.transform(t)
                rot = matrix[:3, :3]
                for b in parts:
                    hits = _hits(obstacles, rot, rot @ b.center + matrix[:3, 3], b.half)
                    assert not hits, (p.name, j.name, hits)


def test_approach_and_contacts():
    places = ra.home_kitchen()
    model = ra.robots.load_robot("mobile_panda")
    fixed = ra.robots.load_robot("panda_arm")
    for axis, ref in zip(model.joints[3:], fixed.joints, strict=True):
        assert (axis.name, axis.axis, axis.lower, axis.upper, axis.reference, axis.mass) == (
            ref.name,
            ref.axis,
            ref.lower,
            ref.upper,
            ref.reference,
            ref.mass,
        )
        shift = np.array(MOUNT) + [0, model.interaction_points()["left_axle"][1], 0]
        np.testing.assert_allclose(axis.origin, ref.origin + shift)
        np.testing.assert_allclose(axis.inertial.center, ref.inertial.center + shift)
    steps = ra.mug_approach()
    obstacles = _obstacles(places, model.asset.name)
    for (p0, q0), (p1, q1) in pairwise(steps.values()):
        for t in np.linspace(0, 1, 30):
            q = {k: (1 - t) * q0.get(k, 0) + t * q1.get(k, 0) for k in q0.keys() | q1.keys()}
            tf = model.part_poses(q)
            root = (1 - t) * p0.root + t * p1.root
            for b in model.asset.parts:
                if not b.visible:
                    continue
                m = root @ tf[b.name]
                hits = _hits(obstacles, m[:3, :3], m[:3, 3], b.half)
                if hits:
                    assert hits == {"cortado_mug"} and b.name in ("left_pad", "right_pad")
    dock, q = steps["Grasp pose"]
    points = model.interaction_points(q)
    mug = next(p for p in places if p.name == "cortado_mug")
    for side in ("left", "right"):
        xyz = dock.root @ np.r_[points[side + "_contact"], 1]
        np.testing.assert_allclose(xyz[:3], mug.interaction_points()[side + "_side"], atol=1e-9)


def test_kitchen_package():
    path = Path(__file__).resolve().parents[1] / "studio/public/home_kitchen.zip"
    with ZipFile(path) as z:
        assert z.testzip() is None
        rows = json.loads(z.read("index.json"))["sets"]["home_kitchen"]
        for p, row in zip(ra.home_kitchen(), rows, strict=True):
            assert row["name"] == p.name and row["asset"] == p.asset.name
            assert p.asset == ra.ggg.loads(z.read("objects/" + p.asset.name + ".ggg"))
            assert list(p.center) == row["center"] and row["yaw"] == p.yaw
        rig = ra.robots.load_robot("mobile_panda")
        assert rig == ra.robots.Robot.from_description(
            rig.asset, json.loads(z.read("robot/mobile_panda.json"))
        )
        assert z.read("robot/mobile_panda.urdf") == rig.urdf()
        assert len(ElementTree.fromstring(rig.urdf()).findall("joint")) == 12
        assert z.read("sets/home_kitchen.glb").startswith(b"glTF")


def test_kitchen_settles():
    pytest.importorskip("robophysics")
    places = ra.home_kitchen()
    world = ra.make_world(places, dt=0.002)
    start = world.observe()
    final = world.step(steps=120)
    for p in places:
        if p.asset.movable:
            k = world.key(p.name + ".body", "position")
            np.testing.assert_allclose(final[k], start[k], atol=0.0005, err_msg=p.name)


def test_urdf_clearance():
    mj = pytest.importorskip("mujoco")
    robot = ra.robots.load_robot("mobile_panda")
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    data = mj.MjData(model)

    def check(q):
        for axis in robot.joints:
            data.joint(axis.name).qpos[0] = q.get(axis.name, 0)
        mj.mj_forward(model, data)
        for hit in data.contact:
            assert hit.dist >= -1e-6, [model.geom(i).name for i in hit.geom]

    for height in np.linspace(0, 0.34, 35):
        check({"torso": height})
    for (_, q0), (_, q1) in pairwise(ra.mug_approach().values()):
        for t in np.linspace(0, 1, 41):
            check({k: (1 - t) * q0.get(k, 0) + t * q1.get(k, 0) for k in q0.keys() | q1.keys()})
