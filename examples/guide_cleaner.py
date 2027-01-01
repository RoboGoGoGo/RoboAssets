"""Drive the OXO press against 44 independent blocks and reverse its cleaning comb."""

import json
from hashlib import sha256
from io import BytesIO
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

from roboassets.collection import oxo_press as tool
from roboassets.exchange import _glb
from roboassets.ggg import dumps
from roboassets.robot_xml import _mjcf, vec

if __package__:
    from .export_browser import joint
    from .guide_press import ramp
else:
    from export_browser import joint
    from guide_press import ramp

STUDIO = Path(__file__).resolve().parents[1] / "studio"
STEP = 0.0001
INTERVAL = 0.02
DURATION = 5.6
TILT = 18.0
HALF_MM = np.array([1.016, 1.346, 1.017])
COUNT = sum(tool.HOLES)


def command(t):
    start, approach = np.deg2rad([74, 274])
    return (
        start * (1 - ramp(t, 0.125, 1.1))
        + approach * ramp(t, 1.5, 3.63)
        + (tool.TRAVEL - approach) * ramp(t, 3.72, 5.18)
    )


def frame(tilt):
    """Map the laid-down tool into a working pose with the chamber tipped down."""
    phi = np.deg2rad(tilt)
    s, c = np.sin(phi), np.cos(phi)
    axes = tool.rest()[0] @ tool.rotate(tool.FACE, 1)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ axes.T


def setup(tilt, step):
    """Place one free plug per opening. Only the lever receives an effort."""
    import mujoco as mj

    root = _mjcf(tool.press_rig())
    root.find("compiler").set("inertiafromgeom", "auto")
    world = root.find("worldbody")
    basis = tool.rest()[0] @ tool.rotate(tool.FACE, 1)
    quat = np.empty(4)
    mj.mju_mat2Quat(quat, basis.ravel())
    for i, (u, z) in enumerate(tool.outlets()):
        center = tool.place(tool._orient([u, -4.69, z])) * 0.001
        body = ET.SubElement(world, "body", name=f"plug{i}", pos=vec(center), quat=vec(quat))
        ET.SubElement(body, "freejoint")
        ET.SubElement(
            body,
            "geom",
            name=f"load{i}",
            type="box",
            size=vec(HALF_MM * 0.001),
            density="1040",
            priority="1",
            friction=".43 .00003 .00001",
            solref=f"{2.55 * step:.7f} 1",
            solimp=".98 .999 .00003",
            condim="4",
        )
    m = mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    m.opt.timestep = step
    m.opt.gravity[:] = -9.81 * frame(tilt)[2]
    m.opt.solver = mj.mjtSolver.mjSOL_NEWTON
    m.opt.cone = mj.mjtCone.mjCONE_ELLIPTIC
    m.opt.iterations = 20
    return m, basis[:, 1]


def cleared(poses, normal):
    """The trailing corner must clear the entire thickness of the die."""
    import mujoco as mj

    centers = (poses[:, :3] - tool.place([0.0, 0.0, 0.0]) * 0.001) @ normal * 1000
    radii = np.empty(len(centers))
    matrix = np.empty(9)
    for j, quat in enumerate(poses[:, 3:]):
        mj.mju_quat2Mat(matrix, quat)
        radii[j] = np.abs(normal @ matrix.reshape(3, 3)) @ HALF_MM
    return centers + radii < tool.INSIDE


def retained(poses):
    """Check all eight corners against the die, rounded cup and sloping lip."""
    import mujoco as mj

    offsets = np.array(list(product((-1.0, 1.0), repeat=3))) * HALF_MM
    matrix = np.empty(9)
    corners = []
    for pose in poses:
        mj.mju_quat2Mat(matrix, pose[3:])
        corners.append(offsets @ matrix.reshape(3, 3).T + pose[:3] * 1000)
    frame, shift = tool.rest()
    u, v, z = np.moveaxis((corners + shift) @ frame @ tool.rotate(tool.FACE, 1), -1, 0)
    r = np.hypot(np.maximum(u - tool.CROWN, 0), z)
    # Allow up to 10 microns for solver compression against the side wall.
    inside = (r <= tool.CUP + 0.01) & (u > tool.ENTRY) & (v < tool.INSIDE) & (v > tool._lip(u))
    return np.all(inside, axis=1)


def simulate(tilt=TILT, step=STEP):
    import mujoco as mj

    model, normal = setup(tilt, step)
    data = mj.MjData(model)
    n = round(DURATION / step)
    q = np.array(list(map(command, step * np.arange(n + 1))))
    speed = np.gradient(q, step)
    accel = np.gradient(speed, step)
    data.qpos[0] = q[0]
    mj.mj_forward(model, data)
    # Record actual contacts with the flat ram, die and cleaner separately.
    loads = np.full(model.ngeom, -1)
    parts = np.full(model.ngeom, -1)
    for i in range(COUNT):
        loads[model.geom(f"load{i}").id] = i
    for i, (_, member) in enumerate(tool.blocks()):
        parts[model.geom_dataid == model.mesh(f"convex_{i}").id] = member
    touched = np.zeros((COUNT, len(tool.surfaces())), dtype=bool)
    error = depth = effort = 0.0
    samples = []
    bodies = []
    out = np.zeros(COUNT, dtype=bool)
    j = tool.linkage()
    for i in range(n + 1):
        diff = q[i] - data.qpos[0]
        error = max(error, abs(diff))
        if i % round(INTERVAL / step) == 0:
            poses = data.qpos[1:].reshape(COUNT, 7).copy()
            bodies.append(poses)
            out |= cleared(poses, normal)
            samples.append([float(data.qpos[0]), int(out.sum()), int(touched[:, 6].sum())])
        if i == n:
            break
        # Inertia feed-forward plus position and velocity feedback. The plug
        # velocities, contacts and free motion all come from the solver.
        data.qfrc_applied[0] = (
            data.qfrc_bias[0]
            + model.dof_M0[0] * (accel[i] + 480 * (speed[i] - data.qvel[0]) + 57600 * diff)
            + j.damping * speed[i]
            + j.resistance * np.tanh(speed[i] / 0.3)
        )
        effort = max(effort, abs(data.qfrc_applied[0]))
        mj.mj_step(model, data)
        if abs(data.time - (i + 1) * step) > 1e-8:
            raise ArithmeticError("Unexpected solver reset")
        if data.ncon:
            depth = max(depth, -data.contact.dist.min())
            g = data.contact.geom
            for h in (g, g[:, ::-1]):
                a, b = loads[h[:, 0]], parts[h[:, 1]]
                ok = (a >= 0) & (b >= 0)
                touched[a[ok], b[ok]] = True
    poses = np.asarray(bodies)
    summary = {
        "peakErrorRad": float(error),
        "overlapMm": float(depth * 1000),
        "peakTorqueNm": float(effort),
        "pressed": int(touched[:, 6].sum()),
        "cleaned": int(touched[:, 10].sum()),
        "seated": int(touched[:, 4].sum()),
        "cleared": int(out.sum()),
        "fullyClearAtEnd": int(cleared(poses[-1], normal).sum()),
        "inCup": int(retained(poses[-1]).sum()),
        "excursionMm": float(
            np.linalg.norm(poses[:, :, :3] - poses[0, :, :3], axis=2).max() * 1000
        ),
    }
    return summary, samples, poses


def check(summary):
    if any(
        summary[key] != COUNT
        for key in ("pressed", "cleaned", "seated", "cleared", "fullyClearAtEnd", "inCup")
    ):
        raise ArithmeticError(f"Missed plug in reverse stroke {summary}")
    if (
        summary["overlapMm"] > 0.09
        or summary["peakErrorRad"] > 0.0005
        or summary["excursionMm"] > 60
        or summary["peakTorqueNm"] > 0.25
    ):
        raise ArithmeticError(f"Check force, clearance or escape {summary}")


def build(studio=STUDIO):
    summary, samples, poses = simulate()
    print(summary, flush=True)
    check(summary)
    rig = tool.press_rig()
    native = dumps(rig)
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        z.writestr(
            ZipInfo("residue.bin"),
            poses.astype("<f4").tobytes(),
            compress_type=ZIP_DEFLATED,
            compresslevel=9,
        )
    rotation = frame(TILT)
    translation = (rotation @ tool.rest()[1] + [0, 0, 164]) * 0.001
    center = tool.place(tool._orient([tool.outlets()[:, 0].mean(), -9.5, 0]))
    meta = {
        "sha256": sha256(native).hexdigest(),
        "archive": sha256(buf.getvalue()).hexdigest(),
        "mesh": sha256(_glb(rig)).hexdigest(),
        "drive": joint(rig, rig.joints[0]),
        "rotation": rotation.tolist(),
        "translation": translation.tolist(),
        "chamber": (rotation @ center * 0.001 + translation).tolist(),
        "residue": COUNT,
        "halfMm": HALF_MM.tolist(),
        "tilt": TILT,
        "dt": INTERVAL,
        "step": STEP,
        "samples": samples,
        "result": summary,
    }
    target = studio / "public/tools"
    target.mkdir(exist_ok=True, parents=True)
    (target / (tool.OXO + ".ggg")).write_bytes(native)
    (target / (tool.OXO + ".zip")).write_bytes(buf.getvalue())
    path = studio / "data/cleaner-tests.json"
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps({tool.OXO: meta}, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    build()
