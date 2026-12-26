"""Build the Extended Models laboratory from the sibling RoboPhysics recordings."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from robophysics import viewer

from roboassets import lab_models

ROOT = Path(__file__).resolve().parents[1]
PHYSICS = ROOT.parent / "robophysics"
REVISION = "0e19970fcd273fde89a565c6ebd7c138f69bc42a"
# Keep the original IDs for loading and replay. Related trials share a card.
GROUPS = {
    "Vacuum pickup": ("vacuum_pick", "curved_pick"),
    "Fabric folding": ("fold", "napkin"),
    "Paired compression": ("squeeze", "stiffening"),
    "Indentation and rebound": ("indent", "recovery", "strike"),
    "Sphere in water": ("entry", "plunge"),
}
CREDIT = f"""RoboAssets laboratory models by RoboGoGoGo contributors
https://github.com/RoboGoGoGo/RoboAssets/blob/main/docs/lab-models.md
https://github.com/RoboGoGoGo/RoboPhysics/tree/{REVISION}

model.json   RoboAssets model with link meshes expanded, in SI units
task.json    Original RoboPhysics task including the controller interface
replay.html  Open locally to inspect the recorded run and comparison

Original task, newly recorded with seed 42. Software is Apache-2.0 (LICENSE).
Original models and media are CC BY 4.0 (LICENSE-CONTENT).
https://creativecommons.org/licenses/by/4.0/
"""


def export(output):
    if Path(viewer.__file__).resolve().parents[1] != PHYSICS.resolve():
        raise ValueError("Use the sibling RoboPhysics checkout on PYTHONPATH")
    if check_output(["git", "rev-parse", "HEAD"], cwd=PHYSICS, text=True).strip() != REVISION:
        raise ValueError("Review and update the source revision before exporting")
    if check_output(["git", "status", "--porcelain", "--", "robophysics"], cwd=PHYSICS):
        raise ValueError("RoboPhysics source differs from the credited revision")
    public = output / "public" / "laboratory"
    public.mkdir(parents=True, exist_ok=True)
    (output / "data").mkdir(parents=True, exist_ok=True)
    resources = lab_models.resources()
    for path, content in resources.items():
        if content != (PHYSICS / "robophysics" / path).read_bytes():
            raise ValueError(f"RoboPhysics needs an asset sync for {path}")
    source = (ROOT / "src/roboassets/data/instruments.js").read_text()
    rows = re.findall(r'^  (\w+): \["([^"]+)", "([^"]+)",', source, re.M)
    if {row[0] for row in rows} != set(lab_models.names()):
        raise ValueError("Instrument display names do not match the library")
    cards = {key: label for label, ids in GROUPS.items() for key in ids}
    records = []
    with TemporaryDirectory() as folder:
        for key, title, category in rows:
            if category == "Robots":
                continue
            page = Path(folder) / (key + ".html")
            viewer.export(page, key, seed=42, compare=True)
            replay = page.read_bytes()
            page.unlink()
            payload = replay.split(b'type="application/json">')[1].split(b"</script>")[0]
            data = json.loads(payload)
            run = data["run"]
            package = PHYSICS / "robophysics"
            task = (package / "tasks_data" / (key + ".json")).read_bytes()
            spec = json.loads(task)
            model = lab_models.load(key)
            if (
                data["scenes"]
                or run["example"] != key
                or data["comparison"]["run"]["example"] != key
                or resources["viewer_data/models.js"] not in replay
                or spec["instruction"] != run["instruction"]
                or spec["control_hz"] != run["hz"]
                or spec["max_steps"] != run["steps"]
                or spec["kwargs"]["scene"].get("model") != model.get("model")
            ):
                raise ValueError(f"Recording, task or model mismatch for {key}")
            photo = (package / "viewer_data/previews" / (key + ".jpg")).read_bytes()
            (public / (key + ".jpg")).write_bytes(photo)
            path = public / (key + ".zip")
            with ZipFile(path, "w") as bundle:
                for name, body in {
                    "model.json": json.dumps(model, separators=(",", ":"), allow_nan=False),
                    "task.json": task,
                    "replay.html": replay,
                    "README.txt": CREDIT,
                    "LICENSE": (ROOT / "LICENSE").read_bytes(),
                    "LICENSE-CONTENT": (ROOT / "LICENSE-CONTENT").read_bytes(),
                }.items():
                    bundle.writestr(
                        ZipInfo(name), body, compress_type=ZIP_DEFLATED, compresslevel=9
                    )
            records.append(
                {
                    "id": key,
                    "title": title,
                    "category": category,
                    "group": cards.get(key, title),
                    "instruction": run["instruction"],
                    "comparison": data["comparison"]["label"],
                    "steps": run["steps"],
                    "hz": run["hz"],
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "preview": hashlib.sha256(photo).hexdigest(),
                }
            )
    records.sort(key=lambda row: row["title"])
    (output / "data/laboratory.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    )
    print(f"{len(records)} recordings in {len({r['group'] for r in records})} groups")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "studio")
    export(parser.parse_args().output)
