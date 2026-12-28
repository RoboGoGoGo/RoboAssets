"""Compatibility of the tool crib, mounted gripper and two transfer nests."""

from itertools import pairwise

import numpy as np
import pytest

import roboassets as ra
from roboassets.grasp_lab import GRASP_EQUIPMENT
from roboassets.robots import HANDS, load_robot


@pytest.mark.parametrize("name", GRASP_EQUIPMENT)
def test_lab_stock(name):
    a = ra.load(name)
    assert a.bounds[0, 2] == pytest.approx(0)
    assert ra.ggg.loads(ra.ggg.dumps(a, inline=True)) == a
    if not a.movable and not a.joints:
        ra.Place("unit", a).on("top", "ball", ra.load("table_tennis_ball"))


def test_measuring_stops():
    micrometer = ra.load("bench_micrometer")
    j = micrometer.joints[0]
    marks = ra.Place("meter", micrometer).interaction_points()
    np.testing.assert_allclose(marks["moving"] - marks["fixed"], [0.066, 0, 0], atol=1e-12)
    np.testing.assert_allclose(
        (j.transform(j.travel) @ np.r_[marks["moving"], 1])[:3], marks["fixed"]
    )
    gauge = ra.load("dial_comparator")
    j = gauge.joints[0]
    platen = next(p for p in gauge.parts if p.name == "platen")
    tip = ra.Place("dial", gauge).interaction_points()["touch"]
    assert tip[2] - j.travel == pytest.approx(platen.center[2] + platen.half[2])
    case = ra.load("instrument_case")
    j = case.joints[0]
    assert (j.transform(j.travel) @ np.r_[j.handle, 1])[2] > 0.30


def test_tool_crib_centers():
    places = ra.place_environment("gripper_lab", robot="preset")
    alignments = [
        p.interaction_points()["flange"] for p in places if p.asset.name == "wrist_tool_stand"
    ]
    assert len(alignments) == 6
    tools = [p for p in places if p.asset.name in HANDS]
    assert len(tools) == len(alignments)
    for tool in tools:
        point = tool.interaction_points()["mount"]
        nearest = np.linalg.norm(alignments - point, axis=1).argmin()
        np.testing.assert_allclose(alignments.pop(nearest), point, atol=1e-10)


def test_cylindrical_wrist_matches_standalone():
    arm = load_robot("cylindrical_robot")
    hand = load_robot("servo_parallel_gripper")
    flip = np.diag([-1, 1, -1, 1])
    center = np.linalg.inv(hand.site_frames()["mount"])
    for q in ({}, *arm.poses.values()):
        sites = arm.site_frames(q)
        mounted = sites["mount"] @ flip @ center
        fingers = {j.name: q.get(j.name, 0) for j in hand.joints}
        members = arm.part_poses(q)
        for name, t in hand.part_poses(fingers).items():
            np.testing.assert_allclose(
                (mounted @ t)[:3, 3], members["tool_" + name][:3, 3], atol=1e-12
            )
        for name, point in hand.interaction_points(fingers).items():
            np.testing.assert_allclose(
                (mounted @ np.r_[point, 1])[:3], sites[name][:3, 3], atol=1e-12
            )


def test_coupon_seats_square_in_both_nests():
    places = {p.name: p for p in ra.place_environment("gripper_lab", robot="preset")}
    part = places["grip_coupon"]
    arm = places["cylindrical_robot"]
    rig = load_robot(arm.asset.name)
    views = ra.room_poses("gripper_lab", robot="preset")
    for title, pose, nest in (
        ("Grip block", "grasp", "coupon_nest"),
        ("Seat block", "seat", "coupon_nest_2"),
    ):
        move = views[title].get(part.name, np.eye(4))
        np.testing.assert_allclose(move[:3, :3], np.eye(3), atol=1e-10)
        target = places[nest].interaction_points()["datum"]
        np.testing.assert_allclose((move @ part.root)[:3, 3], target, atol=1e-10)
        p = rig.interaction_points(rig.poses[pose])
        for side, other in (("left", "right"), ("right", "left")):
            jaw = arm.root @ np.r_[p[side + "_contact"], 1]
            coupon = move @ np.r_[part.interaction_points()[other], 1]
            np.testing.assert_allclose(jaw, coupon, atol=1e-10)
    np.testing.assert_allclose(views["Release"][part.name], views["Seat block"][part.name])


def test_transfer_trajectory_has_clearance():
    mj = pytest.importorskip("mujoco")
    arm = load_robot("cylindrical_robot")
    m = mj.MjModel.from_xml_string(arm.urdf().decode())
    d = mj.MjData(m)
    for start, end in pairwise([{}, *arm.poses.values()]):
        for t in np.linspace(0, 1, 17):
            for j in arm.joints:
                d.joint(j.name).qpos[0] = start.get(j.name, 0) * (1 - t) + end.get(j.name, 0) * t
            mj.mj_forward(m, d)
            assert (d.contact.dist >= -1e-6).all()
