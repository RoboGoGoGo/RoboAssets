"""Resimulate both recordings from every Extended Models download on CPU."""

import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from robophysics import make

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def verify(path):
    with ZipFile(path) as bundle:
        task = json.loads(bundle.read("task.json"))
        html = bundle.read("replay.html")
        data = json.loads(html.split(b'type="application/json">')[1].split(b"</script>")[0])
    steps = 0
    for run in (data["run"], data["comparison"]["run"]):
        env = make(task, seed=run["seed"])
        state, _ = env.reset()
        np.testing.assert_allclose(state, run["frames"][0]["state"], err_msg=path.stem)
        for frame in run["frames"][1:]:
            state, reward, _, _, info = env.step(frame["action"])
            where = f"{path.stem} step {frame['step']}"
            np.testing.assert_allclose(state, frame["state"], rtol=1e-6, atol=1e-8, err_msg=where)
            np.testing.assert_allclose(reward, frame["reward"], rtol=1e-6, atol=1e-8, err_msg=where)
            if info["success"] != frame["success"]:
                raise ValueError(f"Goal outcome differs at {where}")
            steps += 1
    return steps


if __name__ == "__main__":
    records = json.loads((STUDIO / "data/laboratory.json").read_bytes())
    total = sum(verify(STUDIO / "public/laboratory" / (row["id"] + ".zip")) for row in records)
    print(f"Verified {len(records)} packages, {len(records) * 2} runs and {total} steps")
