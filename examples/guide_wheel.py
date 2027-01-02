"""Push a passive pizza wheel between two pre-cut halves on a board.

The handle travels on a horizontal guide and can settle vertically. The
wheel receives no motor torque. The two halves can slide apart along Y.
This checks rolling and clearance, without simulating food fracture.
"""

import json
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection import pizza_wheels as wheels
from roboassets.exchange import _glb
from roboassets.robot_xml import _mjcf, vec

STUDIO = Path(__file__).resolve().parents[1] / "studio"
STEP = 0.00025
INTERVAL = 0.01
RAMP = 0.10
STROKE = 1.65
DURATION = 1.90
HALF_GAP = 0.00012
# Radius of the scored pizza in m, and handle elevation in degrees.
SETUPS = {
    wheels.UPPFYLLD: (0.105, 41),
    wheels.HAVSTULPAN: (0.13, 34),
    wheels.OXO: (0.145, 29),
}


def outline(radius):
    """Round the two corners at the ends of the existing seam."""
    r = 0.006
    y = HALF_GAP + r
    x = np.sqrt((radius - r) ** 2 - y**2)
    a = np.arctan2(y, x)
    arc = np.linspace(-np.pi / 2, a, 12)
    edge = np.c_[x + r * np.cos(arc), y + r * np.sin(arc)]
    arc = np.linspace(a, np.pi - a, 81)[1:-1]
    return np.vstack((edge, radius * np.c_[np.cos(arc), np.sin(arc)], edge[::-1] * [-1, 1]))


def fixture(name, friction=0.52, *, lift=0.0):
    import mujoco as mj

    wheel = wheels.WHEELS[name]
    radius = wheel.radius * 0.001
    food, elevation = SETUPS[name]
    height = 0.012
    distance = 2 * (food + np.sqrt(2 * height * radius - height**2) + 0.008)
    angle = np.deg2rad(elevation)
    c, s = np.cos(angle), np.sin(angle)
    rotation = np.array([[s, c, 0], [0, 0, 1], [c, -s, 0]])
    rig = ra.load(name, fidelity="L2")
    pivot = np.asarray(rig.joints[0].pivot)
    translation = np.array([-distance / 2, 0, radius + lift]) - rotation @ pivot
    root = _mjcf(rig)
    node = ET.SubElement
    node(
        root,
        "option",
        timestep=str(STEP),
        cone="elliptic",
        impratio="15",
        iterations="80",
        tolerance="1e-12",
        integrator="implicitfast",
    )
    root.remove(root.find("actuator"))
    world = root.find("worldbody")
    frame, rotor = world.findall("body")
    # Retain every contact envelope and remove only non-contact visual meshes.
    root.find("asset").clear()
    for body in (frame, rotor):
        for g in body.findall("geom"):
            if g.get("group") != "3":
                body.remove(g)
            else:
                g.set("name", "edge" if body is rotor else "guide_" + str(list(body).index(g)))
    if rotor.find("geom").get("type") != "cylinder":
        raise ValueError("The cutting edge must be round")
    world.remove(rotor)
    frame.append(rotor)
    q = np.empty(4)
    mj.mju_mat2Quat(q, rotation.ravel())
    frame.set("quat", vec(q))
    frame.set("pos", vec(translation))
    # Co-moving rigid guide. Its orientation is fixed so only total mass enters.
    mass = wheel.mass * 0.001 - float(rotor.find("inertial").get("mass"))
    node(frame, "inertial", pos=vec(pivot), mass=str(mass), diaginertia=".00012 .00012 .00012")
    node(frame, "joint", name="push", type="slide", axis=vec(rotation[0]))
    if not lift:
        node(frame, "joint", name="settle", type="slide", axis=vec(rotation[2]), damping="0.08")
    surface = {"solref": ".00085 1", "solimp": ".99 .999 .0001", "priority": "1"}
    node(
        world,
        "geom",
        name="board",
        type="box",
        pos="0 0 -.009",
        size=".24 .18 .009",
        friction=vec([friction, 0.001, 0.0001]),
        **surface,
    )
    plan = outline(food)
    for key, sign in (("near", 1), ("far", -1)):
        half = node(world, "body", name=key)
        node(
            half,
            "joint",
            name=key,
            type="slide",
            axis=vec([0, sign, 0]),
            damping="1.6",
            frictionloss="0.1",
        )
        node(
            half,
            "inertial",
            pos=vec([0, sign * food * 0.42, height / 2]),
            mass=str(food**2 * 11.5),
            diaginertia=".0006 .0006 .00075",
        )
        pts = np.vstack(
            [np.c_[plan[:, 0], sign * plan[:, 1], np.full(len(plan), z)] for z in (0, height)]
        )
        node(root.find("asset"), "mesh", name=key, vertex=vec(pts.ravel()))
        node(half, "geom", name=key, type="mesh", mesh=key, friction=".08 .001 .0001", **surface)
        node(root.find("contact"), "exclude", body1=key, body2="world")
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode")), {
        "radius": radius,
        "food": food,
        "thickness": height,
        "stroke": distance,
        "rotation": rotation.tolist(),
        "translation": translation.tolist(),
        "outline": plan.round(7).tolist(),
    }


def drive(t, stroke):
    u = min(1.0, max(0.0, (t - RAMP) / STROKE))
    x = stroke * u**3 * (10 - 15 * u + 6 * u**2)
    v = stroke * 30 * u**2 * (1 - u) ** 2 / STROKE
    a = stroke * 60 * u * (1 - u) * (1 - 2 * u) / STROKE**2
    return x, v, a


def simulate(name, friction=0.52, *, lift=0.0):
    import mujoco as mj

    model, result = fixture(name, friction, lift=lift)
    data = mj.MjData(model)
    ids = {key: model.joint(key).id for key in ("push", "wheel", "near", "far")}
    mass = wheels.WHEELS[name].mass * 0.001
    row = ids["push"]
    q = ids["wheel"]
    contacts = set()
    samples = []
    max_overlap = peak_slip = push_error = 0.0
    for tick in range(round(DURATION / STEP) + 1):
        x, v, a = drive(tick * STEP, result["stroke"])
        if abs(data.time - tick * STEP) > 1e-7:
            raise ArithmeticError("Unexpected simulation reset")
        error = x - data.qpos[row]
        push_error = max(push_error, abs(error))
        data.qfrc_applied[row] = (
            a * mass + 3500 * error + 2 * np.sqrt(3500 * mass) * (v - data.qvel[row])
        )
        angle = data.qpos[q]
        slip = data.qpos[row] - result["radius"] * angle
        peak_slip = max(peak_slip, abs(slip))
        if tick % round(INTERVAL / STEP) == 0:
            z = 0 if lift else data.joint("settle").qpos[0]
            samples.append(
                [
                    round(float(f), 8)
                    for f in (
                        data.qpos[row],
                        z,
                        angle,
                        data.qpos[ids["near"]],
                        data.qpos[ids["far"]],
                    )
                ]
            )
        if tick == round(DURATION / STEP):
            break
        mj.mj_step(model, data)
        for con in data.contact:
            g, h = (model.geom(i).name for i in con.geom)
            if "edge" not in (g, h):
                raise ValueError(f"Unexpected contact {g}, {h}")
            contacts.add(h if g == "edge" else g)
            max_overlap = max(max_overlap, -con.dist)
    return {
        **result,
        "dt": INTERVAL,
        "samples": samples,
        "contacts": sorted(contacts),
        "slipMm": round(float(peak_slip) * 1000, 5),
        "overlapMm": round(float(max_overlap) * 1000, 5),
        "guideErrorMm": round(float(push_error) * 1000, 5),
    }


def record(name):
    from export_browser import joint

    rig = ra.load(name, fidelity="L2")
    free = ra.simulation_asset(name)
    if _glb(rig) != _glb(free):
        raise ValueError("The hand and axle configurations must use the same visible parts")
    result = simulate(name)
    samples = np.asarray(result["samples"])
    if (
        result["contacts"] != ["board", "far", "near"]
        or result["overlapMm"] >= 0.05
        or result["guideErrorMm"] >= 0.2
        or result["slipMm"] >= 0.25
        or not 0 < samples[-1, 2] < rig.joints[0].travel
        or np.any(samples[-1, 3:] < 0.00025)
        or np.any(samples[:, 3:] > 0.003)
    ):
        raise RuntimeError(f"Unsuccessful roll for {name}")
    native = ra.ggg.dumps(rig)
    result.update(wheel=joint(rig, rig.joints[0]), sha256=sha256(native).hexdigest())
    dest = STUDIO / "public/tools"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / (name + ".ggg")).write_bytes(native)
    print(name, result["slipMm"], result["overlapMm"], samples[-1])
    return result


def build():
    trials = {k: record(k) for k in SETUPS}
    (STUDIO / "data/wheel-tests.json").write_text(json.dumps(trials, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    build()
