"""Exercise the adapted concept against the pinned RoboGoGoGo robot."""

from hashlib import sha256
from math import pi

import numpy as np
import pytest

from roboassets.model import frame
from roboassets.robots import load_robot
from roboassets.robots.mobile_duo import source_urdf


def test_reference_robot():
    assert (
        sha256(source_urdf()).hexdigest()
        == "8f341d7b058c084be05f6736407fc5b213fde6022e4e839ef8d3d29545792469"
    )
    duo = load_robot("rg_mobile_duo")
    assert len(duo.joints) == 31
    assert duo.asset.movable
    assert sum(j.mass for j in duo.joints) == pytest.approx(94.38600720417871)
    assert duo.source_positions()["left_waist_joint"] == 1.2
    for key, q in (("low", (1.05, -2.1, 1.05)), ("reach", (0.7, -0.8, 0.1))):
        source = duo.source_positions(duo.poses[key])
        np.testing.assert_allclose(
            [source[f"torso_{joint}_joint"] for joint in ("lower", "upper", "pitch")], q
        )
    sites = duo.interaction_points()
    assert sites["left_head_camera"][0] - sites["right_head_camera"][0] == pytest.approx(0.064)
    for side in ("left", "right"):
        delta = duo.interaction_points(duo.poses["advance"])[side + "_tool"] - sites[side + "_tool"]
        np.testing.assert_allclose(delta, [0, -0.28, 0], atol=1e-10)


def test_source_link_frames_and_camera_mounts():
    mj = pytest.importorskip("mujoco")
    duo = load_robot("rg_mobile_duo")
    # Evaluate the source's fixed drive mounts independently. Import-time
    # fusion can change the centers of nested fixed links in some readers.
    source_xml = (
        source_urdf()
        .decode()
        .replace("</robot>", '<mujoco><compiler fusestatic="false"/></mujoco></robot>')
    )
    model = mj.MjModel.from_xml_string(source_xml)
    data = mj.MjData(model)
    exported = mj.MjModel.from_xml_string(duo.urdf().decode())
    state = mj.MjData(exported)
    # Source X forward -> asset -Y forward, then translate to the footprint center.
    convert = frame(duo.joints[0].origin, -pi / 2)
    assert model.nq == len(duo.joints)
    rng = np.random.default_rng(570)
    perturbed = {j.name: rng.uniform(max(-0.2, j.lower), min(0.2, j.upper)) for j in duo.joints}
    for q in ({}, *duo.poses.values(), perturbed):
        for key, value in duo.source_positions(q).items():
            data.joint(key).qpos[0] = value
            state.joint(key).qpos[0] = q.get(key, 0)
        mj.mj_forward(model, data)
        mj.mj_forward(exported, state)

        # Independently check the full articulated mass matrix in matching joint order.
        def matrix(m, d):
            dense = np.zeros((m.nv, m.nv))
            for i, vec in enumerate(np.eye(m.nv)):
                mj.mj_mulM(m, d, dense[i], vec)
            indices = [m.joint(j.name).dofadr.item() for j in duo.joints]
            return dense[np.ix_(indices, indices)]

        np.testing.assert_allclose(matrix(model, data), matrix(exported, state), atol=2e-7)
        sites = duo.interaction_points(q)
        poses = duo.transforms(q)
        for j in duo.joints:
            source = model.joint(j.name)
            pose = poses[j.name]
            np.testing.assert_allclose(
                (poses[j.parent] @ np.r_[j.origin, 1])[:3],
                (convert @ np.r_[data.xanchor[source.id], 1])[:3],
                atol=1e-9,
            )
            np.testing.assert_allclose(
                pose[:3, :3] @ j.axis, convert[:3, :3] @ data.xaxis[source.id], atol=1e-9
            )
        for side, sign in (("left", 1), ("right", -1)):
            for key, body, offset in (
                ("_tool", side + "_tool_roll", [0.13, 0, 0]),
                ("_wrist_camera", side + "_tool_roll", [0.13, 0, 0.08]),
                ("_head_camera", "head", [0.105, 0.032 * sign, 0]),
            ):
                source = data.body(body)
                xyz = source.xpos + source.xmat.reshape(3, 3) @ offset
                np.testing.assert_allclose(
                    sites[side + key], (convert @ np.r_[xyz, 1])[:3], atol=1e-9
                )
