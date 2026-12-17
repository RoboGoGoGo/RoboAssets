"""Mounting and physical contact checks on the standalone tool models."""

import numpy as np
import pytest

from roboassets.robots import HANDS, ROBOT_IDS, load_robot

_DEXTEROUS = ("dexterous_right_hand", "dexterous_left_hand")


@pytest.mark.parametrize("name", HANDS)
def test_end_effector_mount(name):
    assert name not in ROBOT_IDS
    hand = load_robot(name)
    mount = hand.site_frames()["mount"]
    assert mount[2, 3] == pytest.approx(0)
    wrist = np.array([[0, 1, 0, 0.53], [1, 0, 0, -0.067], [0, 0, -1, 1.25], [0, 0, 0, 1]])
    base = wrist @ np.linalg.inv(mount)
    flange = base @ hand.part_poses()["mount"]
    np.testing.assert_allclose(flange[:3, 3], [0.53, -0.067, 1.2475])
    for q in hand.poses.values():
        np.testing.assert_allclose(base @ hand.site_frames(q)["mount"], wrist)


@pytest.mark.parametrize("name", HANDS)
def test_approach_poses(name):
    """Straight joint interpolation from home must leave the fingers clear."""
    mj = pytest.importorskip("mujoco")
    hand = load_robot(name)
    m = mj.MjModel.from_xml_string(hand.urdf().decode())
    d = mj.MjData(m)
    for label, q in hand.poses.items():
        for t in np.linspace(0, 1, 25):
            for a in hand.joints:
                d.joint(a.name).qpos[0] = q.get(a.name, 0) * t
            mj.mj_forward(m, d)
            assert all(d.contact.dist > -1e-6), (label, t)


def test_palms_mirror_about_the_wrist():
    right, left = map(load_robot, _DEXTEROUS)
    assert len(left.joints) == len(right.joints) == 20
    assert set(left.poses) == {"spread", "pinch", "point", "wrap", "hook"}
    assert left.poses == right.poses
    mirror = np.diag([-1, 1, 1, 1])
    for q in ({}, *right.poses.values()):
        r, mirrored = right.site_frames(q), left.site_frames(q)
        for key in r:
            np.testing.assert_allclose(
                mirror @ np.linalg.inv(r["mount"]) @ r[key] @ mirror,
                np.linalg.inv(mirrored["mount"]) @ mirrored[key],
                atol=1e-12,
            )


def _contacts(hand, q, center, shape, size):
    """Insert a free gauge in the exported URDF and measure the colliding pairs."""
    mj = pytest.importorskip("mujoco", minversion="3.2.0")
    spec = mj.MjSpec.from_string(hand.urdf().decode())
    body = spec.worldbody.add_body(name="gauge", pos=center)
    body.add_freejoint()
    body.add_geom(type=getattr(mj.mjtGeom, "mjGEOM_" + shape), size=size, name="target")
    model = spec.compile()
    data = mj.MjData(model)
    for name, value in q.items():
        data.joint(name).qpos[0] = value
    mj.mj_forward(model, data)
    contacts = {}
    for (i, j), dist in zip(data.contact.geom, data.contact.dist, strict=True):
        pair = {model.geom(i).name, model.geom(j).name}
        if "target" in pair:
            key = (pair - {"target"}).pop()
            contacts[key] = min(contacts.get(key, 0), dist)
    return contacts


@pytest.mark.parametrize(("name", "side"), list(zip(_DEXTEROUS, [1, -1], strict=True)))
def test_opposed_pinch(name, side):
    hand = load_robot(name)
    q = hand.poses["pinch"]
    sites = hand.site_frames(q)
    thumb = sites["thumb_contact"]
    finger = sites["index_contact"]
    center = thumb[:3, 3] + side * 0.012 * thumb[:3, 0]
    np.testing.assert_allclose(center, finger[:3, 3] - 0.012 * finger[:3, 1], atol=1e-9)
    np.testing.assert_allclose(side * thumb[:3, 0], finger[:3, 1], atol=1e-9)
    # Increase the 24 mm diameter by 0.1 mm to get two measurable contacts.
    assert _contacts(hand, q, center, "SPHERE", [0.01205, 0, 0]) == pytest.approx(
        {"contact_index_pad": -0.00005, "contact_thumb_pad": -0.00005}, abs=1e-9
    )
