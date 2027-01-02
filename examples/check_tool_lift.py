"""Lift and release detailed kitchen tools with two force-limited MuJoCo pads."""

import argparse
import csv
import sys
from math import isfinite
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets import flatware
from roboassets.collection.tool_contact import TOOLS
from roboassets.robot_xml import serialize

MODELS = sorted(set(flatware.PRESSED) | TOOLS)
KP = 16000
HEIGHT = 0.08


def trial(name, force=10.0):
    """Drive an unconstrained payload. Report positions in mm and jaw loads in N."""
    import mujoco as mj

    if name not in MODELS:
        raise ValueError("Expected a tool with a reviewed handle collider")
    if not isfinite(force) or force <= 0:
        raise ValueError("Choose positive finite force in N per pad")
    asset = ra.simulation_asset(name) if name in TOOLS else ra.reference(name)
    grip = ra.ParallelGrip(force=force).bind(asset)
    # Cap each X slide separately so a tapered handle cannot overload the servos.
    root = ET.fromstring(serialize(asset, "mjcf"))
    root.find("compiler").set("inertiafromgeom", "auto")
    ET.SubElement(root, "option", timestep=".0005", cone="elliptic", impratio="100")
    world = root.find("worldbody")
    ET.SubElement(world, "geom", type="plane", size="1 1 .01", name="floor", solref=".003 1")
    for piece in world.find("body").findall("geom"):
        if piece.get("group") == "3":
            piece.set("solref", ".003 1")
            piece.set("solimp", ".95 .99 .0002")
    drive = ET.SubElement(root, "actuator")
    for pad in ("left", "right"):
        jaw = ET.SubElement(world, "body", name=pad, gravcomp="1")
        for i, axis in enumerate(("1 0 0", "0 1 0", "0 0 1")):
            key = pad + str(i)
            ET.SubElement(jaw, "joint", name=key, type="slide", axis=axis)
            actuator = ET.SubElement(drive, "position", joint=key, kp=str(KP), kv="72")
            if i == 0:
                actuator.set("forcerange", f"{-force} {force}")
        ET.SubElement(
            jaw,
            "geom",
            name=pad,
            type="box",
            mass=".085",
            size=".002 .006 .006",
            friction=".8 .002 .0001",
            condim="4",
            solimp=".95 .99 .0002",
            solref=".003 1",
            priority="1",
        )
    m = mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    d = mj.MjData(m)
    pads = tuple(m.geom(pad).id for pad in ("left", "right"))
    floor = m.geom("floor").id

    def target(gap, height):
        delta = np.array([gap + 0.002, 0, 0])
        return np.r_[grip.left - delta, grip.right + delta] + np.tile([0, 0, height], 2)

    def move(gap, height, steps):
        before = d.ctrl.copy()
        after = target(gap, height)
        for t in np.linspace(0, 1, steps):
            d.ctrl[:] = before + (after - before) * (0.5 - 0.5 * np.cos(np.pi * t))
            mj.mj_step(m, d)

    d.qpos[2] = 0.0002
    d.qpos[-6:] = d.ctrl[:] = target(0.009, 0.028)
    move(0.009, 0, 500)
    # Command the nominal spring deflection. The actuator limit also
    # applies when the pad first encounters a wider part of the handle.
    closed = -force / KP
    move(closed, 0, 480)
    mj.mj_step(m, d, 100)
    move(closed, HEIGHT, 760)
    mj.mj_step(m, d, 160)
    top = d.qpos[:3].copy()
    tilt = np.degrees(2 * np.arccos(np.clip(abs(d.qpos[3]), 0, 1)))
    loads = abs(d.actuator_force[::3]).copy()
    # Count pad-to-tool contacts only. A pad touching the table is no grip.
    touching = set()
    for pair in d.contact.geom:
        jaw = set(pair).intersection(pads)
        if floor not in pair and len(jaw) == 1:
            touching.update(jaw)
    held = len(touching) == 2 and floor not in d.contact.geom
    move(closed, 0, 760)
    move(0.009, 0, 340)
    move(0.009, 0.028, 320)
    released = floor in d.contact.geom and not any(p in d.contact.geom for p in pads)
    return {
        "model": name,
        "held": held,
        "released": released,
        "height_mm": 1000 * top[2],
        "rotation_deg": tilt,
        "left_n": loads[0],
        "right_n": loads[1],
        "lift_error_mm": 1000 * np.max(abs(top - [0, 0, HEIGHT])),
        "return_error_mm": 1000 * np.max(abs(d.qpos[:3])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names", nargs="*", help="Tool IDs, or leave empty to check all reviewed handles"
    )
    parser.add_argument(
        "--force", type=float, default=10, help="Normal actuator limit in N per jaw"
    )
    args = parser.parse_args()
    unknown = set(args.names) - set(MODELS)
    if unknown:
        parser.error(f"Unknown tools {sorted(unknown)}. Available models {MODELS}")
    if not isfinite(args.force) or args.force <= 0:
        parser.error("Choose positive finite force in N per pad")
    writer = None
    for name in args.names or MODELS:
        row = trial(name, args.force)
        if writer is None:
            writer = csv.DictWriter(sys.stdout, fieldnames=list(row), lineterminator="\n")
            writer.writeheader()
        writer.writerow(
            {k: round(float(v), 5) if isinstance(v, np.floating) else v for k, v in row.items()}
        )


if __name__ == "__main__":
    main()
