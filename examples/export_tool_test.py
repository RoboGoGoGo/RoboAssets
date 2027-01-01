"""Record a native press and spring return for a hand tool's Studio preview."""

import hashlib
import json
from pathlib import Path

from export_browser import joint

import roboassets as ra
from roboassets.collection.scoops import IDEALISK
from roboassets.exchange import _glb
from roboassets.ggg import dumps

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def press(rig):
    """Apply torque to the lever only. Record every 10 ms of the 1 kHz simulation."""
    (j,) = rig.joints
    tool = ra.Place("tool", rig)
    world = ra.make_world([tool], dt=0.001)
    drive = world.key(f"tool.{j.name}", "effort")
    position = world.key(f"tool.{j.name}", "q")
    samples = [0.0]
    for step in range(1, 81):
        fraction = min(1, max(0, (step - 8) / 26))
        force = 0.041 * (fraction**2 * (3 - 2 * fraction)) if step <= 52 else 0.0
        state = world.step({drive: force}, steps=10)
        samples.append(round(state[position] / j.travel, 8))
    if min(samples) < 0 or max(samples) != 1 or samples[-1] != 0:
        raise RuntimeError("Expected one full stroke and return to rest")
    return samples


def build(name=IDEALISK):
    free = ra.load(name, fidelity="L1")
    rig = ra.load(name, fidelity="L2")
    if _glb(rig) != _glb(free):
        raise ValueError("Both modes require a common set of visible parts")
    (j,) = rig.joints
    points = ra.Place("tool", rig).interaction_points()
    raw = dumps(rig)
    result = {
        "joint": joint(rig, j),
        "disc": points["disc"].tolist(),
        "dt": 0.01,
        "release": 52,
        "samples": press(rig),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    return raw, result


if __name__ == "__main__":
    data = {}
    dest = STUDIO / "public/tools"
    dest.mkdir(exist_ok=True)
    for key in (IDEALISK,):
        blob, data[key] = build(key)
        (dest / f"{key}.ggg").write_bytes(blob)
        print(key, len(blob), data[key]["sha256"])
    (STUDIO / "data/tool-tests.json").write_text(json.dumps(data, indent=2) + "\n")
