"""RG Mobile Duo, adapted from the RoboGoGoGo reference robot.

The bundled URDF is unmodified. See data/mobile_dual_arm.NOTICE.txt.
The reference uses X forward, Y left. In the catalog the robot faces -Y,
and joint displacements start at the original Standing configuration.
"""

from collections import defaultdict
from importlib.resources import files
from math import pi
from xml.etree import ElementTree as ET

import numpy as np

from ..construction import Design
from ..model import frame
from .bodywork import rotation
from .duo_shell import bodywork
from .hardware import pin
from .kinematics import Axis, Blueprint, Inertial

_POSTURES = {
    "standing": (0.15, -0.30, 0.15),
    "low": (1.05, -2.10, 1.05),
    "reach": (0.70, -0.80, 0.10),
}
_TORSO = ("torso_lower_joint", "torso_upper_joint", "torso_pitch_joint")


def source_urdf():
    """Return the original standalone URDF, including all fixed actuator links."""
    return files("roboassets").joinpath("data/mobile_dual_arm.urdf").read_bytes()


def _home():
    q = dict(zip(_TORSO, _POSTURES["standing"], strict=True))
    for side in ("left", "right"):
        for name, value in (("waist", 1.2), ("elbow", -1.35), ("wrist_pitch", 0.15)):
            q[f"{side}_{name}_joint"] = value
    return q


def _examples():
    poses = []
    for name in ("low", "reach"):
        poses.append(
            (
                name,
                tuple(
                    (joint, a - b)
                    for joint, a, b in zip(
                        _TORSO, _POSTURES[name], _POSTURES["standing"], strict=True
                    )
                ),
            )
        )
    poses.append(
        (
            "inspect",
            (
                ("torso_yaw_joint", 0.35),
                ("head_pan_joint", -0.2),
                ("head_pitch_joint", 0.32),
                ("right_waist_joint", -0.45),
                ("right_elbow_joint", -0.32),
                ("right_wrist_pitch_joint", 0.42),
                ("left_wrist_roll_joint", -0.45),
            ),
        )
    )
    # A short straight translation with a corresponding tyre rotation.
    poses.append(
        (
            "advance",
            (
                ("base_x_joint", 0.28),
                *(
                    (f"{end}_{side}_wheel_joint", 2.0)
                    for end in ("front", "rear")
                    for side in ("left", "right")
                ),
            ),
        )
    )
    return tuple(poses)


def _vec(element, attribute):
    return np.fromstring(element.get(attribute, "0 0 0"), sep=" ")


def _origin(element):
    orig = element.find("origin")
    pose = frame(_vec(orig, "xyz"))
    pose[:3, :3] = rotation(_vec(orig, "rpy"))
    return pose


def _mass(link, pose):
    inertial = link.find("inertial")
    pose = pose @ _origin(inertial)
    rot = pose[:3, :3]
    data = inertial.find("inertia")
    tensor = np.array(
        [[float(data.get("i" + "".join(sorted([i, j])))) for j in "xyz"] for i in "xyz"]
    )
    return float(inertial.find("mass").get("value")), pose[:3, 3], rot @ tensor @ rot.T


def _combine(parts):
    """Fold fixed housings, tools and drive masses into their parent via parallel axes."""
    kg = sum(m for m, _, _ in parts)
    center = sum(m * xyz for m, xyz, _ in parts) / kg
    tensor = np.zeros((3, 3))
    for m, xyz, matrix in parts:
        offset = xyz - center
        tensor += matrix + m * (np.eye(3) * (offset @ offset) - np.outer(offset, offset))
    return kg, center, tensor


def _duo():
    source = ET.fromstring(source_urdf())
    links = {link.get("name"): link for link in source.findall("link")}
    children = defaultdict(list)
    for joint in source.findall("joint"):
        children[joint.find("parent").get("link")].append(joint)

    home = _home()
    masses, members = defaultdict(list), defaultdict(list)
    drives = []

    def visit(body, parent, pose):
        for j in children[body]:
            key = parent
            child = j.find("child").get("link")
            local = pose @ _origin(j)
            if j.get("type") != "fixed":
                key = j.get("name")
                axis = _vec(j.find("axis"), "xyz")
                q = home.get(key, 0)
                drives.append((key, parent, j, local[:3, :3] @ axis, local[:3, 3], q))
                # In the original Standing pose only pitch axes have nonzero values.
                if q:
                    if tuple(axis) != (0, 1, 0):
                        raise ValueError(f"Unexpected home axis for {key}")
                    local[:3, :3] = local[:3, :3] @ rotation((0, q, 0))
            masses[key].append(_mass(links[child], local))
            members[key].extend(bodywork(child, local))
            visit(child, key, local)

    visit("world", "base", frame(yaw=-pi / 2))
    blocks = tuple(b for group in members.values() for b in group)
    # Same floor and footprint centering as Design.build on a free asset.
    centers = np.array([b.center for b in blocks])
    half = np.array([b.size for b in blocks]) / 2
    lo, hi = (centers - half).min(0), (centers + half).max(0)
    shift = (lo + hi) / 2
    shift[2] = lo[2]
    axes = []
    for name, parent, j, direction, origin, q in drives:
        kg, center, matrix = _combine(masses[name])
        lower, upper, effort, speed = (
            float(j.find("limit").get(k)) for k in ("lower", "upper", "effort", "velocity")
        )
        # Continuous source wheels use the supplied finite preview span in Studio.
        kind = "prismatic" if j.get("type") == "prismatic" else "revolute"
        axes.append(
            Axis(
                name,
                parent,
                kind,
                tuple(direction.tolist()),
                tuple((origin - shift).tolist()),
                lower - q,
                upper - q,
                kg,
                effort,
                speed,
                tuple(b.name for b in members[name]),
                q,
                Inertial(tuple((center - shift).tolist()), tuple(map(tuple, matrix.tolist()))),
            )
        )
    sites = (
        pin("drive", "cross_member", "drive steer", (0, 0, 0)),
        pin("left_tool", "left_flange", "reach grasp", (0, -1, 0)),
        pin("right_tool", "right_flange", "reach grasp", (0, -1, 0)),
        *(
            pin(f"{side}_{mount}_camera", f"{side}_{mount}_lens", "inspect", (0, 0, 0))
            for side in ("left", "right")
            for mount in ("head", "wrist")
        ),
    )
    design = Design(
        "mobile_manipulators",
        "workshop",
        ("drive", "steer", "reach", "grasp", "inspect"),
        sum(a.mass for a in axes) * 1000,
        blocks,
        (),
        None,
        sites,
    )
    return Blueprint(design, 0.0, tuple(axes), _examples())


MOBILE_MANIPULATORS = {"rg_mobile_duo": _duo()}
