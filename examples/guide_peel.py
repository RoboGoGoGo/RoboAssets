"""Guided potato peeler with a pre-cut strip. No fracture model."""

import hashlib
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection import peeler as tool
from roboassets.exchange import _glb
from roboassets.ggg import dumps

STUDIO = Path(__file__).resolve().parents[1] / "studio"
POTATO = "russet_burbank"

DT = 0.0001
R = 0.115
CX = -0.007
CZ = 0.0583 - R
WIDTH = 0.011
PITCH = 0.00125
LINKS = 32
STROKE = 0.033
TIP = 0.00020
OFFSET = 0.00299
SWIVEL = 0.2
BEND = 0.0005
START = -0.020 / R
ADD = ET.SubElement


def vec(values):
    return " ".join(f"{x:.12g}" for x in values)


def circle(a, r):
    return np.array([r * math.sin(a), 0, r * math.cos(a)])


def arc(height):
    return 2 * math.atan2(0.5 * PITCH, R + height / 2 + 0.00001)


def lip_sections():
    """Extrude the exact meshes in the central, constant part of each cutting lip."""
    for quad in tool._blade(False):
        if quad[..., 1].min() < tool.BLADE_CENTER < quad[..., 1].max():
            yield (quad.reshape(-1, 3) - tool.ROOT) * 0.001


def fixture(
    thickness_mm=0.70, friction=0.17, limit=2.0, stiffness=0.004, tilt=SWIVEL, offset=OFFSET
):
    """Complete MJCF of one guided draw. Only the separated strip deforms."""
    if not 0.45 <= thickness_mm <= 0.75 or not 0 < friction <= 1:
        raise ValueError("Expected a 0.45–0.75 mm strip and friction in (0, 1]")
    if not 0 < limit <= 2 or not 0.001 <= stiffness <= 0.018:
        raise ValueError("Check drive limit in N and fixture stiffness in Nm/rad")
    height = thickness_mm * 0.001
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "swivel.xml"
        ra.export(ra.load(tool.VARDAGEN, fidelity="L2"), path)
        root = ET.parse(path).getroot()
    root.find("compiler").set("inertiafromgeom", "auto")
    ADD(root, "option", integrator="implicitfast", timestep=str(DT), impratio="10", cone="elliptic")
    world = root.find("worldbody")
    handle, blade = world.findall("body")
    world.remove(blade)
    # An external guide follows the potato. The spring loading the blade
    # belongs to the test fixture, not the free model of the peeler.
    bend = arc(height)
    entry = START + LINKS * bend - 0.001 / R
    radius = R + offset
    center = np.array([CX, 0, CZ])
    pivot = np.array([0, tool.BLADE_CENTER, 0]) - tool.ROOT
    handle.set(
        "pos",
        vec(
            center
            + circle(entry, radius)
            - np.array([pivot[2] * math.sin(entry), pivot[1], pivot[2] * math.cos(entry)]) * 0.001
        ),
    )
    handle.set("euler", vec([0, entry, 0]))
    handle.set("gravcomp", "1")
    blade.set("gravcomp", "1")
    ADD(
        handle,
        "joint",
        name="draw",
        type="hinge",
        axis="0 -1 0",
        pos=vec([0, 0, -radius + pivot[2] * 0.001]),
        damping=".003",
        limited="true",
        range=vec([0, STROKE / R]),
        solreflimit=".001 1",
    )
    ADD(handle, "joint", name="level", type="hinge", axis="0 1 0", pos=vec(pivot * 0.001))
    eq = ADD(root, "equality")
    ADD(
        eq,
        "joint",
        joint1="level",
        joint2="draw",
        polycoef=vec([-entry, 1, 0, 0, 0]),
        solref=".0006 1",
        solimp=".999 .9999 .00001",
    )
    ADD(
        handle, "inertial", mass=".014", pos="0 -.035 .00845", diaginertia=".000012 .000002 .000013"
    )
    handle.append(blade)
    ADD(root, "tendon")
    # A torsion fixture on the arbor encourages the lip to follow the surface.
    elastic = ADD(
        root.find("tendon"),
        "fixed",
        name="pressure",
        stiffness=str(stiffness),
        springlength=str(tilt),
        damping=".00007",
    )
    ADD(elastic, "joint", joint="level", coef="1")
    ADD(elastic, "joint", joint="swivel", coef="1")
    for part in (handle, blade):
        for g in part.findall("geom"):
            if g.get("group") == "3":
                part.remove(g)
    for i, pts in enumerate(lip_sections()):
        key = f"lip{i}"
        ADD(root.find("asset"), "mesh", name=key, vertex=vec(pts.ravel()))
        ADD(
            blade,
            "geom",
            type="mesh",
            mesh=key,
            name=key,
            group="3",
            rgba="0 0 0 0",
            contype="4",
            conaffinity="0",
        )
    act = root.find("actuator")
    act.clear()
    ADD(
        act,
        "position",
        name="guide",
        joint="draw",
        kp=str(18000 * R**2),
        kv=str(75 * R**2),
        forcelimited="true",
        forcerange=vec([-limit * R, limit * R]),
    )
    pts = np.array(
        [
            circle(START + i * bend, r) + [0, y, 0]
            for y in (-0.007, 0.007)
            for i in range(-2, LINKS + 3)
            for r in (R, R - 0.006)
        ]
    )
    ADD(root.find("asset"), "mesh", name="track", vertex=vec(pts.ravel()))
    ADD(
        world,
        "geom",
        type="mesh",
        mesh="track",
        name="surface",
        pos=vec(center),
        contype="1",
        conaffinity="4",
        priority="1",
        solref=".0005 1",
        solimp=".98 .99 .00005",
        friction=".17 .0001 .00005",
    )
    parent = world
    for i in range(LINKS):
        a = START + 0.5 * bend
        origin = (
            center
            + circle(a, R + height * 0.5 + 0.00001)
            + np.array([-0.5 * PITCH * math.cos(a), 0, 0.5 * PITCH * math.sin(a)])
        )
        body = ADD(
            parent,
            "body",
            name=f"skin{i}",
            pos=vec(origin if i == 0 else [PITCH, 0, 0]),
            euler=vec([0, a if i == 0 else bend, 0]),
        )
        if i > 0:
            ADD(
                body,
                "joint",
                name=f"bend{i}",
                type="hinge",
                axis="0 1 0",
                stiffness=str(BEND),
                damping=".00000035",
                springref=str(-TIP / (3 * PITCH) if i == LINKS - 3 else 0),
            )
        ADD(
            body,
            "geom",
            name=f"piece{i}",
            type="box",
            pos=vec([0.5 * PITCH, 0, 0]),
            size=vec([0.498 * PITCH, WIDTH / 2, height / 2]),
            density="1050",
            priority="2",
            contype="2",
            conaffinity="5",
            friction=vec([friction, 0.0002, 0.0001]),
            solimp=".98 .99 .00005",
            solref=".0005 1",
        )
        parent = body
    return ET.tostring(root, encoding="unicode")


def simulate(
    thickness_mm=0.70, friction=0.17, limit=2.0, stiffness=0.004, tilt=SWIVEL, offset=OFFSET
):
    """Measure draw, tool force, swivel, tip rise and link angles every 10 ms."""
    import mujoco as mj

    m = mj.MjModel.from_xml_string(fixture(thickness_mm, friction, limit, stiffness, tilt, offset))
    d = mj.MjData(m)
    d.qpos[1] = m.eq_data[0, 0]
    d.qpos[2] = tilt - d.qpos[1]
    d.qpos[LINKS - 1] = -TIP / (3 * PITCH)
    tip = m.geom(f"piece{LINKS - 1}").id
    samples = []
    low = peak = rise = 0.0
    for i in range(round(0.86 / DT) + 1):
        t = i * DT
        u = min(1.0, max(0.0, (t - 0.10) / 0.65))
        d.ctrl[0] = STROKE / R * 0.5 * (1 - math.cos(math.pi * u))
        mj.mj_step1(m, d)
        if i == 0 and min(d.contact.dist, default=0) < -1e-8:
            raise ValueError("Strip starts in contact")
        low = min(low, min(d.contact.dist, default=0.0))
        x, _, z = d.geom_xpos[tip]
        h = math.hypot(x - CX, z - CZ) - R - thickness_mm * 0.0005
        rise = max(rise, h)
        if i % round(0.01 / DT) == 0:
            q = d.qpos.copy()
        mj.mj_step2(m, d)
        force = float(d.actuator_force[0] / R)
        peak = max(peak, abs(force))
        if i % round(0.01 / DT) == 0:
            samples.append(
                [
                    round(float(q[0]) * R * 1000, 5),
                    round(force, 5),
                    round(float(q[2]), 6),
                    round(h * 1000, 4),
                    round(float(q[1]), 6),
                    *np.cumsum(q[3:]).round(6).tolist(),
                ]
            )
    if any(w.number for w in d.warning):
        raise RuntimeError("Unstable draw")
    bend = arc(thickness_mm * 0.001)
    entry = START + LINKS * bend - 0.001 / R
    return {
        "dt": 0.01,
        "pivot": [float(x * 0.001) for x in np.array([0, tool.BLADE_CENTER, 0]) - tool.ROOT],
        "center": [CX, 0, CZ],
        "radius": R,
        "offset": offset,
        "angle": entry,
        "step": bend,
        "start": START,
        "width": WIDTH,
        "pitch": PITCH,
        "height": thickness_mm * 0.001,
        "stroke": STROKE,
        "peakN": round(peak, 5),
        "penetrationMm": round(float(-low) * 1000, 6),
        "tipMm": round(rise * 1000, 4),
        "samples": samples,
    }


def build():
    from export_browser import joint

    key = tool.VARDAGEN
    free = ra.simulation_asset(key)
    rig = ra.load(key, fidelity="L2")
    if _glb(rig) != _glb(free):
        raise ValueError("Grip and swivel modes need identical visible parts")
    native = dumps(rig)
    result = simulate()
    swing = [row[2] for row in result["samples"]]
    if (
        abs(result["samples"][-1][0] - STROKE * 1000) > 0.01
        or not 0 < min(swing) < max(swing) < tool.ANGLE
        or max(swing) - min(swing) < 0.25
        or result["tipMm"] < 5
        or result["peakN"] >= 1.99
        or result["penetrationMm"] > 0.05
    ):
        raise RuntimeError("Strip did not pass cleanly")
    result.update(
        {
            "swivel": joint(rig, rig.joints[0]),
            "sha256": hashlib.sha256(native).hexdigest(),
            "potato": POTATO,
            "surface": hashlib.sha256(_glb(ra.load_variant("potato", POTATO))).hexdigest(),
        }
    )
    dest = STUDIO / "public/tools"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / (key + ".ggg")).write_bytes(native)
    (STUDIO / "data/peel-tests.json").write_text(
        json.dumps({key: result}, separators=(",", ":")) + "\n"
    )
    print(key, {k: v for k, v in result.items() if k != "samples"})


if __name__ == "__main__":
    build()
