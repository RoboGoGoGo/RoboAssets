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
