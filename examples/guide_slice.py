"""Run a constrained draw through the slot of a cheese plane.

A thin strip has already been separated from the block. A spring chain is
clamped at its trailing end. Only the plane is actuated. The solver decides
whether the free end rises over the blade. This tests passage, not fracture.
"""

import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection.cheese_planes import PLANES

STUDIO = Path(__file__).resolve().parents[1] / "studio"
DT = 0.0002
PITCH = 0.002
LINKS = 24
WIDTH = 0.036
LENGTH = LINKS * PITCH
TIP = 0.00028
STROKE = 0.032
SUPPORT = (0.046, 0.05, 0.006)


def vec(values):
    return " ".join(map(str, values))


def anchor(name):
    d = PLANES[name]
    # Begin 1 mm short of the edge so the tip is free to engage it.
    return (d.blade - d.length / 2) * 0.001 - LENGTH - 0.001


def fixture(name, thickness_mm=1.48, friction=0.17, force_limit=2.0):
    """Return a standalone MJCF fixture with the L1 geometry in a straight guide."""
    d = PLANES[name]
    if not 0 < thickness_mm <= d.drop - TIP * 1000 - 0.02:
        raise ValueError("The strip and its lifted tip must fit under the sole")
    if not 0 < friction <= 1 or not 0 < force_limit <= 2:
        raise ValueError("Expected friction in (0, 1] and drive limit in (0, 2] N")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "plane.xml"
        ra.export(ra.simulation_asset(name), path)
        tree = ET.parse(path).getroot()
    tree.find("compiler").set("inertiafromgeom", "auto")
    ET.SubElement(tree, "option", timestep=str(DT), impratio="8", cone="elliptic")
    world = tree.find("worldbody")
    plane = world.find("body")
    plane.remove(plane.find("freejoint"))
    ET.SubElement(
        plane,
        "joint",
        name="slide",
        type="slide",
        axis="0 -1 0",
        damping=".45",
        limited="true",
        range=vec([0, STROKE]),
        solreflimit=".001 1",
    )
    for g in plane.findall("geom"):
        if g.get("group") == "3":
            g.set("contype", "4")
            g.set("conaffinity", "0")
    actuator = ET.SubElement(tree, "actuator")
    ET.SubElement(
        actuator,
        "position",
        name="drive",
        joint="slide",
        kp="18000",
        kv="75",
        forcelimited="true",
        forcerange=vec([-force_limit, force_limit]),
    )
    start = anchor(name)
    height = thickness_mm * 0.001
    # The guide holds the edge at z=0. The support contacts the strip only.
    ET.SubElement(
        world,
        "geom",
        type="box",
        name="rest",
        size=vec(np.array(SUPPORT) / 2),
        pos=vec([0, start + LENGTH / 2, -SUPPORT[2] / 2]),
        contype="1",
        conaffinity="0",
    )
    parent = world
    for i in range(LINKS):
        pos = [0, start, height / 2 + 0.00001] if i == 0 else [0, PITCH, 0]
        body = ET.SubElement(parent, "body", name=f"link{i}", pos=vec(pos))
        if i > 0:
            ET.SubElement(
                body,
                "joint",
                name=f"bend{i}",
                type="hinge",
                axis="1 0 0",
                stiffness=".00045",
                damping=".00000035",
                springref=str(TIP / (3 * PITCH) if i == LINKS - 3 else 0),
            )
        ET.SubElement(
            body,
            "geom",
            name=f"piece{i}",
            type="box",
            pos=vec([0, PITCH / 2, 0]),
            size=vec([WIDTH / 2, 0.498 * PITCH, height / 2]),
            density="1050",
            priority="2",
            contype="2",
            conaffinity="5",
            friction=vec([friction, 0.0002, 0.0001]),
            solimp=".98 .99 .00005",
            solref=".0005 1",
        )
        parent = body
    return ET.tostring(tree, encoding="unicode")


def simulate(name, thickness_mm=1.48, friction=0.17, force_limit=2.0):
    """Return the measured displacement, force and absolute slopes every 10 ms."""
    import mujoco as mj

    m = mj.MjModel.from_xml_string(fixture(name, thickness_mm, friction, force_limit))
    data = mj.MjData(m)
    data.qpos[LINKS - 3] = TIP / (3 * PITCH)
    samples = []
    peak = 0.0
    minimum = 0.0
    tip = m.geom(f"piece{LINKS - 1}").id
    peak_height = 0.0
    # Let gravity settle the strip, draw for 650 ms and hold for 110 ms.
    for i in range(round(0.86 / DT) + 1):
        t = i * DT
        u = min(1.0, max(0.0, (t - 0.10) / 0.65))
        data.ctrl[0] = STROKE * 0.5 * (1 - math.cos(math.pi * u))
        # Record all quantities before integration at the same instant.
        mj.mj_step1(m, data)
        if i == 0 and any(data.contact.dist < -1e-8):
            raise ValueError("The strip would start in contact with the plane")
        minimum = min(minimum, min(data.contact.dist, default=0.0))
        peak_height = max(peak_height, data.geom_xpos[tip, 2])
        if i % 50 == 0:
            draw = round(float(data.qpos[0]) * 1000, 5)
            angles = np.cumsum(data.qpos[1:]).round(6).tolist()
        mj.mj_step2(m, data)
        peak = max(peak, abs(data.actuator_force[0]))
        if i % 50 == 0:
            samples.append([draw, round(float(data.actuator_force[0]), 5), *angles])
    if any(w.number for w in data.warning):
        raise RuntimeError("Unstable draw")
    return {
        "dt": 0.01,
        "y": anchor(name),
        "pitch": PITCH,
        "width": WIDTH,
        "height": thickness_mm * 0.001,
        "support": SUPPORT,
        "stroke": STROKE,
        "peakN": round(float(peak), 6),
        "penetrationMm": round(float(-minimum) * 1000, 6),
        "tipMm": round(float(peak_height) * 1000, 6),
        "samples": samples,
    }


def build():
    result = {}
    for name, d in PLANES.items():
        trial = simulate(name)
        if (
            abs(trial["samples"][-1][0] - 1000 * STROKE) > 0.01
            or trial["tipMm"] < trial["height"] * 500 + d.gauge
            or trial["penetrationMm"] > 0.05
            or trial["peakN"] > 1.99
        ):
            raise RuntimeError(f"{name} failed to pass the strip cleanly")
        result[name] = trial
        print(name, {k: v for k, v in trial.items() if k != "samples"})
    (STUDIO / "data/slide-tests.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    build()
