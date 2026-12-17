"""Reusable arrangements of independent catalog objects."""

import numpy as np

from .everyday import COLLECTIONS
from .fleet import FLEETS
from .guides import GROUPS as GUIDES
from .library import load
from .model import frame
from .mounts import GROUPS as MOUNTS
from .ranges import GROUPS
from .scene import Place

_LAYOUTS = {
    "butter_service": {
        "butter_dish": (0, 0, 0),
        "butter_stick": (0, 0, 8),
        "butter_hood": (0, 0, 8),
    },
    "bento": {
        "divided_bento": (0, 0, 0),
        "bento_cup": (58.5, 0, 4),
        "bento_lid": (0, 0, 55),
    },
    "steamer": {
        "steamer_pan": (0, 0, 0),
        "steamer_basket": (0, 0, 80),
        "steamer_lid": (0, 0, 140),
    },
    **{g.family: g.layout for g in (*COLLECTIONS, *GROUPS, *MOUNTS, *GUIDES, *FLEETS)},
}
SETS = tuple(_LAYOUTS)
DISPLAYS = tuple(g.family for g in (*GROUPS, *MOUNTS, *GUIDES, *FLEETS))


def place_set(name, center=(0, 0, 0), *, yaw=0.0, prefix=""):
    """Place a complete L1 set on a horizontal support. Center in metres, yaw in radians."""
    layout = _LAYOUTS[name]
    root = frame(center, yaw)
    return tuple(
        Place(
            prefix + key, load(key, fidelity="L1"), (root @ np.r_[np.array(xyz) / 1000, 1])[:3], yaw
        )
        for key, xyz in layout.items()
    )
