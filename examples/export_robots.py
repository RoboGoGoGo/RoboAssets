"""Publish the standalone robot models and their optional kinematic companions."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.robots import RIGS, ROBOT_IDS, ROBOT_MODELS, load_robot

ROOT = Path(__file__).resolve().parents[1]
README = """RoboAssets robots
RoboGoGoGo RoboAssets contributors
https://github.com/RoboGoGoGo/RoboAssets

Read index.json for the models, compatible files and joint counts. Docks,
end effectors and payload accessories have their own entries. Units are metric.

objects/*.glb       Rest visuals, glTF Y up. Nodes have stable member names.
objects/*.ggg       Inline rest models, Z up. Load using roboassets.ggg.loads.
robots/*.urdf       Joint trees, Z up. Shapes for collision and display use
                    primitive approximations. There are no external meshes.
robots/*.rig.json   Joint limits and motion presets for the detailed GLB.
                    Pivots and axes use the neutral Z-up asset frame.
                    Compose parent transforms first. Unspecified joints
                    have zero displacement from the rest pose. Apply the
                    link displacement to each site's neutral point.

Robot motion in a placed environment is separate from its rest model.
In Python, use roboassets.robots.load_robot(name) for an articulated model.
Use wheel_angles and drive for supported differential drive vehicles.
Mass, friction and joint data are estimates except where a reference is
credited. These are illustrative simulations with no hardware certification.

End effectors share a mount site centered on the mating face. Tool +Z
points away from the wrist. In Python use the 4x4 base transform
wrist @ numpy.linalg.inv(hand.site_frames()["mount"]) with a rigid wrist
pose. Some presets include stationary test geometry in rig.samples. Use
grasp_samples(hand) for the same geometry in Python. Sizes follow Part in
metres. A single number is a sphere radius. Two give cylinder radius and
height. Three give box width, depth and height. No sample is attached to
the hand. The fin joints approximate flexion geometrically and vacuum cup
travel does not add adhesion.

The delta picker has a parallel mechanism. Its URDF opens the linkage.
Use the coordinated poses or roboassets.robots.delta_positions(xyz) for all
17 coordinates together. Independent joint control breaks the linkage.

The Panda joint and inertial data use the RoboPhysics HOME frame, rotated
90 degrees clockwise seen from above. Add each reference value to the URDF
displacement to recover its simulator coordinate. See source/panda.NOTICE.txt.

The RG Mobile Duo adapts the RoboGoGoGo reference in source/. See the
original URDF, notice and Apache License in this archive. See LICENSE-CONTENT
for attribution and terms for original RoboAssets content.
"""


def _json(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def build(output):
    index = {
        "schema": "roboassets/robots/1",
        "version": version("roboassets"),
        "source": "https://github.com/RoboGoGoGo/RoboAssets",
        "units": "metres, radians, kilograms, seconds",
        "models": {},
    }
    with ZipFile(output, "x") as archive:

        def add(name, data):
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
            return name

        for file in ("LICENSE", "LICENSE-CONTENT"):
            add(file, (ROOT / file).read_bytes())
        for file in (
            "mobile_dual_arm.urdf",
            "mobile_dual_arm.NOTICE.txt",
            "panda.json",
            "panda.NOTICE.txt",
        ):
            add("source/" + file, (ROOT / "src/roboassets/data" / file).read_bytes())
        add("README.txt", README.encode())
        roles = {
            **dict.fromkeys(ROBOT_IDS, "robot"),
            **dict.fromkeys(ra.robots.HANDS, "end_effector"),
            **dict.fromkeys(ra.robots.DOCKS, "dock"),
            **dict.fromkeys(ra.robots.ACCESSORIES, "accessory"),
        }
        for key, design in sorted(ROBOT_MODELS.items()):
            asset = ra.load(key)
            native = ra.ggg.dumps(asset, inline=True)
            if ra.ggg.loads(native) != asset:
                raise ValueError(f"Cannot restore {key}")
            row = {
                "family": design.family,
                "role": roles[key],
                "glb": add(f"objects/{key}.glb", _glb(asset)),
                "ggg": add(f"objects/{key}.ggg", native),
                "joints": 0,
            }
            if key in RIGS:
                robot = load_robot(key)
                urdf = robot.urdf()
                joints = ET.fromstring(urdf).findall("joint")
                if robot.asset != asset or [j.get("name") for j in joints] != [
                    j.name for j in robot.joints
                ]:
                    raise ValueError(f"Different neutral model or joint order for {key}")
                row.update(
                    joints=len(joints),
                    urdf=add(f"robots/{key}.urdf", urdf),
                    rig=add(f"robots/{key}.rig.json", _json(robot.description())),
                )
            index["models"][key] = row
        add("index.json", _json(index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
