"""Build the on-demand Studio replays from solved fluid and rigid-body positions."""

import argparse
import hashlib
import io
import json
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from pour_glass import pour
from serve_ladle import serve
from whisk_water import BOWL, changed_sides, whisk

import roboassets as ra
from roboassets.collection.ladle_contact import Cavity
from roboassets.collection.ladles import LADLES
from roboassets.collection.tool_contact import DOUGH_WHISK, WHISK_TOOLS
from roboassets.exchange import _glb
from roboassets.glassware import PICARDIE

MODELS = (*LADLES, *PICARDIE, *sorted(WHISK_TOOLS))
STUDIO = Path(__file__).resolve().parents[1] / "studio"
STEP = 0.02
QUANTUM = 0.00025


def capture(name):
    """Keep every second 10 ms sample, including the initial and final states."""
    time, x, poses, volume = [], [], [], []

    def record(scene, t):
        if round(t * 100) % 2:
            return
        time.append(t)
        x.append((scene.water.x + scene.origin).astype(np.float32))
        row = []
        for body in scene.bodies:
            r = body.rotation @ body.solid.axes.T
            row.append(np.c_[r, body.position - r @ body.solid.center])
        poses.append(row)
        held, outside = scene.volumes()
        volume.append([*held.values(), outside])

    simulate = whisk if name in WHISK_TOOLS else serve if name in LADLES else pour
    scene = simulate(name, record)
    keys = [*scene.volumes()[0], "outside"]
    return {"time": time, "x": x, "poses": poses, "volume": volume, "keys": keys}


def archive(name, *, time, x, poses, volume, keys):
    """Quantize the positions, keeping the measured volumes separate and exact."""
    if name not in MODELS:
        raise ValueError(f"No guided water test for {name!r}")
    if name in WHISK_TOOLS:
        held, n = "whisk", 131
        actors = {"bowl": BOWL, held: name}
    elif name in LADLES:
        held, n = "ladle", 181
        actors = {"source": "batter_bowl_190mm", "receiver": "bowl", held: name}
    else:
        held, n = "glass", 166
        actors = {held: name, "receiver": "bowl"}
    if len(time) != n or not np.allclose(time, np.arange(n) * STEP, rtol=0, atol=1e-9):
        raise ValueError("Expected a complete replay at 50 Hz")
    vessels = set(actors) - {"whisk"}
    if len(keys) != len(vessels) + 1 or set(keys) != {*vessels, "outside"}:
        raise ValueError("Expected one volume column per vessel plus outside")
    if np.shape(poses) != (n, len(actors), 3, 4) or not np.isfinite(poses).all():
        raise ValueError("Expected a finite pose for every body at every frame")
    q = np.rint(np.asarray(x, float) / QUANTUM)
    if q.ndim != 3 or q.shape[0] != n or q.shape[2] != 3 or q.shape[1] == 0:
        raise ValueError("Expected 3D particle positions at every frame")
    if not np.isfinite(q).all() or np.abs(q).max() >= 32768:
        raise ValueError("Particle coordinates exceed the replay range")
    samples = q.astype("<i2").tobytes()
    q[1:] -= q[:-1]
    if np.abs(q).max() >= 32768:
        raise ValueError("Particle motion exceeds the replay range")
    # The volume units are integer microlitres. They refer to the original
    # (unrounded) particle positions in the solver.
    ul = np.rint(np.asarray(volume) * 1e9)
    if (
        ul.shape != (n, len(keys))
        or not np.allclose(ul * 1e-9, volume, rtol=0, atol=1e-12)
        or not (ul >= 0).all()
        or (ul % 125).any()
        or not (ul.sum(axis=1) == q.shape[1] * 125).all()
    ):
        raise ValueError("Particle counts and recorded volumes disagree")
    ul = ul.astype("int64")
    if name in WHISK_TOOLS:
        if tuple(keys) != ("bowl", "outside") or ul[0, 0] == 0:
            raise ValueError("Expected a filled mixing bowl")
    elif ul[-1, list(keys).index("receiver")] == 0:
        raise ValueError("No water reached the receiver")
    model = _glb(ra.simulation_asset(name))
    meta = {
        "model": name,
        "mesh": hashlib.sha256(model).hexdigest(),
        "held": held,
        "bodies": list(actors),
        "profiles": [
            [[z, inner] for z, _, inner in ra.load(key, fidelity="L3").radial.sections]
            if key != name or name in PICARDIE
            else []
            for key in actors.values()
        ],
        "columns": list(keys),
        "volume": ul.tolist(),
        "poses": np.round(poses, 8).reshape(len(time), len(actors), 12).tolist(),
        "step": STEP,
        "quantum": QUANTUM,
        "particles": q.shape[1],
    }
    if name in WHISK_TOOLS:
        meta["changedSides"] = changed_sides(x, poses).round(2).tolist()
    if name == DOUGH_WHISK:
        meta["fluid"] = "batter"
    if name in LADLES:
        cavity = Cavity(ra.simulation_asset(name))
        meta["cavity"] = {
            "body": list(actors).index("ladle"),
            "center": cavity.center.tolist(),
            "normal": cavity.upright[2].tolist(),
            "rays": np.round((cavity.upright.T @ cavity.basis).T.ravel(), 8).tolist(),
            "reach": float(cavity.extent.max() + 0.014),
        }
    script = STUDIO / "scripts" / "water-levels.mjs"
    result = subprocess.run(
        ["node", "--experimental-strip-types", str(script)],
        input=json.dumps(meta, allow_nan=False).encode() + b"\n" + samples,
        stdout=subprocess.PIPE,
        check=True,
    )
    meta["levels"] = json.loads(result.stdout)
    entries = {
        "scene.json": json.dumps(meta, separators=(",", ":"), allow_nan=False).encode(),
        "deltas.bin": q.astype("<i2").tobytes(),
        **{key + ".glb": _glb(ra.load(n, fidelity="L3")) for key, n in actors.items() if n != name},
    }
    buffer = io.BytesIO()
    with ZipFile(buffer, "w") as z:
        for key, data in entries.items():
            z.writestr(ZipInfo(key), data, compress_type=ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def publish(name, raw, studio=STUDIO):
    directory = studio / "public" / "water"
    directory.mkdir(exist_ok=True, parents=True)
    index = studio / "data" / "water.json"
    data = json.loads(index.read_text()) if index.exists() else {}
    target = directory / (name + ".zip")
    target.write_bytes(raw)
    data[name] = {
        "action": "Mix"
        if name == DOUGH_WHISK
        else "Whisk"
        if name in WHISK_TOOLS
        else "Serve"
        if name in LADLES
        else "Pour",
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    index.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(name, len(raw), data[name]["sha256"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=[*MODELS, "all"], default="all", nargs="?")
    args = parser.parse_args()
    for model in MODELS if args.name == "all" else (args.name,):
        publish(model, archive(model, **capture(model)))
