"""Check every lab against the two supplied runs and an independent control edit."""

import json
import sys
from pathlib import Path

import numpy as np

STUDIO = Path(__file__).resolve().parents[1] / "studio"
sys.path.insert(0, str(STUDIO / "scripts"))
from simulate_lab import LABS, package, simulate  # noqa: E402


def check(name):
    _, data = package(name)
    main, other = data["run"], data["comparison"]["run"]
    examples = [main, other]
    plans = [[frame["action"] for frame in run["frames"][1:]] for run in examples]
    # For discrete channels, try a rounded midpoint and then a two-stage plan.
    edit = np.mean(plans, axis=0)
    for i, unit in enumerate(main["units"]):
        if unit == "doses":
            edit[:, i] = np.rint(edit[:, i])
    if any(np.array_equal(edit, plan) for plan in plans):
        edit[: max(1, len(edit) // 2)] = plans[0][: max(1, len(edit) // 2)]
        edit[max(1, len(edit) // 2) :] = plans[1][max(1, len(edit) // 2) :]
    if any(np.array_equal(edit, plan) for plan in plans):
        raise ValueError("No independent edit")
    runs = [simulate(name, actions) for actions in [*plans, edit.tolist()]]
    for run in runs:
        json.dumps(run, allow_nan=False)
        assert len(run["frames"]) == main["steps"] + 1
        assert run["names"] and len(run["mesh"]) == len(main["mesh"])
        np.testing.assert_allclose(
            run["frames"][0]["state"], main["frames"][0]["state"], rtol=1e-6, atol=1e-8
        )
        for step, frame in enumerate(run["frames"]):
            assert frame["step"] == step and len(frame["state"]) == len(main["names"])
    changed = []
    for src, dst in zip(examples, runs[:2], strict=True):
        for key in ("state", "reward", "success", "action"):
            a, b = [[frame[key] for frame in run["frames"][1:]] for run in (src, dst)]
            if not np.allclose(a, b, rtol=1e-6, atol=1e-8):
                changed.append(key)

    def signals(run):
        return np.array([frame["state"] for frame in run["frames"]])

    if not any(
        not np.allclose(signals(run), signals(runs[2]), rtol=1e-6, atol=1e-8) for run in runs[:2]
    ):
        raise ValueError("No sensor response")
    return {
        "steps": main["steps"],
        "inputs": len(main["actions"]),
        "sensors": len(main["names"]),
        "drift": sorted(set(changed)),
    }


if __name__ == "__main__":
    results = {}
    for name in LABS:
        try:
            results[name] = check(name)
        except Exception as exc:
            results[name] = {"error": str(exc)[:320]}
        print(name, results[name], flush=True)
    report = STUDIO / "generated/lab-audit.json"
    report.parent.mkdir(exist_ok=True)
    report.write_text(json.dumps(results, indent=2) + "\n")
    if any("error" in row or row["drift"] for row in results.values()):
        raise SystemExit(1)
    print(
        f"Verified {len(results)} packages, {len(results) * 3} runs and {3 * sum(row['steps'] for row in results.values())} steps"
    )
