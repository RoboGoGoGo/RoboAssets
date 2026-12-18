"""Supported wrist assemblies. Alternate tools are recipes outside the model index."""

from dataclasses import replace
from functools import lru_cache

from .bore import bore_gripper
from .cylindrical import cylindrical
from .fins import adaptive
from .grippers import GRIPPERS
from .hands import DEXTEROUS
from .polar import polar
from .roller import roller
from .tweezers import tweezers
from .vacuum import vacuum

HANDS = {
    **DEXTEROUS,
    "precision_tweezers": tweezers(),
    "roller_feed_gripper": roller(),
    "internal_bore_gripper": bore_gripper(),
    **GRIPPERS,
    "vacuum_array_gripper": vacuum(),
    "adaptive_fin_gripper": adaptive(),
}

_WRISTS = {
    "cylindrical_robot": (cylindrical, "servo_parallel_gripper"),
    "polar_loading_robot": (polar, "internal_bore_gripper"),
}
# Resolve both directions without guessing from an arbitrary asset's name.
MOUNTS = {
    arm: {hand: arm if hand == standard else f"{arm}_with_{hand}" for hand in HANDS}
    for arm, (_, standard) in _WRISTS.items()
}
CONFIGURATIONS = {key: (arm, hand) for arm, tools in MOUNTS.items() for hand, key in tools.items()}


@lru_cache(maxsize=len(CONFIGURATIONS))
def equipped(name):
    arm, hand = CONFIGURATIONS[name]
    build, standard = _WRISTS[arm]
    tool = HANDS[hand]
    # Only the standard hand is matched to the workpiece in the furnished room.
    # Hand presets are in SI units and apply directly at the neutral wrist.
    rig = build(tool, standard=hand == standard)
    return replace(rig, poses=rig.poses + tool.poses)
