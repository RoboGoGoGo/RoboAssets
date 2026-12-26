import json
import subprocess
import sys
from collections import defaultdict

import numpy as np
import pytest

import roboassets as ra
from roboassets.modules import MODULES
from roboassets.series import OPEN, RECIPES


def test_dimensioned_lines():
    lines = defaultdict(list)
    for e in ra.search():
        width = e.width_mm
        if width is None:
            continue
        name, suffix = e.name.rsplit("_", 1)
        assert suffix == f"{width}mm"
        model = ra.load(e.name)
        assert np.ptp(model.bounds[:, 0]) * 1000 == pytest.approx(width)
        lines[name].append((width, sum(p.mass for p in model.parts)))
    assert len(lines) == 1160
    for sizes in lines.values():
        widths, masses = zip(*sizes, strict=True)
        assert len(set(widths)) == len(widths) == 5
        if masses[0] > 0 and len(set(masses)) > 1:
            assert all(a < b for a, b in zip(masses, masses[1:], strict=False))


def test_exact_width_and_cli():
    # The 60 mm is the screwdriver shaft length, not a stocked width.
    identifier = "pbr_wiha_softfinish_pozidriv_screwdriver_0_x_60mm"
    assert ra.search(identifier)[0].width_mm is None
    assert not ra.search(identifier, width_mm=60)
    hits = ra.search("jar", width_mm=90)
    assert hits and all(e.name.endswith("_90mm") for e in hits)
    assert not ra.search("salad bowl", width_mm=90)
    for width in (0, -2, True, 1.2):
        with pytest.raises(ValueError):
            ra.search(width_mm=width)
    cmd = [sys.executable, "-m", "roboassets"]
    result = subprocess.check_output([*cmd, "list", "salad bowl", "--width-mm", "190"], text=True)
    assert result.strip() == "salad_bowl_190mm\tmixing_bowls\tfree"
    record = subprocess.check_output(
        [*cmd, "show", "salad_bowl_190mm", "--fidelity", "L1"], text=True
    )
    assert json.loads(record)["schema"] == "roboassets/3"
    assert ra.Asset.loads(record) == ra.load("salad_bowl_190mm", fidelity="L1")


def test_vessel_geometry():
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame

    for name, spec in RECIPES.items():
        if spec.family not in OPEN:
            continue
        model = ra.load(name, fidelity="L1")
        assert model.radial.capacity > 0
        assert ra.load(name, fidelity="L3").radial == model.radial
        frame, solid = body_frame(model)
        assert solid.volume > 0 and 0 < frame[2, 3] < model.bounds[1, 2]
        assert len(solid.parts) == 1 + model.radial.sides * (len(model.radial.sections) - 1)


def test_linear_mechanisms_have_clear_strokes():
    for name, spec in MODULES.items():
        if spec.motion != "articulated":
            continue
        model = ra.load(name)
        (joint,) = model.joints
        if joint.pivot is not None:
            continue
        delta = np.multiply(joint.axis, joint.travel)
        for p in model.parts:
            if not p.collision or p.link != joint.name:
                continue
            lower = p.center - p.half + np.minimum(0, delta)
            upper = p.center + p.half + np.maximum(0, delta)
            for other in model.parts:
                if other.collision and other.link == "fixed":
                    overlap = np.minimum(upper, other.center + other.half) - np.maximum(
                        lower, other.center - other.half
                    )
                    assert min(overlap) < 1e-9, (name, p.name, other.name)
