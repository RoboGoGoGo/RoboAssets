"""Closed plant geometry and a grounded, reachable harvest from a trellis to a lug."""

from itertools import pairwise

import numpy as np
import pytest

import roboassets as ra
from roboassets.horticulture import HORTICULTURE
from roboassets.robots import load_robot
from roboassets.robots.bodywork import casings, rotation, skin
from roboassets.surfaces import housing


@pytest.mark.parametrize("name", HORTICULTURE)
def test_horticulture(name):
    model = ra.load(name)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert model.bounds[0, 2] == pytest.approx(0)
    if not model.movable:
        ra.Place("surface", model).on("top", "probe", ra.load("table_tennis_ball"))
    pytest.importorskip("trimesh")
    panels = casings(name)
    for p in model.parts:
        profile = skin(p, panels.get(p.name))
        if not profile or profile.kind != "leaf":
            continue
        mesh = housing("leaf", profile.size, None, 0, angles=profile.angles)
        assert mesh.is_volume and mesh.is_watertight
        np.testing.assert_allclose(np.linalg.norm(mesh.vertex_normals, axis=1), 1, atol=1e-9)
        world = mesh.vertices @ rotation(profile.angles).T
        np.testing.assert_allclose([world.min(0), world.max(0)], [-p.half, p.half], atol=1e-9)


def test_harvest():
    layout = {p.name: p for p in ra.place_environment("tomato_greenhouse", robot="preset")}
    machine = layout["tomato_harvester"]
    robot = load_robot(machine.asset.name)
    load = layout["vine_tomato"]
    start = layout["tomato_trellis"].interaction_points()["pick_station"]
    end = layout["vented_produce_lug"].interaction_points()["landing"]
    np.testing.assert_allclose(load.center, start)
    poses = ra.room_poses("tomato_greenhouse", robot="preset")
    for q, move in zip(list(robot.poses.values())[1:], poses.values(), strict=True):
        held = move.get(load.name, np.eye(4))
        pos = (held @ load.root)[:3, 3]
        contacts = robot.interaction_points(q)
        for side, sign in (("left", -1), ("right", 1)):
            actual = machine.root @ np.r_[contacts[side + "_contact"], 1]
            target = pos + np.array([0, -sign * 0.04, 0.038])
            clearance = 0 if "left_finger" in q else -0.011 * sign
            np.testing.assert_allclose(actual[:3] - target, [0, clearance, 0], atol=1e-10)
        np.testing.assert_allclose(held[:3, :3], np.eye(3), atol=1e-10)
        if q in (robot.poses["place"], robot.poses["release"]):
            np.testing.assert_allclose(pos, end, atol=1e-10)
        else:
            assert pos[2] >= start[2] - 0.11


def test_harvester_linkages_clear_through_transfer():
    mj = pytest.importorskip("mujoco")
    robot = load_robot("tomato_harvester")
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    data = mj.MjData(model)
    for start, end in pairwise([{}, *robot.poses.values()]):
        for t in np.linspace(0, 1, 31):
            for j in robot.joints:
                data.joint(j.name).qpos[0] = (1 - t) * start.get(j.name, 0) + t * end.get(j.name, 0)
            mj.mj_forward(model, data)
            assert not np.any(data.contact.dist < -1e-6)
