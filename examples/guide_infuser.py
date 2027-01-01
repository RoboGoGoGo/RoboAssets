"""Hold dry tea clumps in an infuser, squeeze over a collector, then release."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

import roboassets as ra
from roboassets.collection import infuser as tool
from roboassets.exchange import _glb
from roboassets.ggg import dumps
from roboassets.robot_xml import _mjcf, vec

STUDIO = Path(__file__).resolve().parents[1] / "studio"
GLASS = "picardie_1038"
DT = 0.000025
TIME = 1.04
HOLD = 0.2
CLEARANCE = 0.013
OFFSET = 0.070
RADIUS = 0.00232
HALF = 0.00086
MASS = 0.000032
SIZE = np.array([0.0016, 0.004, 0.0085])
ADD = ET.SubElement


@lru_cache
def receiver(key):
    """Build a named glass with measured cavity walls at its own scale."""
    glass = ra.load_variant("drinking_glass", key, fidelity="L1")
    if glass.radial is None or not glass.radial.capacity:
        raise ValueError("The collector requires open contact walls")
    return glass


def height(key):
    return float(receiver(key).bounds[1, 2]) + CLEARANCE + 0.15


def orientation(key):
    frame, shift = tool.rest()
    # The loaded basket faces down over the mouth of a glass.
    rotation = np.array([[-1.0, 0, 0], [0.0, 0, -1], [0.0, -1, 0]]) @ frame.T
    return rotation, rotation @ shift * 0.001 + [0.0, 0.0, height(key)]


@lru_cache
def _base(collector):
    import mujoco as mj

    root = _mjcf(ra.load(tool.IDEALISK, fidelity="L2"))
    root.find("compiler").set("inertiafromgeom", "auto")
    ADD(root, "option", timestep=str(DT), integrator="implicitfast", impratio="6", cone="elliptic")
    world = root.find("worldbody")
    children = list(world)
    rotation, translation = orientation(collector)
    quat = np.empty(4)
    mj.mju_mat2Quat(quat, rotation.ravel())
    jig = ADD(world, "body", name="jig", pos=vec(translation), quat=vec(quat))
    for child in children:
        world.remove(child)
        jig.append(child)
    # Use the same 24-sided contact walls as the original glass. Hold it fixed.
    ADD(world, "geom", type="plane", size=".2 .2 .001", name="table")
    glass = _mjcf(receiver(collector))
    vessel = glass.find("worldbody/body")
    vessel.set("name", "glass")
    for element in list(vessel):
        if element.tag != "geom" or element.get("group") != "3":
            vessel.remove(element)
        else:
            element.set("mesh", "glass_" + element.get("mesh"))
    for m in glass.find("asset"):
        if m.get("name").startswith("convex_"):
            m.set("name", "glass_" + m.get("name"))
            root.find("asset").append(m)
    world.append(vessel)
    for g in world.iter("geom"):
        if g.get("group") == "3":
            g.set("solref", ".001 1")
            g.set("solimp", ".98 .999 .0002")
    # Remove the joint motors. Only external, force-limited pads may drive the spring.
    actuator = root.find("actuator")
    actuator.clear()
    for s, key in zip((-1, 1), ("pad_a", "pad_b"), strict=True):
        pad = ADD(
            world,
            "body",
            name=key,
            pos=vec((s * 0.016, 0.0, height(collector) - OFFSET)),
            gravcomp="1",
        )
        ADD(pad, "joint", type="slide", name=key, axis=vec((-s, 0, 0)))
        ADD(pad, "joint", type="slide", axis="0 0 1", stiffness="32", damping="1.55")
        ADD(
            pad,
            "geom",
            type="box",
            size=vec(SIZE),
            mass=".02",
            friction=".72 .002 .0001",
            solref=".001 1",
            solimp=".98 .999 .0002",
            priority="1",
        )
        ADD(
            actuator,
            "position",
            joint=key,
            kp="1800",
            kv="12",
            forcelimited="true",
            forcerange="-5 5",
        )
    return ET.tostring(root, encoding="unicode")


def contents(seed, count, collector):
    """Randomly orient separated capsule proxies for curled groups of leaves."""
    rng = np.random.default_rng(seed)
    centers = np.array(
        [p for p in np.ndindex(4, 4, 4) if np.linalg.norm(np.subtract(p, 1.5)) < 2.3]
    )
    for p in rng.permutation(centers)[:count]:
        position = (
            (p - 1.5) * 0.00674
            + [0, 0, height(collector) - tool.CY * 0.001]
            + rng.uniform(-0.00015, 0.00015, 3)
        )
        q = rng.normal(size=4)
        yield position, q / np.linalg.norm(q)


def fixture(seed=46956800, count=32, friction=0.45, collector=GLASS):
    if not 1 <= count <= 56 or not 0.05 <= friction <= 1.0:
        raise ValueError("Choose 1–56 clumps and friction in [0.05, 1].")
    root = ET.fromstring(_base(collector))
    world = root.find("worldbody")
    for i, (point, q) in enumerate(contents(seed, count, collector)):
        name = f"tea_{i}"
        leaf = ADD(world, "body", name=name, pos=vec(point), quat=vec(q))
        ADD(leaf, "freejoint", name=name)
        ADD(
            leaf,
            "geom",
            type="capsule",
            size=vec((RADIUS, HALF)),
            mass=str(MASS),
            solref=".00016 1",
            solimp=".95 .999 .0002",
            priority="1",
            friction=vec((friction, 0.00006, 0.00001)),
        )
    return ET.tostring(root, encoding="unicode")


def stroke(t):
    u = np.clip(min(t - HOLD, 0.94 - t) / 0.225, 0, 1)
    return 0.00935 * u * u * (3.0 - 2.0 * u)


def simulate(seed=46956800, count=32, friction=0.45, collector=GLASS):
    """Run at 40 kHz. Record the tool and each freely falling load at 200 Hz."""
    import mujoco as mj

    m = mj.MjModel.from_xml_string(fixture(seed, count, friction, collector))
    d = mj.MjData(m)
    assert [
        m.joint(j).qposadr[0]
        for j in ("left", "right", "coil", "left_arm", "right_arm", "pad_a", "pad_b", "tea_0")
    ] == [0, 1, 2, 3, 4, 5, 7, 9]
    levels, _, radii = np.array(receiver(collector).radial.sections).T
    samples = []
    cargo = []
    peak = pin = penetration = 0.0
    held = count
    for step in range(1, round(TIME / DT) + 1):
        t = step * DT
        d.ctrl[:] = stroke(t)
        mj.mj_step(m, d)
        if abs(d.time - t) > 1.0e-8:
            raise ArithmeticError("Solver reset during squeeze")
        peak = max(peak, np.max(abs(d.actuator_force)))
        pin = max(pin, np.max(np.linalg.norm(d.efc_pos[:6].reshape(-1, 3), axis=1)))
        penetration = max(penetration, np.max(-d.contact.dist, initial=0.0))
        pose = d.qpos[9:].reshape(count, 7)
        if t <= HOLD:
            inside = (
                np.linalg.norm(
                    pose[:, :3] - [0.0, 0.0, height(collector) - tool.CY * 0.001], axis=1
                )
                <= tool.CUP * 0.001
            )
            held = min(held, int(np.sum(inside)))
        if step >= round(HOLD / DT) and step % 200 == 0:
            z = pose[:, 2]
            delivered = (
                (z > levels[0])
                & (z + RADIUS + HALF < levels[-1])
                & (np.linalg.norm(pose[:, :2], axis=1) < np.interp(z, levels, radii))
            )
            samples.append([*d.qpos[:9].round(9).tolist(), int(delivered.sum())])
            cargo.append(pose.copy())
    return {
        "count": count,
        "massG": round(count * MASS * 1000, 4),
        "held": held,
        "peakN": round(float(peak), 5),
        "pinMm": round(float(pin) * 1e3, 6),
        "penetrationMm": round(float(penetration) * 1e3, 6),
        "dt": DT * 200,
        "samples": samples,
    }, np.stack(cargo)


def check(result):
    """Reject a spill, a partially open mechanism or an inaccurate contact solve."""
    states = np.array(result["samples"])
    if (
        result["count"] != result["held"]
        or not np.all(states[-20:, -1] == result["count"])
        or states[0, -1] != 0
        or not np.all(np.abs(states[:, 0:2].max(axis=0) - tool.TRAVEL) < 0.002)
        or np.max(abs(states[-1, :5])) > 0.0001
        or not 0 < result["peakN"] < 5
        or result["pinMm"] > 0.01
        or result["penetrationMm"] > 0.13
    ):
        raise RuntimeError("Incomplete squeeze or excessive contact error")


def build(studio=STUDIO):
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    if __package__:
        from .export_browser import joint
    else:
        from export_browser import joint
    key = tool.IDEALISK
    free = ra.simulation_asset(key)
    rig = ra.load(key, fidelity="L2")
    model = _glb(free)
    if _glb(rig) != model:
        raise ValueError("The test and free infuser must have the same visible parts")
    result, poses = simulate()
    check(result)
    native = dumps(rig)
    packed = np.rint(poses * np.array([100000.0] * 3 + [32767.0] * 4))
    if not np.isfinite(packed).all() or np.max(np.abs(packed)) > 32767:
        raise ValueError("Invalid clump pose")
    file = BytesIO()
    with ZipFile(file, "w") as z:
        for name, data in (
            ("tea.bin", packed.astype("<i2").tobytes()),
            ("glass.glb", _glb(receiver(GLASS))),
        ):
            z.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED, compresslevel=9)
    rotation, translation = orientation(GLASS)
    result.update(
        {
            "sha256": hashlib.sha256(native).hexdigest(),
            "mesh": hashlib.sha256(model).hexdigest(),
            "archive": hashlib.sha256(file.getvalue()).hexdigest(),
            "glass": GLASS,
            "links": {j.name: joint(rig, j) for j in rig.joints},
            "rotation": rotation.tolist(),
            "translation": translation.tolist(),
            "pads": SIZE.tolist(),
            "level": height(GLASS) - OFFSET,
            "start": 0.016,
            "radius": RADIUS,
            "half": HALF,
        }
    )
    dest = studio / "public/tools"
    dest.mkdir(exist_ok=True, parents=True)
    (dest / (key + ".ggg")).write_bytes(native)
    (dest / (key + ".zip")).write_bytes(file.getvalue())
    (studio / "data").mkdir(exist_ok=True, parents=True)
    (studio / "data/squeeze-tests.json").write_text(
        json.dumps({key: result}, separators=(",", ":"), allow_nan=False) + "\n"
    )
    print(
        key,
        result["count"],
        result["peakN"],
        result["pinMm"],
        result["penetrationMm"],
        result["archive"],
    )


if __name__ == "__main__":
    build()
