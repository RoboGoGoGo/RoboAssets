"""In-room display poses are relative to the immutable room export."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.model import frame
from roboassets.room_poses import _HANDLING, _TRAVEL


def _boxes(p):
    r = p.root[:3, :3]
    shapes = [m for m in p.asset.parts if m.visible or (m.collision and not p.asset.movable)]
    return np.array([r @ m.center + p.center for m in shapes]), np.array(
        [abs(r) @ m.half for m in shapes]
    )


@pytest.mark.parametrize("name", ra.ENVIRONMENTS)
def test_pose_nodes(name):
    places = ra.place_environment(name, robot="preset")
    valid = {p.name for p in places}
    valid.update(f"{p.name}.{part.name}" for p in places for part in p.asset.parts if part.visible)
    robots = {p.name for p in places if p.asset.name in ra.robots.ROBOT_IDS}
    poses = ra.room_poses(name, robot="preset")
    assert poses
    for title, changes in poses.items():
        assert title and changes and changes.keys() <= valid
        moved = {node.split(".")[0] for node in changes}
        if title in ("Open refrigerator", "Open freezer"):
            assert moved == {"refrigerator"}
        elif title == "Open cabinets":
            assert moved == {p.name for p in places if p.asset.name == "cabinet"}
        else:
            assert robots <= moved
        matrices = np.array(list(changes.values()))
        rotation = matrices[:, :3, :3]
        np.testing.assert_allclose(
            rotation.transpose(0, 2, 1) @ rotation,
            np.broadcast_to(np.eye(3), rotation.shape),
            atol=1e-8,
        )
        np.testing.assert_allclose(np.linalg.det(rotation), 1)
        assert (matrices[:, 3] == [0, 0, 0, 1]).all()
        assert not np.allclose(matrices, np.eye(4))


@pytest.mark.parametrize("name", _TRAVEL)
def test_cart_loads_and_path(name):
    places = ra.place_environment(name, robot="preset")
    floor = places[0]
    (pose,) = ra.room_poses(name, robot="preset").values()
    delta = next(iter(pose.values()))[:3, 3]
    assert np.count_nonzero(abs(delta) > 1e-9) == 1
    shapes = {p.name: _boxes(p) for p in places}
    for key, matrix in pose.items():
        np.testing.assert_allclose(matrix, frame(delta))
        c, h = shapes[key]
        assert np.all(c + delta - h >= floor.bounds[0] - 1e-8)
        assert np.all((c + delta + h)[:, :2] <= floor.bounds[1, :2] + 1e-8)
        # The exact swept envelope of one straight, axis-aligned move.
        c, h = c + delta / 2, h + abs(delta) / 2
        for other in shapes.keys() - pose.keys():
            x, j = shapes[other]
            depth = h[:, None] + j - abs(c[:, None] - x)
            assert not (depth > 1e-7).all(2).any(), (key, other)


@pytest.mark.parametrize("name", _HANDLING)
def test_load_follows_gripper(name):
    cargo, start, site, sequence = _HANDLING[name]
    places = {p.name: p for p in ra.place_environment(name, robot="preset")}
    unit = next(p for p in places.values() if p.asset.name in ra.robots.ROBOT_IDS)
    rig = ra.robots.load_robot(unit.asset.name)
    member = next(s.part for s in rig.asset.sites if s.name == site)
    poses = list(ra.room_poses(name, robot="preset").values())
    part = unit.name + "." + member

    def relative(move):
        head = unit.root @ move.get(part, np.eye(4))
        load = move.get(cargo, np.eye(4)) @ places[cargo].root
        return np.linalg.inv(head) @ load

    contact = [key for _, key in sequence].index(start)
    assert all(cargo not in pose for pose in poses[: contact + 1])
    assert poses[contact + 1][cargo][2, 3] > 0
    for changed in poses[contact + 1 :]:
        np.testing.assert_allclose(relative(changed), relative(poses[contact]), atol=1e-9)


def test_rounded_feet_stay_on_floor_in_mesh():
    from io import BytesIO

    from roboassets.exchange import _glb

    trimesh = pytest.importorskip("trimesh")
    dog = ra.load("robot_dog")
    scene = trimesh.load_scene(BytesIO(_glb(dog)), file_type="glb", process=False)
    for pose in ra.room_poses("studio_lounge", robot="preset").values():
        for part in dog.parts:
            if not part.name.endswith("_foot"):
                continue
            matrix, geometry = scene.graph[part.name]
            vertices = trimesh.transform_points(scene.geometry[geometry].vertices, matrix)
            native = vertices[:, [0, 2, 1]] * [1, -1, 1]
            root = pose.get(dog.name, np.eye(4))
            offset = pose.get(dog.name + "." + part.name, np.eye(4))
            posed = trimesh.transform_points(native, root @ offset)
            # The triangulated fillet lies just inside the analytic surface.
            assert -1e-7 <= posed[:, 2].min() <= 0.00025


def test_walker_foothold():
    room = {p.name: p for p in ra.place_environment("terrain_lab", robot="preset")}
    walker, step = room["survey_hexapod"], room["foothold_step"]
    foot = next(p for p in walker.asset.parts if p.name == "front_right_foot")
    point = np.r_[np.subtract(foot.center, (0, 0, foot.half[2])), 1]
    for title, pose in ra.room_poses("terrain_lab", robot="preset").items():
        root = walker.root @ pose.get("survey_hexapod.front_right_foot", frame())
        sole = (root @ point)[:3]
        if title in ("Clear step", "Step up"):
            np.testing.assert_allclose(root[2, :3], [0, 0, 1], atol=1e-10)
            pad = next(p for p in step.asset.parts if p.name == "top")
            half = abs(root[:2, :3]) @ foot.half
            assert np.all(abs(sole[:2] - step.center[:2]) + half < pad.half[:2])
            assert sole[2] == pytest.approx(
                step.bounds[1, 2] + (0.018 if title == "Clear step" else 0)
            )
        # Every other pad stays on or above the floor in the same world frame.
        for part in walker.asset.parts:
            if part.name.endswith("_foot"):
                t = walker.root @ pose.get(walker.name + "." + part.name, frame())
                assert (t @ np.r_[part.center, 1])[2] >= abs(t[2, :3]) @ part.half - 1e-8
