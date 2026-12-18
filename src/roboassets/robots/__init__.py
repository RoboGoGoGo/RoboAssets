"""Robot models and kinematic placement helpers."""

from .aerial import AERIAL
from .arms import ARMS
from .assistant import assistant
from .bore import bore_gripper, bore_positions
from .charging import DOCKS, dock_robot
from .cleaning import CLEANING
from .crawler import tracked_crawler
from .delivery import ACCESSORIES, DELIVERY
from .delta import delta_positions
from .fins import adaptive, fin_positions
from .gauges import grasp_samples
from .grippers import GRIPPERS, gripper_positions
from .hands import DEXTEROUS
from .harvester import tomato_harvester
from .hexapod import survey_hexapod
from .humanoids import HUMANOIDS as BIPEDS
from .kinematics import Robot
from .logistics import WAREHOUSE
from .mobile_duo import MOBILE_MANIPULATORS as DUO
from .motion import drive, wheel_angles
from .quadrupeds import LEGGED as QUADRUPEDS
from .reach import shelf_picker
from .roller import roller, roller_positions
from .service import SERVICE
from .subsea import submersible
from .tweezers import tweezer_positions, tweezers
from .vacuum import vacuum

__all__ = [
    "HANDS",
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


def load_robot(name):
    """Load the joint tree and the corresponding neutral assembly by robot ID."""
    return RIGS[name].build(name)


HUMANOIDS = {**BIPEDS, "wheeled_humanoid": assistant()}
MOBILE_MANIPULATORS = {
    **DUO,
    "tomato_harvester": tomato_harvester(),
    "shelf_picker_robot": shelf_picker(),
}
TRACKED = {"inspection_crawler": tracked_crawler()}
MARINE = {"inspection_rov": submersible()}
LEGGED = {**QUADRUPEDS, "survey_hexapod": survey_hexapod()}
HANDS = {
    **DEXTEROUS,
    "precision_tweezers": tweezers(),
    "roller_feed_gripper": roller(),
    "internal_bore_gripper": bore_gripper(),
    **GRIPPERS,
    "vacuum_array_gripper": vacuum(),
    "adaptive_fin_gripper": adaptive(),
}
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
