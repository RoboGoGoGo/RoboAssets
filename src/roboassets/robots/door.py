"""Hinge-mounted single-axis door operator with a rubber roller and arm camera."""

from ..model import Asset, Finish, Part
from ..sensors import CameraMount, ForceMount
from .kinematics import Axis, Robot


def door_operator():
    """The positive sweep is clockwise about the local Z axis. The roller contacts +X leaves."""
    ink = Finish((37, 54, 72), metal=0.35)
    alloy = Finish((200, 213, 221), metal=0.7)
    teal = Finish((18, 167, 151), metal=0.35)
    parts = (
        Part(
            "housing",
            (-0.046, 0.052, 0.089),
            (0.16, 0.135, 0.13),
            ink,
            bevel=0.018,
            collision=False,
        ),
        Part("crank", (0, 0.058, 0), (0.035, 0.116, 0.035), alloy, collision=False),
        Part("shaft", (0, 0, 0.024), (0.034, 0.034, 0.054), teal, round_axis="z", collision=False),
        Part("hub", (0, 0.115, 0.01), (0.081, 0.081, 0.10), teal, round_axis="z", collision=False),
        Part("rail", (0.305, 0.116, 0), (0.65, 0.044, 0.044), alloy, bevel=0.006, collision=False),
        Part("bracket", (0.6, 0.116, -0.048), (0.05, 0.053, 0.095), teal, collision=False),
        Part("roller", (0.6, 0.090, -0.117), (0.07, 0.07, 0.07), ink, round_axis="z", friction=0.4),
        Part(
            "camera", (0.23, 0.151, -0.01), (0.065, 0.05, 0.048), ink, bevel=0.004, collision=False
        ),
    )
    asset = Asset(
        "door_operator",
        parts,
        sensors=(
            CameraMount(
                "arm",
                "sweep",
                (0.26, 0.16, -0.042),
                (0.60, 0.09, -0.18),
                (0, 0, 1),
                68,
                on_link=True,
            ),
            ForceMount("roller"),
        ),
    )
    sweep = Axis(
        "sweep",
        "base",
        "revolute",
        (0, 0, -1),
        (0, 0, 0),
        0,
        1.58,
        2.4,
        55,
        2.5,
        ("crank", "shaft", "hub", "rail", "bracket", "roller", "camera"),
    )
    return Robot(asset, 4.0, (sweep,), {})
