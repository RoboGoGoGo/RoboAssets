"""Export the native Panda sensor frames and the checked kitchen reach for Studio."""

import json
from pathlib import Path

import numpy as np

from roboassets.cameras import camera_mounts
from roboassets.robots import load_robot

TARGET = Path(__file__).resolve().parents[1] / "studio/data/panda-cameras.json"


def profile():
    robot = load_robot("mobile_panda")
    raised = {"torso": 0.2024}
    grasp = {**robot.poses["grasp"], **raised}
    lift = robot.poses["lift"]
    opened = {"finger_joint1": 0, "finger_joint2": 0}
    poses = {
        "Parked": {},
        "Docked": {},
        "Raised": raised,
        "Above mug": {**lift, "torso": lift["torso"] + 0.0144, **opened},
        "Aligned": {**grasp, **opened},
        "Grasp": grasp,
    }
    # Native +Z up to Studio +Y up. Mesh vertices are expressed at rest.
    basis = np.eye(4)
    basis[1:3, 1:3] = [[0, 1], [-1, 0]]
    frames = {}
    for label, q in poses.items():
        frames[label] = {}
        for key, m in robot.transforms(q).items():
            if not np.allclose(m, np.eye(4)):
                frames[label][key] = (basis @ m @ basis.T).round(10).flatten().tolist()
    mounts = {}
    for cam in camera_mounts(robot.asset):
        site = next(s for s in robot.asset.sites if s.name == cam.site)
        anchor = basis @ cam.site_frame(robot.asset)

        def point(v, w=1, anchor=anchor):
            return (anchor @ [*v, w])[:3].round(10).tolist()

        mounts[cam.name] = {
            "part": site.part,
            "eye": point(cam.eye_m),
            "aim": point(cam.target_m),
            "up": point(cam.up, 0),
            "fov": cam.fovy_deg,
        }
    return {
        "parts": {part: j.name for j in robot.joints for part in j.members},
        "frames": frames,
        "mounts": mounts,
    }


if __name__ == "__main__":
    TARGET.write_text(json.dumps(profile(), indent=2) + "\n")
