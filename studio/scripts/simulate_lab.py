"""Run one verified Studio task with bounded inputs in a fresh CPU environment."""

import hashlib
import json
import math
import sys
from pathlib import Path
from zipfile import ZipFile

STUDIO = Path(__file__).resolve().parents[1]
SIBLING = STUDIO.parents[1] / "robophysics"
if (SIBLING / "robophysics").is_dir():
    sys.path.insert(0, str(SIBLING))

from robophysics import viewer  # noqa: E402

LABS = {row["id"]: row for row in json.loads((STUDIO / "data/laboratory.json").read_bytes())}


def package(name):
    if not isinstance(name, str) or name not in LABS:
        raise ValueError("Unknown laboratory")
    path = STUDIO / "public/laboratory" / (name + ".zip")
    if hashlib.sha256(path.read_bytes()).hexdigest() != LABS[name]["sha256"]:
        raise RuntimeError("Laboratory package does not match the index")
    with ZipFile(path) as bundle:
        task = json.loads(bundle.read("task.json"))
        html = bundle.read("replay.html")
    data = json.loads(html.split(b'type="application/json">')[1].split(b"</script>")[0])
    return task, data


def simulate(name, actions):
    task, data = package(name)
    original = data["run"]
    if not isinstance(actions, list) or not 1 <= len(actions) <= original["steps"]:
        raise ValueError("Invalid number of steps")
    for row in actions:
        if not isinstance(row, list) or len(row) != len(original["actions"]):
            raise ValueError("Invalid input count")
        for x, lo, hi, unit in zip(
            row, original["low"], original["high"], original["units"], strict=True
        ):
            if type(x) not in (int, float) or not lo <= x <= hi or not math.isfinite(x):
                raise ValueError("Input outside task limits")
            if unit == "doses" and x != int(x):
                raise ValueError("Use a whole number of doses")
    run = viewer.record(task, actions, seed=original["seed"])
    for key in ("actions", "names", "low", "high", "units", "hz", "steps"):
        value = list(run[key]) if isinstance(original[key], list) else run[key]
        if value != original[key]:
            raise RuntimeError(f"Incompatible RoboPhysics {key}")
    run["example"] = name
    return run


if __name__ == "__main__":
    request = json.load(sys.stdin)
    try:
        result = simulate(request["id"], request["actions"])
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))
    except (ValueError, ArithmeticError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
