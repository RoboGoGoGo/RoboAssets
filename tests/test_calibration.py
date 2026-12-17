import json
import subprocess
import sys
from pathlib import Path

import pytest

import roboassets as ra


def test_trial_splits(tmp_path):
    script = Path(__file__).parents[1] / "examples" / "calibrate.py"
    csv = tmp_path / "input.csv"
    output = tmp_path / "example.json"
    cmd = [
        sys.executable,
        str(script),
        "cup",
        str(csv),
        str(output),
        "--support-friction",
        "1",
        "--reference",
        "synthetic",
        "--fidelity",
        "L1",
    ]
    data = "trial,split,mass_kg,slip_deg\na,fit,0.18,45\nb,fit,0.22,45\n"
    for extra in ("", "b,check,0.25,35\n", "c,check,-1,40\n"):
        csv.write_text(data + extra)
        assert subprocess.run(cmd, capture_output=True).returncode != 0
        assert not output.exists()
    csv.write_text(data + "c,check,0.25,35\n")
    result = json.loads(subprocess.check_output(cmd))
    assert result["mass_rmse_kg"] == pytest.approx(0.05)
    assert result["slip_rmse_deg"] == pytest.approx(10)
    model = ra.Asset.loads(output.read_text())
    assert model.fidelity == "L1"
    assert model.parts[0].mass == pytest.approx(0.2)
    assert model.parts[0].friction == pytest.approx(1.0)
    assert model.parts[0].mass_source.uncertainty == pytest.approx(0.02)


def test_verify_mass_and_slip():
    rows = [
        {"trial": "1", "split": "fit", "mass_kg": 0.2, "slip_deg": 45},
        {"trial": "2", "split": "fit", "mass_kg": 0.22, "slip_deg": 45},
        {"trial": "3", "split": "check", "mass_kg": 0.23, "slip_deg": 44},
    ]
    model, result = ra.calibrate(
        ra.reference("mug"), rows, support_friction=1, reference="synthetic"
    )
    restored = ra.Asset.loads(model.dumps())
    limits = {"mass_rmse_kg": 0.03, "slip_rmse_deg": 1.1}
    assert ra.verify_calibration(restored, rows, json.loads(json.dumps(result)), **limits)
    assert not ra.verify_calibration(model, rows, result, mass_rmse_kg=0.01, slip_rmse_deg=1.1)
    with pytest.raises(ValueError, match="tolerances"):
        ra.verify_calibration(model, rows, result, mass_rmse_kg=0.01)
    with pytest.raises(ValueError, match="Model changed"):
        ra.verify_calibration(ra.customize(model, scale=1.05), rows, result, **limits)
    with pytest.raises(ValueError, match="report changed"):
        ra.verify_calibration(model, rows, dict(result, slip_rmse_deg=0), **limits)


@pytest.mark.parametrize(
    ("name", "joint", "unit"), [("drawer", "drawer_0", "N"), ("scissors", "blade", "N m")]
)
def test_joint_fit(name, joint, unit):
    rows = [
        {"trial": "1", "split": "fit", "velocity": 0.1, "effort": 1.5},
        {"trial": "2", "split": "fit", "velocity": -0.3, "effort": -3.5},
        {"trial": "3", "split": "check", "velocity": -0.2, "effort": -2.6},
    ]
    old = ra.reference(name)
    fitted, report = ra.calibrate_joint(old, joint, rows, reference="synthetic")
    assert fitted.joints[1:] == old.joints[1:]
    assert fitted.joints[0].resistance == pytest.approx(0.5)
    assert fitted.joints[0].damping == pytest.approx(10)
    assert report["effort_unit"] == unit
    assert report["effort_rmse"] == pytest.approx(0.1)
    assert ra.verify_calibration(ra.Asset.loads(fitted.dumps()), rows, report, effort_rmse=0.11)
    assert not ra.verify_calibration(fitted, rows, report, effort_rmse=0.09)
    rows[-1]["trial"] = "changed"
    with pytest.raises(ValueError, match="Trial data"):
        ra.verify_calibration(fitted, rows, report, effort_rmse=0.11)
    rows[1]["velocity"] = -0.1
    with pytest.raises(ValueError, match="magnitudes"):
        ra.calibrate_joint(old, joint, rows, reference="synthetic")
    rows[1]["velocity"] = -0.3
    rows[1]["effort"] = -1
    constrained, _ = ra.calibrate_joint(old, joint, rows, reference="synthetic")
    assert constrained.joints[0].damping == 0
    assert constrained.joints[0].resistance == pytest.approx(1.25)
    rows[0]["velocity"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        ra.calibrate_joint(old, joint, rows, reference="synthetic")


def test_fitted_drawer_steady_speed():
    pytest.importorskip("robophysics")
    rows = [
        {"trial": str(i), "split": group, "velocity": v, "effort": force}
        for i, (group, v, force) in enumerate(
            [("fit", 0.05, 2), ("fit", -0.2, -5), ("check", 0.1, 3)]
        )
    ]
    asset, report = ra.calibrate_joint(
        ra.reference("drawer"), "drawer_0", rows, reference="synthetic"
    )
    assert ra.verify_calibration(asset, rows, report, effort_rmse=1e-6)
    world = ra.make_world([ra.Place("bench", asset)])
    world.step({world.key("bench.drawer_0", "effort"): 3}, steps=400)
    assert world.observe()[world.key("bench.drawer_0", "v")] == pytest.approx(0.1, abs=1e-4)
