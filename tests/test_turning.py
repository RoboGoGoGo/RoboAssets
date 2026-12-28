"""Bore insertion, arm to chuck handoff and room fixture fit."""

from itertools import pairwise

import numpy as np
import pytest

import roboassets as ra
from roboassets.exchange import portable_shapes
from roboassets.turning import TURNING


def _layout():
    return {p.name: p for p in ra.place_environment("turning_cell", robot="preset")}


@pytest.mark.parametrize("key", TURNING)
def test_turning_gear(key):
    unit = ra.load(key)
    assert unit.bounds[0, 2] == pytest.approx(0)
    assert ra.ggg.loads(ra.ggg.dumps(unit, inline=True)) == unit


def test_seat_and_clamp():
    places = _layout()
    arm = places["polar_loading_robot"]
    lathe = places["independent_lathe_chuck"]
    work = places["flanged_bronze_bushing"]
    rig = ra.robots.load_robot(arm.name)
    views = ra.room_poses("turning_cell", robot="preset")
    assert list(views) == ["Insert", "Expand", "Lift", "Tilt", "Align", "Seat", "Clamp"]
    for (title, changes), key in zip(
        views.items(),
        ("insert", "grasp", "lift", "swing", "line_up", "seat", "release"),
        strict=True,
    ):
        stock = changes.get(work.name, np.eye(4)) @ work.root
        relative = np.linalg.inv(stock) @ arm.root
        points = rig.interaction_points(rig.poses[key])
        touch = np.stack(
            [(relative @ np.r_[v, 1])[:3] for k, v in points.items() if k.endswith("_contact")]
        )
        np.testing.assert_allclose(touch.mean(0), [0, 0, 0.015], atol=1e-10)
        np.testing.assert_allclose(
            np.linalg.norm(touch[:, :2], axis=1),
            0.016 if title in ("Insert", "Clamp") else 0.018,
            atol=1e-10,
        )
    # The bushing's local Z axis now lies along the spindle's +X axis.
    seat = views["Seat"][work.name] @ work.root
    np.testing.assert_allclose(seat[:3, 2], [1, 0, 0], atol=1e-10)
    np.testing.assert_allclose(seat[:3, 3], np.add(lathe.center, [0, 0, 0.17]), atol=1e-10)
    np.testing.assert_allclose(views["Clamp"][work.name] @ work.root, seat, atol=1e-10)
    for site in lathe.asset.sites:
        move = views["Clamp"][lathe.name + "." + site.part]
        p = lathe.interaction_points()[site.name]
        local = np.linalg.inv(seat) @ move @ np.r_[p, 1]
        # The flat section of the turned bushing has a 46 mm OD.
        assert 0.001 < local[2] < 0.023
        assert np.linalg.norm(local[:2]) == pytest.approx(0.023, abs=1e-10)
        assert lathe.name + "." + site.part not in views["Seat"]


def test_grasp_trajectory():
    """Sweep the moving loads and fixture surfaces, including the four traveling jaws."""
    mj = pytest.importorskip("mujoco", minversion="3.3")
    group = _layout()
    arm = group["polar_loading_robot"]
    rig = ra.robots.load_robot(arm.name)
    local = np.linalg.inv(arm.root)
    spec = mj.MjSpec.from_string(rig.urdf().decode())
    jaws = {}
    for name in (
        "independent_lathe_chuck",
        "lathe_bed",
        "spindle_headstock",
        "indexing_turret",
        "lathe_splashback",
        "stock_carousel",
        "bushing_nest",
    ):
        p = group[name]
        links = {"fixed": spec.worldbody}
        for j in p.asset.joints:
            if name == "independent_lathe_chuck":
                jaws[j.name] = j
                links[j.name] = spec.worldbody.add_body(name=j.name, mocap=True)
            else:
                links[j.name] = spec.worldbody
        np.testing.assert_allclose((local @ p.root)[:3, :3], np.eye(3), atol=1e-10)
        for part in p.asset.parts:
            if part.collision:
                pos = (local @ p.root @ np.r_[part.center, 1])[:3]
                links[part.link].add_geom(
                    name=name + "." + part.name, type=mj.mjtGeom.mjGEOM_BOX, pos=pos, size=part.half
                )
    # A free body allows contacts with both the tool and static machine.
    piece = group["flanged_bronze_bushing"]
    body = spec.worldbody.add_body(name="load")
    body.add_freejoint(name="workpiece")
    for part, contact, _, angles in portable_shapes(piece.asset, piece.asset.parts):
        if contact:
            a = angles[2]
            body.add_geom(
                name=part.name,
                type=mj.mjtGeom.mjGEOM_BOX,
                size=part.half,
                pos=part.center,
                quat=[np.cos(a / 2), 0, 0, np.sin(a / 2)],
            )
    model = spec.compile()
    model.opt.ccd_tolerance = 1e-12
    model.opt.ccd_iterations = 300
    data = mj.MjData(model)
    reference = rig.site_frames(rig.poses["grasp"])["mount"]
    delta = np.linalg.inv(reference) @ local @ piece.root
    for before, after in pairwise(
        [None, "insert", "grasp", "lift", "swing", "line_up", "seat", "release"]
    ):
        a, b = rig.poses.get(before, {}), rig.poses[after]
        for t in np.linspace(0, 1, 31):
            q = {j.name: (1 - t) * a.get(j.name, 0) + t * b.get(j.name, 0) for j in rig.joints}
            for key, x in q.items():
                data.joint(key).qpos[0] = x
            if after == "release":
                for k, j in jaws.items():
                    data.mocap_pos[model.body(k).mocapid[0]] = j.transform(j.travel * t)[:3, 3]
            pose = (
                local @ piece.root
                if after in ("insert", "grasp")
                else rig.site_frames(q)["mount"] @ delta
            )
            work = data.joint("workpiece").qpos
            work[:3] = pose[:3, 3]
            mj.mju_mat2Quat(work[3:], pose[:3, :3].copy().flatten())
            mj.mj_forward(model, data)
            assert (data.contact.dist >= -1e-7).all(), (before, after, t, data.contact.dist.min())


def test_stock_and_rack_datums():
    from roboassets.toolroom import POCKETS, TOOLS
    from roboassets.turning import POCKET, TABLE

    placed = _layout()
    for i, key in enumerate(TOOLS):
        rack = placed["toolholder_rack"]
        seat = placed[key].interaction_points()["seat"]
        np.testing.assert_allclose(
            seat, np.add(rack.center, (POCKETS[i] / 1000, 0, 0.101)), atol=1e-10
        )
    center = placed["stock_carousel"].center
    for suffix in ("", "_2", "_3", "_4"):
        nest = placed["bushing_nest" + suffix]
        work = placed["flanged_bronze_bushing" + suffix]
        assert np.linalg.norm(np.subtract(nest.center[:2], center[:2])) == pytest.approx(0.25)
        np.testing.assert_allclose(
            work.center, (*nest.center[:2], (TABLE + POCKET) / 1000), atol=1e-10
        )
    for p in placed.values():
        if p.asset.name in ra.robots.HANDS:
            mount = p.interaction_points()["mount"]
            assert any(
                np.allclose(q.interaction_points()["flange"], mount)
                for q in placed.values()
                if q.asset.name == "wrist_tool_stand"
            )


def test_independent_controls():
    pytest.importorskip("robophysics")
    for name, n in (
        ("independent_lathe_chuck", 4),
        ("cnc_operator_station", 2),
        ("stock_carousel", 1),
        ("indexing_turret", 1),
        ("dial_bore_gauge", 1),
    ):
        model = ra.load(name)
        assert len(model.joints) == n
        world = ra.make_world([ra.Place("rig", model)])
        state = world.step(
            {world.key("rig." + j.name, "effort"): 30 for j in model.joints}, steps=160
        )
        for j in model.joints:
            assert state[world.key("rig." + j.name, "q")] == pytest.approx(j.travel, abs=1e-8)
