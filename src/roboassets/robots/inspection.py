"""A fixed pan/tilt inspection head for surveying furnished workspaces."""

from ..model import Asset, Finish, Part
from ..sensors import CameraMount, ImuMount
from .kinematics import Axis, Robot


def inspection_head():
    """Mount at the tilt pivot. The camera looks down +X in the neutral pose."""
    slate = Finish((32, 49, 67), metal=0.4)
    teal = Finish((19, 157, 149), metal=0.35)
    shell = Finish((217, 229, 237), metal=0.25)
    asset = Asset(
        "inspection_head",
        (
            Part("plate", (0, 0, 0.15), (0.2, 0.2, 0.034), slate, round_axis="z"),
            Part("motor", (0, 0, 0.108), (0.128, 0.128, 0.06), teal, round_axis="z"),
            Part("left", (0, -0.063, 0.045), (0.05, 0.018, 0.13), shell, bevel=0.006),
            Part("right", (0, 0.063, 0.045), (0.05, 0.018, 0.13), shell, bevel=0.006),
            Part("housing", (0, 0, 0), (0.10, 0.105, 0.077), shell, bevel=0.014),
            Part("lens", (0.062, 0, 0), (0.034, 0.062, 0.062), slate, round_axis="x"),
        ),
        sensors=(
            CameraMount(
                "inspection", "tilt", (0.081, 0, 0), (1, 0, 0), (0, 0, 1), 58, on_link=True
            ),
            ImuMount("tilt", on_link=True),
        ),
    )
    return Robot(
        asset,
        0.38,
        (
            Axis(
                "pan",
                "base",
                "revolute",
                (0, 0, 1),
                (0, 0, 0),
                -3.14,
                3.14,
                0.28,
                3,
                2,
                ("motor", "left", "right"),
            ),
            Axis(
                "tilt",
                "pan",
                "revolute",
                (0, 1, 0),
                (0, 0, 0),
                -0.2,
                1.58,
                0.26,
                2,
                2,
                ("housing", "lens"),
            ),
        ),
        {},
    )
