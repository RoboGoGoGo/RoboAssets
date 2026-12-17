"""Regenerate the Panda reference with the optional sibling RoboPhysics package.

The derived file is distributed so importing roboassets only requires NumPy.
See src/roboassets/data/panda.NOTICE.txt for provenance and terms.
"""

import json
from pathlib import Path

import numpy as np
from robophysics.panda import EFFORT, HOME, dynamics, panda_model

# Map forward +X in the simulator to -Y in the catalog.
FRONT = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])


def _vector(values):
    return np.where(abs(values) < 1e-15, 0, values).round(15).tolist()


def reference():
    source = panda_model()
    arm = source.arm
    _, _, xyz, orientation = dynamics(arm, np.array(HOME), np.zeros(len(HOME)))
    xyz = xyz @ FRONT.T
    orientation = FRONT @ orientation
    groups = {"base": []}
    parent = {}
    owner = {0: "base"}
    for i in range(1, len(xyz)):
        j = arm.joint[i]
        group = owner[arm.parent[i]]
        if j >= 0:
            name = source.joint_names[j]
            groups[name] = []
            parent[name] = group
            group = name
        owner[i] = group
        groups[group].append(i)

    centers = xyz + np.einsum("ijk,ik->ij", orientation, arm.com)
    inertias = orientation @ arm.inertia @ orientation.transpose(0, 2, 1)
    joints = {}
    for j, name in enumerate(source.joint_names):
        bodies = groups[name]
        root = bodies[0]
        weights = arm.mass[bodies]
        center = np.average(centers[bodies], axis=0, weights=weights)
        delta = centers[bodies] - center
        moment = (delta.T * weights) @ delta
        inertia = inertias[bodies].sum(0) + np.eye(3) * np.trace(moment) - moment
        joints[name] = {
            "parent": parent[name],
            "type": "prismatic" if arm.slide[j] else "revolute",
            "origin": _vector(xyz[root]),
            "axis": _vector(orientation[root] @ arm.axis[j]),
            "home": HOME[j],
            "limits": source.limits[j].tolist(),
            "effort": float(EFFORT[j]),
            "mass": float(weights.sum()),
            "center": _vector(center),
            "tensor": _vector(inertia),
        }
    return {"base_mass": float(arm.mass[groups["base"]].sum()), "joints": joints}


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[1] / "src/roboassets/data/panda.json"
    output.write_text(json.dumps(reference(), allow_nan=False, indent=2) + "\n")
