"""Panda reference, slider geometry and interchange with the sibling simulator."""

import numpy as np
import pytest

from roboassets.robots import load_robot


def test_mobile_panda_hub_and_column_clearances():
    robot = load_robot("mobile_panda")
    parts = {p.name: p for p in robot.asset.parts}
    for side in ("left", "right"):
        cap, stripe = (parts[f"{side}_wheel_{index}"] for index in (3, 4))
        wheel = next(j for j in robot.joints if j.name == side + "_wheel")
        assert {cap.name, stripe.name} <= set(wheel.members)
        delta = np.abs(np.subtract(cap.center, stripe.center))
        assert delta[0] == pytest.approx(cap.half[0] + stripe.half[0])
        assert np.linalg.norm(delta[1:] + stripe.half[1:]) < cap.half[1]

    post = parts["torso_0"]
    lift = next(j for j in robot.joints if j.name == "torso")
    for index in range(54, 58):
        guide = parts[f"chassis_base_{index}"]
        delta = np.abs(np.subtract(guide.center, post.center))
        assert max(delta[:2] - post.half[:2] - guide.half[:2]) == pytest.approx(0.00025)
        # The post still spans the guide at both travel limits.
        assert post.center[2] + post.half[2] + lift.lower > guide.center[2] + guide.half[2]
        assert post.center[2] - post.half[2] + lift.upper < guide.center[2] - guide.half[2]


def test_mobile_panda_simultaneous_lift_and_wheel_travel():
    mj = pytest.importorskip("mujoco")
    robot = load_robot("mobile_panda")
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    data = mj.MjData(model)
    for t in np.linspace(0, 1, 171):
        data.joint("torso").qpos[0] = 0.34 * t
        data.joint("left_wheel").qpos[0] = 2 * np.pi * t
        data.joint("right_wheel").qpos[0] = -2 * np.pi * t
        mj.mj_forward(model, data)
        assert all(data.contact.dist >= -1e-6)


def test_panda_parallel_jaw():
    p = load_robot("panda_arm")
    assert list(p.source_positions().values()) == pytest.approx(
        [0, -np.pi / 4, 0, -3 * np.pi / 4, 0, np.pi / 2, np.pi / 4, 0.038, -0.038]
    )
    for width in (0, 0.032, 0.064, 0.08):
        q = p.from_source({"finger_joint1": width / 2, "finger_joint2": -width / 2})
        sites = p.interaction_points(q)
        assert np.linalg.norm(sites["left_contact"] - sites["right_contact"]) == pytest.approx(
            width, abs=1e-12
        )
    for pose, x, z in (
        ("grasp", -0.16, 0.058),
        ("lift", -0.16, 0.217),
        ("carry", 0, 0.235),
        ("lower", 0.16, 0.217),
        ("serve", 0.16, 0.058),
    ):
        sites = p.interaction_points(p.poses[pose])
        np.testing.assert_allclose(sites["wrist"], [x, -0.46, z + 0.0934], atol=1e-11)
        for side, d in (("left", -0.032), ("right", 0.032)):
            np.testing.assert_allclose(sites[side + "_contact"], [x + d, -0.46, z], atol=1e-11)


def test_panda_matches_robophysics():
    panda = pytest.importorskip("robophysics.panda")
    mj = pytest.importorskip("mujoco")
    front = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])
    source = panda.panda_model()
    p = load_robot("panda_arm")
    model = mj.MjModel.from_xml_string(p.urdf().decode())
    data = mj.MjData(model)
    assert tuple(j.name for j in p.joints) == source.joint_names
    for j, limits, effort in zip(p.joints, source.limits, panda.EFFORT, strict=True):
        np.testing.assert_allclose(np.array([j.lower, j.upper]) + j.reference, limits)
        assert j.effort == effort
    rng = np.random.default_rng(315)
    samples = [np.array(list(p.source_positions(q).values())) for q in ({}, *p.poses.values())]
    samples.extend(rng.uniform(*source.limits.T, (12, 9)))
    for original in samples:
        q = p.from_source(dict(zip(source.joint_names, original, strict=True)))
        m, bias, x, R = panda.dynamics(source.arm, original, np.zeros(9))
        x, R = x @ front.T, front @ R
        sites = p.interaction_points(q)
        np.testing.assert_allclose(
            sites["wrist"], x[source.body_names.index("right_hand")], atol=1e-12
        )
        for side in ("left", "right"):
            i = source.body_names.index(side + "finger")
            np.testing.assert_allclose(
                sites[side + "_contact"], x[i] + 0.041 * R[i, :, 2], atol=1e-12
            )
        for key, value in q.items():
            data.joint(key).qpos[0] = value
        mj.mj_forward(model, data)
        mass = np.empty_like(m)
        for i, v in enumerate(np.eye(9)):
            mj.mj_mulM(model, data, mass[i], v)
        indices = [model.joint(key).dofadr.item() for key in source.joint_names]
        # The reference slider motors have a reflected inertia term. URDF
        # carries only the rigid link inertia, including welded fingertips.
        np.testing.assert_allclose(
            mass[np.ix_(indices, indices)], m - np.diag(source.arm.armature), atol=2e-7
        )
        np.testing.assert_allclose(data.qfrc_bias[indices], bias, atol=1e-9)


def test_espresso_bar_transfer():
    import roboassets as ra

    places = {p.name: p for p in ra.place_environment("espresso_bar", robot="preset")}
    tool = places["panda_arm"]
    mug = places["cortado_mug"]
    arm = load_robot(tool.asset.name)
    touch = mug.interaction_points()
    poses = ra.room_poses("espresso_bar", robot="preset")
    coaster = [places[k].interaction_points()["seat"] for k in ("cork_coaster", "cork_coaster_2")]
    np.testing.assert_allclose(mug.center, coaster[0], atol=1e-12)
    np.testing.assert_allclose(coaster[1] - coaster[0], [0.32, 0, 0], atol=1e-12)
    assert len(poses) == len(arm.poses) == 6
    for (title, motion), q in zip(poses.items(), arm.poses.values(), strict=True):
        move = motion.get(mug.name, np.eye(4))
        np.testing.assert_allclose(move[:3, :3], np.eye(3), atol=1e-10)
        position = (move @ mug.root)[:3, 3]
        if title in ("Serve", "Release"):
            np.testing.assert_allclose(position, coaster[1], atol=1e-10)
        elif title != "Grasp":
            assert position[2] - coaster[0][2] >= 0.1589
        pads = arm.interaction_points(q)
        for side, sign in (("left", -1), ("right", 1)):
            point = tool.root @ np.r_[pads[side + "_contact"], 1]
            surface = move @ np.r_[touch[side + "_side"], 1]
            separation = sign * 0.006 if title == "Release" else 0
            np.testing.assert_allclose(point - surface, [separation, 0, 0, 0], atol=1e-10)
