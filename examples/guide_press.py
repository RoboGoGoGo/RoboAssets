"""Drive the two pivots and pull-out basket. Estimate displacement of pre-crushed garlic."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from roboassets.collection import koncis_press as tool
from roboassets.ggg import dumps
from roboassets.robot_xml import _mjcf

STUDIO = Path(__file__).resolve().parents[1] / "studio"
STEP = 0.0005
INTERVAL = 0.02
RADIUS = 12.3
DEPTH = 4.75
LEVEL = 58.0
START = np.deg2rad(75)
TIME = 5.6


def ramp(t, start, end):
    u = min(1.0, max(0.0, (t - start) / (end - start)))
    return u**3 * (10 - 15 * u + 6 * u * u)


def command(t):
    q = START * (1 - ramp(t, 0.16, 1.46)) + tool.TRAVEL * ramp(t, 2.0, 3.48)
    slide = tool.REMOVAL * ramp(t, 3.64, 4.38)
    return tool.coordinates(q, slide)


def aperture():
    # The land is a polygon. Integrate the two 0.08 mm edge breaks as
    # frusta so their volume stays in the basket before material emerges.
    area = 0.0
    for _, _, d in tool._sectors(4):
        nxt = np.roll(d, -1, axis=0)
        area += float(np.sum(d[:, 0] * nxt[:, 1] - d[:, 1] * nxt[:, 0])) / 2
    edge = 0.08
    r = tool.BORE
    return area * r**2, area * (r**2 * tool.DIE + 2 * edge * (edge * r + edge**2 / 3))


def displacement(q, swivel):
    """Integrate the clipped swept height over the circular bed, in cubic mm."""
    if q > np.pi / 4:
        return 0.0, DEPTH, 0.0
    angle = q - swivel
    slope = np.tan(angle)
    x, y, _ = tool.pin(q)
    height = x - tool.STROKE / np.cos(angle) + slope * (y - tool.CY) - tool.FRONT - tool.DIE
    if height - abs(slope) * RADIUS < 0:
        raise ArithmeticError("Press plate penetrated the die")
    change = DEPTH - height
    if change <= -abs(slope) * RADIUS:
        return 0.0, DEPTH, 0.0
    if change >= abs(slope) * RADIUS:
        return np.pi * RADIUS**2 * change, height, slope
    # Unit step integral and first moment above the chord.
    chord = -change / abs(slope)
    half = np.sqrt(max(0, RADIUS**2 - chord**2))
    area = RADIUS**2 * np.arccos(chord / RADIUS) - chord * half
    return change * area + abs(slope) * 2 * half**3 / 3, height, slope


def solve():
    """Computed torque tracking on the actual MJCF, at 2 kHz. No food load."""
    from xml.etree import ElementTree as ET

    import mujoco as mj

    xml = ET.tostring(_mjcf(tool.press_rig()), encoding="unicode")
    model = mj.MjModel.from_xml_string(xml)
    model.opt.timestep = STEP
    model.opt.gravity[:] = [-9.81, 0, 0]
    data = mj.MjData(model)
    n = round(TIME / STEP)
    order = [model.joint(i).name for i in range(model.njnt)]
    targets = np.array(
        [[sample[key] for key in order] for sample in map(command, STEP * np.arange(n + 1))]
    )
    speed = np.gradient(targets, STEP, axis=0)
    accel = np.gradient(speed, STEP, axis=0)
    data.qpos[:] = targets[0]
    error = np.zeros(3)
    samples = []
    for i in range(n + 1):
        diff = targets[i] - data.qpos
        error = np.maximum(error, np.abs(diff))
        if i % round(INTERVAL / STEP) == 0:
            samples.append([float(data.joint(k).qpos[0]) for k in ("lever", "piston", "basket")])
        if i == n:
            break
        data.qacc[:] = accel[i] + 600 * (speed[i] - data.qvel) + 90000 * diff
        mj.mj_inverse(model, data)
        data.qfrc_applied[:] = data.qfrc_inverse
        mj.mj_step(model, data)
        if abs(data.time - (i + 1) * STEP) > 1e-8 or data.ncon:
            raise ArithmeticError(f"Unexpected contact or reset at {i}")
    return np.array(samples), dict(zip(order, error.tolist(), strict=True))


def review():
    poses, error = solve()
    area, capacity = aperture()
    samples = []
    amount, height, slope = 0.0, DEPTH, 0.0
    for q, swivel, slide in poses:
        swept, h, s = displacement(q, swivel)
        if swept > amount:
            amount, height, slope = swept, h, s
        samples.append([*np.round([q, swivel, slide], 9), *np.round([height, slope, amount], 7)])
    return poses, error, samples, area, capacity


def build(studio=STUDIO):
    if __package__:
        from .export_browser import joint
    else:
        from export_browser import joint

    rig = tool.press_rig()
    native = dumps(rig)
    poses, error, samples, area, capacity = review()
    if max(error.values()) > 0.0001 or error["basket"] > 0.000002 or not np.isfinite(poses).all():
        raise ArithmeticError("Press did not track both hinges and the basket")
    if not np.allclose(
        poses[-1], [tool.TRAVEL, tool.TRAVEL - tool.tilt(tool.TRAVEL), tool.REMOVAL], atol=1e-6
    ):
        raise ArithmeticError("Strainer incomplete")
    if np.any(poses[poses[:, 0] < tool.REMOVE_AT, 2] > 1e-6):
        raise ArithmeticError("Early basket release")
    frame, shift = tool.rest()
    # Stand over the outlet, with -X down. Invert the resting pitch first.
    rotation = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]]) @ frame.T
    translation = (rotation @ shift + [tool.CY, 0, LEVEL]) * 0.001
    data = {
        "sha256": sha256(native).hexdigest(),
        "links": {j.name: joint(rig, j) for j in rig.joints},
        "rotation": rotation.tolist(),
        "translation": translation.tolist(),
        "paste": {
            "radius": RADIUS,
            "depth": DEPTH,
            "outletY": LEVEL + tool.FRONT,
            "thickness": tool.DIE,
            "holes": tool.outlets().round(6).tolist(),
            "area": round(area, 7),
            "retained": round(capacity, 7),
        },
        "samples": samples,
        "dt": INTERVAL,
        "step": STEP,
        "peakError": error,
    }
    target = studio / "public/tools"
    target.mkdir(exist_ok=True, parents=True)
    (target / (tool.KONCIS + ".ggg")).write_bytes(native)
    index = studio / "data/press-tests.json"
    index.parent.mkdir(exist_ok=True, parents=True)
    index.write_text(json.dumps({tool.KONCIS: data}, separators=(",", ":"), allow_nan=False) + "\n")
    print(tool.KONCIS, len(samples), "poses", round((samples[-1][-1] - capacity) / 1000, 3), "mL")


if __name__ == "__main__":
    build()
