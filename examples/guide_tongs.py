"""Unlock a pair of tongs, squeeze the handles around a free tomato and place it."""

import hashlib
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection.locking_tongs import OXO
from roboassets.collection.serving_tongs import TILLAMPAD
from roboassets.collection.tongs import TONGS
from roboassets.exchange import _glb
from roboassets.ggg import dumps
from roboassets.robot_xml import _mjcf, vec

STUDIO = Path(__file__).resolve().parents[1] / "studio"
DT = 0.0002
STEP = 50
DURATION = 4.00
TOMATO = "campari"
FRICTION = 0.61
LIFT = 0.065
MOVE = 0.105

PAD = np.array([0.0025, 0.006, 0.006])
RADIUS = 0.0042
ADD = ET.SubElement


@dataclass(frozen=True)
class Setup:
    """Distances in metres for a pair on the travelling stage."""

    name: str
    target: float
    start: float
    wide: float
    clearance: float

    def wide_fruit(self, key):
        return self.name == TILLAMPAD and ra.specimen_info(key).diameter_mm > self.tool.jaw_gap(
            self.tool.ANGLE
        )

    def position(self, key):
        # When the fruit exceeds the throat, seat it in the flared last
        # scallop. The lips can no longer straddle it near the sleeve.
        return self.target + (0.017 if self.wide_fruit(key) else 0.0)

    @property
    def tool(self):
        return TONGS[self.name]


LARGE = Setup(OXO, 0.198, 0.096, 0.050, 0.0197)
SMALL = Setup(TILLAMPAD, 0.148, 0.088, 0.038, 0.0122)
OFFSET_Z = 0.0008
SHOE = (0.00325, 0.0014, 0.0012)
PLAY = 0.00045


@lru_cache
def _base(pair):
    import mujoco as mj

    tool = pair.tool
    a = ra.load(pair.name, fidelity="L2")
    root = _mjcf(a)
    root.find("compiler").set("inertiafromgeom", "auto")
    ADD(root, "option", timestep=str(DT), integrator="implicitfast", impratio="10", cone="elliptic")
    world = root.find("worldbody")
    motors = root.find("actuator")
    motors.clear()
    items = list(world)
    origin = np.array([0.0, -pair.start, 0.0])
    rotation, shift = tool.base()
    quat = np.empty(4)
    mj.mju_mat2Quat(quat, rotation.T.ravel())
    jig = ADD(world, "body", name="guide", pos=vec(origin))
    ADD(jig, "inertial", pos="0 0 0", mass=".4", diaginertia=".001 .001 .001")
    for axis, name in zip(np.eye(3), ("cross", "approach", "raise"), strict=True):
        ADD(jig, "joint", type="slide", name=name, axis=vec(axis))
        ADD(
            motors,
            "position",
            joint=name,
            kp="48000",
            kv="320",
            forcerange="-40 40",
            forcelimited="true",
        )
    mount = ADD(jig, "body", name="tool", pos=vec(rotation.T @ shift * 0.001), quat=vec(quat))
    for child in items:
        world.remove(child)
        mount.append(child)
    # The free specimen has no welds, joints to the jaws or external forces.
    ADD(world, "geom", type="plane", size=".25 .32 .01", name="table", solref=".001 1")
    for sign, key in ((-1, "pad_a"), (1, "pad_b")):
        finger = ADD(
            jig, "body", name=key, pos=vec([sign * (pair.wide + PAD[0]), tool.LAND * 0.001, 0])
        )
        ADD(finger, "joint", type="slide", name=key, axis=vec([-sign, 0, 0]))
        ADD(
            finger,
            "geom",
            type="box",
            size=vec(PAD),
            name=key,
            mass=".021",
            priority="1",
            friction=".57 .001 .0001",
            solref=".0008 1",
            solimp=".998 .999 .0001",
        )
        ADD(
            motors,
            "position",
            joint=key,
            kp="2100",
            kv="14",
            forcelimited="true",
            forcerange="-7 7",
        )
    if pair.name == TILLAMPAD:
        # Two shoes straddle the wire. Only contact pushes the loose collar.
        pin = ADD(
            jig, "body", name="peg", pos=vec([0, tool.RING * 0.001, tool.HEIGHT * 0.001 + OFFSET_Z])
        )
        ADD(pin, "joint", type="slide", name="peg", axis="0 -1 0")
        for sign in (-1, 1):
            offset = sign * (SHOE[1] + tool.WIRE * 0.001 + PLAY)
            ADD(
                pin,
                "geom",
                type="box",
                size=vec(SHOE),
                pos=vec([0, offset, 0]),
                mass=".009",
                solref=".00075 1",
                solimp=".997 .9999 .0002",
            )
    else:
        pin = ADD(jig, "body", name="peg", pos=vec([0, tool.EYE * 0.001, 0]))
        ADD(pin, "joint", type="slide", name="peg", axis="0 1 0")
        ADD(
            pin,
            "geom",
            name="peg",
            type="cylinder",
            size=vec([RADIUS, 0.008]),
            mass=".018",
            solref=".00075 1",
            solimp=".997 .9999 .0002",
        )
    ADD(
        motors,
        "position",
        joint="peg",
        kp="6200" if pair.name == OXO else "3000",
        kv="24" if pair.name == OXO else "14",
        forcelimited="true",
        forcerange="-15 15",
    )
    return ET.tostring(root)


def axis_height(key, pair=LARGE):
    # Align the trough with the widest grip band, keeping the lower scallop
    # clear of the board. The dished jaws straddle the equator on round fruit.
    info = ra.model_info("tomato", variant=key)
    spec = next(s for s in ra.alternatives("tomato") if s.key == key)
    height = info["size_mm"][2] * 0.001
    if pair.name == TILLAMPAD:
        return max(pair.clearance, (0.495 if pair.wide_fruit(key) else 0.52) * height)
    return max(pair.clearance, 0.001 * spec.grip_height_mm, 0.52 * height)


def fixture(key=TOMATO, friction=FRICTION, *, pair=LARGE):
    """Clamp the hinge to a translating stage. Drive the grips and lock by contact."""
    import mujoco as mj

    root = ET.fromstring(_base(pair))
    root.find("worldbody/body").set("pos", vec([0.0, -pair.start, axis_height(key, pair)]))
    stock = ra.load_variant("tomato", key)
    payload = _mjcf(stock)
    body = payload.find("worldbody/body")
    body.set("name", "tomato")
    body.set("pos", vec([0.0, pair.position(key), 0.0001]))
    for element in list(body):
        if element.tag == "site":
            element.set("name", "food_" + element.get("name"))
        if element.tag != "geom":
            continue
        if element.get("group") != "3":
            body.remove(element)
            continue
        if element.get("mesh"):
            element.set("mesh", "food_" + element.get("mesh"))
        element.attrib.update(
            priority="2",
            condim="6",
            friction=vec([friction, 0.002, 0.00055]),
            solref=".0014 1",
            solimp=".94 .999 .0006",
        )
    for shape in payload.find("asset"):
        if shape.get("name").startswith("convex_"):
            shape.set("name", "food_" + shape.get("name"))
            root.find("asset").append(shape)
    root.find("worldbody").append(body)
    return mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))


def ramp(t, a, b):
    u = min(max(0.0, (t - a) / (b - a)), 1.0)
    return u**3 * (10.0 - 15.0 * u + 6.0 * u * u)


def probe(model, grams, pair=LARGE):
    """Estimate the half spacing for two pads before running the dynamic test."""
    import mujoco as mj

    d = mj.MjData(model)
    tool = pair.tool
    d.qpos[1] = pair.start
    d.qpos[3] = tool.PULL * 0.001
    sides = [model.body(x).id for x in ("left", "right")]
    fruit = model.body("tomato").id
    lo = 0.0
    hi = tool.ANGLE
    # Find first contact against the selected collision surface. This throwaway
    # data never supplies positions or forces during the free transfer.
    for i in range(21):
        q = hi if i == 0 else 0.5 * (lo + hi)
        d.qpos[4:6] = q
        mj.mj_forward(model, d)
        pairs = model.geom_bodyid[d.contact.geom]
        touched = pairs[(pairs == fruit).any(axis=1)]
        if any(s in touched for s in sides):
            if not i:
                raise ValueError("The open jaws cannot clear this specimen")
            lo = q
        else:
            hi = q
    # Account for the leading edge of each pad contacting a rotated handle.
    pad_edge = tool.LAND * 0.001 + PAD[1]
    stand_off = (tool.HALF * 0.001 + pad_edge * math.sin(hi)) / math.cos(hi)
    # Nominal preload to oppose the return spring plus a mass-dependent squeeze.
    # Stage servos are capped at 7 N per pad regardless of the command.
    compression = min(0.00323, 0.00086 + grams * 0.0000098)
    return round(stand_off - compression, 6)


def apply(t, grip, direction, pair=LARGE):
    close = (pair.wide - grip) * (ramp(t, 0.83, 1.09) - ramp(t, 2.80, 2.97))
    if pair.name == TILLAMPAD:
        # Release with the pads apart. After the transfer, hold the arms shut
        # until the collar is partly forward. Withdraw the pads before
        # sliding it the rest of the way to the locked position.
        push = ramp(t, 0.05, 0.35)
        ease = ramp(t, 0.36, 0.46)
        partial = ramp(t, 3.50, 3.64)
        lock = ramp(t, 3.76, 3.94)
        slide = (
            0.08375 * (push - ease)
            + 0.08295 * (ease - partial)
            + 0.043 * (partial - lock)
            - 0.0011 * (lock - ramp(t, 3.96, 4.0))
        )
        close += (pair.wide - 0.0092) * (ramp(t, 3.25, 3.49) - ramp(t, 3.64, 3.76))
    else:
        push = ramp(t, 0.08, 0.29)
        ease = ramp(t, 0.34, 0.45)
        lock = ramp(t, 3.56, 3.80)
        slide = (
            0.0161 * (push - ease) + 0.01385 * (ease - lock) - 0.0021 * (lock - ramp(t, 3.84, 3.97))
        )
        close += (pair.wide - 0.0169) * (ramp(t, 3.28, 3.54) - ramp(t, 3.87, 4.00))
    return [
        direction * MOVE * ramp(t, 1.66, 2.22),
        pair.start * (ramp(t, 0.52, 0.82) - ramp(t, 3.03, 3.29)),
        LIFT * (ramp(t, 1.12, 1.66) - ramp(t, 2.24, 2.78)),
        close,
        close,
        slide,
    ]


def simulate(key=TOMATO, friction=FRICTION, *, direction=1, pair=LARGE):
    """Solve one transfer. The food starts free on the board and ends there."""
    import mujoco as mj

    if direction not in (-1, 1):
        raise ValueError("Use -1 or 1 for the carry direction")
    m = fixture(key, friction, pair=pair)
    height = axis_height(key, pair)
    food_id = m.body("tomato").id
    grams = round(float(m.body_mass[food_id]) * 1000, 3)
    grip = probe(m, grams, pair)
    d = mj.MjData(m)
    samples = []
    penetration = error = 0.0
    forces = np.zeros(m.nu)
    sides = [m.body(x).id for x in ("left", "right")]
    food = d.body("tomato")
    guide = d.body("guide")
    offset = np.array([0.0, pair.position(key), -height])
    missed = checked = 0
    last = round(DURATION / DT)
    for i in range(last + 1):
        t = DT * i
        # Keep contacts, joint readings and world transforms on the same tick.
        mj.mj_step1(m, d)
        if i % STEP == 0:
            samples.append(np.r_[guide.xpos, d.qpos[3:9], food.xpos, food.xquat].tolist())
        if d.ncon:
            penetration = max(penetration, -float(d.contact.dist.min()))
        if 1.16 <= t <= 2.74:
            checked += 1
            pairs = m.geom_bodyid[d.contact.geom]
            touches = pairs[(pairs == food_id).any(axis=1)]
            missed += int(not all(s in touches for s in sides))
            error = max(error, float(np.linalg.norm(food.xpos - guide.xpos - offset)))
        if i == last:
            break
        d.ctrl[:] = apply(t, grip, direction, pair)
        mj.mj_step2(m, d)
        forces = np.maximum(forces, np.abs(d.actuator_force))
    rows = np.asarray(samples)
    result = {
        "key": key,
        "mu": friction,
        "direction": direction,
        "mass_g": grams,
        "height_mm": height * 1000,
        "command_mm": grip * 2000,
        "peak_pad_n": float(forces[3:5].max()),
        "peak_peg_n": float(forces[5]),
        "penetration_mm": penetration * 1000,
        "drift_mm": error * 1000,
        "checked": checked,
        "missed": missed,
        "lift_mm": float(rows[:, 11].max() * 1000),
        "set_down_mm": float(np.linalg.norm(food.xpos - [direction * MOVE, pair.position(key), 0]))
        * 1000,
        "residual_mm_s": float(np.linalg.norm(d.qvel[-6:-3])) * 1000,
    }
    return result, rows


def check(result, rows, pair=LARGE):
    if not (
        rows.shape == (round(DURATION / (DT * STEP)) + 1, 16)
        and np.isfinite(rows).all()
        and result["checked"] >= 7900
        and result["missed"] == 0
        and result["penetration_mm"] < 0.15
        and result["drift_mm"] < 0.5
        and result["set_down_mm"] < 0.5
        and result["residual_mm_s"] < 0.5
        and abs(result["lift_mm"] - 1000 * LIFT) < 0.4
        and result["peak_pad_n"] <= 7
        and result["peak_peg_n"] <= 15
        and np.max(rows[:, 3]) >= pair.tool.PULL * 0.001 - 0.0001
        and np.min(rows[:, 4:6].max(axis=0)) >= pair.tool.ANGLE - 0.005
        and abs(rows[-1, 3]) < 0.00005
        and np.max(abs(rows[-1, 4:6])) < 0.002
    ):
        raise ValueError(f"Unqualified tongs transfer: {result}")


def _build(studio, pair):
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    if __package__:
        from .export_browser import joint
    else:
        from export_browser import joint
    key = pair.name
    tool = pair.tool
    rig = ra.load(key, fidelity="L2")
    mesh = _glb(ra.simulation_asset(key))
    if _glb(rig) != mesh:
        raise ValueError("Tool test must use the stock tongs")
    native = dumps(rig)
    file = BytesIO()
    trials = []
    with ZipFile(file, "w") as archive:
        for choice in ra.alternatives("tomato"):
            name = choice.key
            result, rows = simulate(name, pair=pair)
            check(result, rows, pair)
            surface = _glb(ra.load_variant("tomato", name))
            trials.append(
                {
                    "key": name,
                    "surface": hashlib.sha256(surface).hexdigest(),
                    "grip_mm": result["command_mm"],
                    "lift_mm": round(result["lift_mm"], 3),
                    "error_mm": round(result["set_down_mm"], 3),
                }
            )
            archive.writestr(
                ZipInfo(name + ".bin"),
                rows.astype("<f4").tobytes(),
                compress_type=ZIP_DEFLATED,
                compresslevel=9,
            )
            print(name, result["mass_g"], result["lift_mm"], result["set_down_mm"], flush=True)
    rotation, origin = tool.base()
    data = {
        "sha256": hashlib.sha256(native).hexdigest(),
        "mesh": hashlib.sha256(mesh).hexdigest(),
        "archive": hashlib.sha256(file.getvalue()).hexdigest(),
        "links": {j.name: joint(rig, j) for j in rig.joints},
        "rotation": rotation.T.tolist(),
        "translation": (rotation.T @ origin * 0.001).tolist(),
        "pads": PAD.tolist(),
        "wide": pair.wide,
        "land": tool.LAND * 0.001,
        **(
            {"eye": tool.EYE * 0.001, "radius": RADIUS}
            if pair.name == OXO
            else {
                "collar": {
                    "y": tool.RING * 0.001,
                    "z": tool.HEIGHT * 0.001 + OFFSET_Z,
                    "offset": SHOE[1] + tool.WIRE * 0.001 + PLAY,
                    "half": list(SHOE),
                }
            }
        ),
        "dt": DT * STEP,
        "frames": round(DURATION / (DT * STEP)) + 1,
        "default": TOMATO,
        "trials": trials,
    }
    dest = studio / "public/tools"
    dest.mkdir(exist_ok=True, parents=True)
    (dest / (key + ".ggg")).write_bytes(native)
    (dest / (key + ".zip")).write_bytes(file.getvalue())
    print("Recording", data["archive"])
    return data


def build(studio=STUDIO):
    tests = {pair.name: _build(studio, pair) for pair in (LARGE, SMALL)}
    (studio / "data").mkdir(exist_ok=True, parents=True)
    (studio / "data/tongs-tests.json").write_text(
        json.dumps(tests, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    build()
