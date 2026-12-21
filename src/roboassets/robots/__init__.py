"""Robot models and kinematic placement helpers."""

from dataclasses import replace

from .aerial import AERIAL
from .arms import ARMS
from .assistant import assistant
from .bore import bore_positions
from .charging import DOCKS, dock_robot
from .cleaning import CLEANING
from .crawler import tracked_crawler
from .delivery import ACCESSORIES, DELIVERY
from .delta import delta_positions
from .equipment import CONFIGURATIONS, HANDS, MOUNTS, equipped
from .fins import fin_positions
from .gauges import grasp_samples
from .grippers import gripper_positions
from .harvester import tomato_harvester
from .hexapod import survey_hexapod
from .humanoids import HUMANOIDS as BIPEDS
from .instruments import INSTALLED
from .kinematics import Robot
from .logistics import WAREHOUSE
from .mobile_duo import MOBILE_MANIPULATORS as DUO
from .motion import drive, wheel_angles
from .quadrupeds import LEGGED as QUADRUPEDS
from .reach import shelf_picker
from .roller import roller_positions
from .service import SERVICE
from .subsea import submersible
from .tweezers import tweezer_positions

__all__ = [
    "HANDS",
    "MOUNTS",
    "grasp_samples",
    "gripper_positions",
    "fin_positions",
    "tweezer_positions",
    "roller_positions",
    "bore_positions",
    "MARINE",
    "TRACKED",
    "delta_positions",
    "MOBILE_MANIPULATORS",
    "HUMANOIDS",
    "LEGGED",
    "AERIAL",
    "RIGS",
    "ROBOT_MODELS",
    "ROBOT_IDS",
    "Robot",
    "ARMS",
    "load_robot",
    "ACCESSORIES",
    "DELIVERY",
    "WAREHOUSE",
    "DOCKS",
    "dock_robot",
    "CLEANING",
    "SERVICE",
    "drive",
    "wheel_angles",
]


def load_robot(name, *, hand=None):
    """Build an articulated robot, optionally replacing a compatible wrist tool.

    MOUNTS[arm] maps each supported hand ID to its resolved assembly ID.
    The standard hand retains the arm ID and the room-specific poses.
    """
    if hand is not None:
        if name not in MOUNTS:
            raise ValueError(f"No interchangeable wrist for {name!r}")
        if hand not in MOUNTS[name]:
            raise ValueError(f"Unsupported hand {hand!r} on {name!r}")
        name = MOUNTS[name][hand]
    if name == "mobile_panda":
        from .mobile_panda import platform

        return platform().build(name)
    blueprint = equipped(name) if name in CONFIGURATIONS else RIGS[name]
    return blueprint.build(name)


def robot_design(name):
    if name == "mobile_panda":
        from .mobile_panda import platform

        return platform().design
    return equipped(name).design if name in CONFIGURATIONS else ROBOT_MODELS.get(name)


HUMANOIDS = {**BIPEDS, "wheeled_humanoid": assistant()}
MOBILE_MANIPULATORS = {
    **DUO,
    "tomato_harvester": tomato_harvester(),
    "shelf_picker_robot": shelf_picker(),
}
TRACKED = {"inspection_crawler": tracked_crawler()}
MARINE = {"inspection_rov": submersible()}
LEGGED = {**QUADRUPEDS, "survey_hexapod": survey_hexapod()}
RIGS = {
    **HANDS,
    **MARINE,
    **TRACKED,
    **ARMS,
    **AERIAL,
    **LEGGED,
    **HUMANOIDS,
    **MOBILE_MANIPULATORS,
}
ROBOT_MODELS = {
    **{name: b.design for name, b in RIGS.items()},
    **WAREHOUSE,
    **CLEANING,
    **SERVICE,
    **DELIVERY,
    **ACCESSORIES,
    **DOCKS,
}
ROBOT_IDS = frozenset(ROBOT_MODELS).difference(DOCKS, ACCESSORIES, HANDS)

for _name, _sensors in INSTALLED.items():
    _design = replace(ROBOT_MODELS[_name], sensors=_sensors)
    ROBOT_MODELS[_name] = _design
    if _name in RIGS:
        RIGS[_name] = replace(RIGS[_name], design=_design)
