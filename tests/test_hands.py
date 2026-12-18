"""Mounting and physical contact checks on the standalone tool models."""

import numpy as np
import pytest

from roboassets.robots import HANDS, MOUNTS, ROBOT_IDS, fin_positions, gripper_positions, load_robot

_TOOLS = [*HANDS, *(key for options in MOUNTS.values() for key in options.values())]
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


@pytest.mark.parametrize("name", _TOOLS)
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
    if shape == "BORE":
        # Extrude the bore into the same set of tangent flats as the detailed
        # part. Reduce its radius by 50 microns to expose all pad contacts.
        radius, height, sides = size
        for i in range(sides):
            a = 2 * np.pi * i / sides
            r = radius + 0.001 - 0.00005
            body.add_geom(
                type=mj.mjtGeom.mjGEOM_BOX,
                size=[0.001, radius * np.tan(np.pi / sides), height / 2],
                name=f"target_{i}",
                pos=[r * np.cos(a), r * np.sin(a), 0],
                quat=[np.cos(a / 2), 0, 0, np.sin(a / 2)],
            )
    else:
        body.add_geom(type=getattr(mj.mjtGeom, "mjGEOM_" + shape), size=size, name="target")
    model = spec.compile()
    data = mj.MjData(model)
    for name, value in q.items():
        data.joint(name).qpos[0] = value
    mj.mj_forward(model, data)
    contacts = {}
    for (i, j), dist in zip(data.contact.geom, data.contact.dist, strict=True):
        pair = {model.geom(i).name, model.geom(j).name}
        if any(n.startswith("target") for n in pair):
            key = next(n for n in pair if not n.startswith("target"))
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


@pytest.mark.parametrize(("width", "dx"), [(0.004, 0), (0.032, 0.012), (0.067, -0.018), (0.112, 0)])
def test_parallel_caliper(width, dx):
    hand = load_robot("servo_parallel_gripper")
    q = gripper_positions(hand.asset.name, width, offset=dx)
    sites = hand.interaction_points(q)
    center = sites["mount"] + [dx, 0, 0.149]
    for side, sign in (("left", -1), ("right", 1)):
        np.testing.assert_allclose(
            sites[side + "_contact"], center + [sign * width / 2, 0, 0], atol=1e-12
        )
    contacts = _contacts(hand, q, center, "BOX", [width / 2 + 0.00005, 0.010, 0.014])
    assert contacts.keys() == {"contact_left_pad", "contact_right_pad"}


@pytest.mark.parametrize("diameter", [0.038, 0.044, 0.064, 0.100, 0.120])
def test_radial_caliper(diameter):
    hand = load_robot("three_finger_gripper")
    q = gripper_positions(hand.asset.name, diameter)
    sites = hand.interaction_points(q)
    pts = np.array([sites[k + "_contact"] for k in ("front", "left", "right")])
    center = pts.mean(0)
    np.testing.assert_allclose(center[:2], sites["mount"][:2], atol=1e-12)
    np.testing.assert_allclose(pts[:, 2], center[2])
    np.testing.assert_allclose(np.linalg.norm(pts - center, axis=1), diameter / 2)
    contacts = _contacts(hand, q, center, "CYLINDER", [diameter / 2 + 0.00005, 0.014, 0])
    assert contacts.keys() == {"contact_front_pad", "contact_right_pad", "contact_left_pad"}


def test_three_finger_cradle():
    hand = load_robot("three_finger_gripper")
    q = hand.poses["cradle"]
    sites = hand.interaction_points(q)
    ball = sites["mount"].copy()
    ball[2] = sites["front_contact"][2] - 0.030 * np.sin(np.radians(32))
    contacts = _contacts(hand, q, ball, "SPHERE", [0.03005, 0, 0])
    assert contacts == pytest.approx(
        {f"contact_{k}_pad": -0.00005 for k in ("front", "left", "right")}, abs=1e-9
    )


@pytest.mark.parametrize(
    ("name", "opening", "offset"),
    [
        ("servo_parallel_gripper", 0.113, 0),
        ("servo_parallel_gripper", 0.032, 0.020),
        ("servo_parallel_gripper", np.nan, 0),
        ("three_finger_gripper", 0.02, 0),
        ("three_finger_gripper", 0.07, 0.01),
        ("dexterous_right_hand", 0.024, 0),
    ],
)
def test_unreachable_openings(name, opening, offset):
    with pytest.raises(ValueError):
        gripper_positions(name, opening, offset=offset)


@pytest.mark.parametrize(
    ("pose", "span", "height"),
    [("compact", 0.056, 0.156), ("span", 0.180, 0.156), ("seal", 0.126, 0.148)],
)
def test_four_cup_plane(pose, span, height):
    hand = load_robot("vacuum_array_gripper")
    q = hand.poses[pose]
    sites = hand.interaction_points(q)
    origin = sites.pop("mount")
    seals = np.stack(list(sites.values())) - origin
    np.testing.assert_allclose(np.ptp(seals, axis=0), [span, 0.108, 0], atol=1e-12)
    np.testing.assert_allclose(seals[:, 2], height)
    center = origin + [0, 0, height + 0.005]
    contacts = _contacts(hand, q, center, "BOX", [span / 2 + 0.025, 0.08, 0.00505])
    assert contacts.keys() == {"contact_" + k.removesuffix("_seal") + "_cup" for k in sites}


def test_plunger_step():
    hand = load_robot("vacuum_array_gripper")
    sites = hand.interaction_points(hand.poses["step"])
    for row in ("front", "rear"):
        delta = sites["right_" + row + "_seal"] - sites["left_" + row + "_seal"]
        np.testing.assert_allclose(delta, [0.126, 0, 0.010], atol=1e-12)


@pytest.mark.parametrize("diameter", [0.06, 0.064, 0.08, 0.093, 0.105, 0.12])
def test_fins_conform_to_sphere(diameter):
    hand = load_robot("adaptive_fin_gripper")
    q = fin_positions(diameter)
    sites = hand.site_frames(q)
    points = [t[:3, 3] for k, t in sites.items() if "_contact_" in k]
    center = np.mean(points, axis=0)
    assert len(points) == 8
    targets = {}
    for key, sign in (("left", 1), ("right", -1)):
        for i in range(1, 5):
            site = sites[f"{key}_contact_{i}"]
            np.testing.assert_allclose(
                site[:3, 3] + sign * site[:3, 0] * diameter / 2, center, atol=1e-12
            )
            targets[f"contact_{key}_pad_{i}"] = -0.00005
    contacts = _contacts(hand, q, center, "SPHERE", [diameter / 2 + 0.00005, 0, 0])
    assert contacts == pytest.approx(targets, abs=1e-9)


def test_fin_limits():
    for size in (0.0599, 0.1201, np.nan):
        with pytest.raises(ValueError):
            fin_positions(size)


@pytest.mark.parametrize("name", _TOOLS)
def test_exported_sample_contacts(name):
    from roboassets.robots import grasp_samples

    hand = load_robot(name)
    examples = grasp_samples(hand)
    exported = hand.description()["samples"]
    assert examples.keys() == exported.keys()
    for label, obj in examples.items():
        assert exported[label]["center"] == obj.center
        assert exported[label]["size"] == obj.size
        kind = ("SPHERE", "CYLINDER", "BOX")[len(obj.size) - 1]
        dims = list(obj.size) + [0] * (3 - len(obj.size))
        if kind == "BOX":
            dims = [v / 2 for v in dims]
        elif kind == "CYLINDER":
            dims[1] /= 2
        dims[2 if obj.name == "test_plate" else 0] += 0.00005
        if obj.profile:
            from roboassets.machined import TURNINGS

            stock = TURNINGS[obj.name]
            profile = stock.surface(obj.name).profile
            if name not in HANDS:
                profile = tuple((r, -z) for r, z in reversed(profile))
            assert exported[label]["profile"] == obj.profile == profile
            kind = "BORE"
            dims = [stock.radius, obj.size[1], stock.radial.sides]
        contacts = _contacts(hand, hand.poses[label], obj.center, kind, dims)
        pads = {
            s.part for s in hand.asset.sites if "_contact" in s.name or s.name.endswith("_seal")
        }
        if label == "pinch":
            prefix = "" if name in HANDS else "tool_"
            pads = {prefix + "thumb_pad", prefix + "index_pad"}
        assert contacts.keys() == {"contact_" + k for k in pads}, label
        assert all(-0.000051 <= v < 0 for v in contacts.values()), label


@pytest.mark.parametrize("diameter", [0.032, 0.038, 0.046, 0.060, 0.075, 0.080])
def test_internal_bore(diameter):
    from roboassets.robots import bore_positions

    hand = load_robot("internal_bore_gripper")
    sites = hand.interaction_points(bore_positions(diameter))
    for key in ("left", "right", "rear", "front"):
        point = sites[key + "_contact"]
        assert np.linalg.norm((point - sites["mount"])[:2]) == pytest.approx(diameter / 2)
        assert point[2] == pytest.approx(0.125)
    with pytest.raises(ValueError):
        bore_positions(0.081)


@pytest.mark.parametrize(
    "opening,turn,feed",
    [(0.003, 0, 0.036), (0.065, np.pi / 2, 0), (0.096, -np.pi, 0), (0.002, 0, -0.050)],
)
def test_driven_contacts(opening, turn, feed):
    from roboassets.robots import roller_positions

    hand = load_robot("roller_feed_gripper")
    q = roller_positions(opening, turn=turn, feed=feed)
    # Measure the actual pitch radius from the tire circumference. The +X
    # material point on the left roll advances in +Y for a positive angle.
    for side, sign in (("left", -1), ("right", 1)):
        roll = next(j for j in hand.joints if j.name == side + "_roll")
        p = hand.interaction_points()[side + "_contact"]
        radius = abs(roll.origin[0] - p[0])
        assert -sign * q[roll.name] * radius == pytest.approx(feed + sign * opening * turn / 2)
        assert abs(roll.origin[0]) - q[side + "_carriage"] - radius == pytest.approx(opening / 2)


@pytest.mark.parametrize(
    "width,turn,feed", [(0.001, 0, 0), (0.08, 0.3, 0.01), (0.1, 0, 0), (0.04, 0, 0.2), (0.09, 5, 0)]
)
def test_unreachable_rolls(width, turn, feed):
    from roboassets.robots import roller_positions

    with pytest.raises(ValueError):
        roller_positions(width, turn=turn, feed=feed)


@pytest.mark.parametrize(
    "opening,dx", [(0.0005, 0), (0.001, 0), (0.005, 0.0015), (0.012, -0.002), (0.032, 0)]
)
def test_tweezer_faces(opening, dx):
    from roboassets.robots import tweezer_positions

    tool = load_robot("precision_tweezers")
    sites = tool.site_frames(tweezer_positions(opening, offset=dx))
    for side, s in (("left", -1), ("right", 1)):
        point = sites[side + "_contact"]
        np.testing.assert_allclose(point[:3, :3], np.eye(3), atol=1e-10)
        assert point[0, 3] == pytest.approx(dx + s * opening / 2, abs=1e-10)
    with pytest.raises(ValueError):
        tweezer_positions(0.005, offset=0.003)
