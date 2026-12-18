"""Nominal contact geometry for inspecting a hand without closing a servo loop."""

from dataclasses import replace
from math import radians, sin

import numpy as np

from ..machined import TURNINGS
from ..model import Finish, Part

_amber = Finish((245, 169, 52), 0.34)
_corundum = Finish((215, 68, 50), 0.29)
_turquoise = Finish((51, 159, 157), 0.42, 0.25)
_alloy = Finish((184, 192, 193), 0.32, 0.45)


def grasp_samples(hand):
    """Map preset names to stationary test parts in the hand's neutral frame.

    Each part touches the intended pads at that pose. Hold and lift forces
    are left to a downstream controller. Dimensions follow model.Part.
    """
    from .equipment import CONFIGURATIONS, HANDS
    from .mounting import DOWN

    if hand.asset.name in CONFIGURATIONS:
        _, tool = CONFIGURATIONS[hand.asset.name]
        standalone = HANDS[tool].build(tool)
        origin = hand.interaction_points()["mount"]
        offset = standalone.interaction_points()["mount"]
        # Both wrists face down at rest. Mirror the radial profile in Z,
        # reversing its winding to keep the outside of the part facing out.
        return {
            label: replace(
                part,
                center=tuple(origin + DOWN @ (part.center - offset)),
                profile=tuple((r, -z) for r, z in reversed(part.profile)),
            )
            for label, part in grasp_samples(standalone).items()
        }

    samples = {}

    def points(pose):
        return hand.interaction_points(hand.poses[pose])

    def midpoint(pose, *keys):
        p = points(pose)
        return np.mean([p[k + "_contact"] for k in keys], axis=0)

    def add(pose, name, center, size, finish):
        samples[pose] = Part(name, tuple(center), tuple(axis / 1000 for axis in size), finish)

    key = hand.asset.name
    if key in ("dexterous_left_hand", "dexterous_right_hand"):
        add("pinch", "gauge_ball", midpoint("pinch", "index", "thumb"), (12,), _amber)
    elif key == "precision_tweezers":
        from .tweezers import SAMPLES

        for pose, (name, size) in SAMPLES.items():
            add(
                pose,
                name,
                midpoint(pose, "left", "right"),
                size,
                {"wire": _amber, "chip": _turquoise, "bead": _corundum}.get(pose, _alloy),
            )
    elif key == "roller_feed_gripper":
        from .roller import OPERATIONS

        # The roller marks follow the tire, while the nip stays between the axes.
        center = midpoint("can", "left", "right")
        for pose, (opening, _, feed) in OPERATIONS.items():
            if opening == 0.003:
                add(pose, "feed_strip", center + [0, feed, 0], (3, 116, 40), _turquoise)
            else:
                add(pose, "test_cylinder", center, (opening * 500, 48), _amber)
    elif key == "internal_bore_gripper":
        from .bore import WORKPIECES

        for pose, name in WORKPIECES.items():
            center = midpoint(pose, "left", "right", "front", "rear")
            samples[pose] = replace(TURNINGS[name].surface(name), center=tuple(center))
    elif key == "servo_parallel_gripper":
        for pose, width in (("wide", 84), ("block", 32), ("offset", 32), ("thin", 6)):
            add(pose, "test_block", midpoint(pose, "left", "right"), (width, 40, 40), _turquoise)
    elif key == "three_finger_gripper":
        for pose, d in (("spread", 120), ("drum", 64), ("bottle", 44), ("cradle", 60)):
            center = midpoint(pose, "front", "right", "left")
            if pose == "cradle":
                center[2] -= 0.030 * sin(radians(32))
                add(pose, "gauge_ball", center, (d / 2,), _amber)
            else:
                add(pose, "test_cylinder", center, (d / 2, 32), _amber)
    elif key == "adaptive_fin_gripper":
        for pose, d in (("small_fruit", 64), ("tomato", 80), ("melon", 120), ("straight", 0)):
            center = np.mean([p for k, p in points(pose).items() if "_contact_" in k], axis=0)
            if d:
                add(pose, "gauge_ball", center, (d / 2,), _corundum if pose == "tomato" else _amber)
            else:
                add(pose, "test_block", center, (56, 48, 90), _alloy)
    elif key == "vacuum_array_gripper":
        for pose, width in (("compact", 120), ("span", 246), ("seal", 192)):
            center = np.mean([p for k, p in points(pose).items() if k.endswith("_seal")], axis=0)
            add(pose, "test_plate", center + [0, 0, 0.005], (width, 172, 10), _turquoise)
    return samples
