import json
import subprocess
import sys

import numpy as np
import pytest

import roboassets as ra


def test_designs_and_interpolation():
    names = set()
    for t in ra.designs():
        assert t.key not in names
        names.add(t.key)
        assert all(ra.design_for(name) == t for name in t.preset_ids)
        assert ra.create(t.key) == ra.load(t.default_id)
        if t.widths_mm:
            for w in t.widths_mm:
                assert ra.create(t.key, width_mm=w) == ra.load(f"{t.key.split('/')[1]}_{w}mm")
            w = t.widths_mm[0] + 1
            model = ra.create(t.key, width_mm=w)
            assert np.ptp(model.bounds[:, 0]) * 1000 == pytest.approx(w)
            assert ra.Asset.loads(model.dumps()) == model
            if t.motion == "free":
                detailed = ra.create(t.key, width_mm=w, fidelity="L1")
                assert detailed.compound or detailed.radial
                np.testing.assert_allclose(detailed.bounds, model.bounds)
    assert len(names) == 20_680  # Full 0.21.0 inventory, including the archive.
    presets = [name for t in ra.designs() for name in t.preset_ids]
    assert sorted(presets) == sorted(e.name for e in ra.search())
    assert ra.create("soap_pump").joints
    assert ra.create("dispensers/soap_pump", width_mm=78).movable
    with pytest.raises(ValueError, match="Ambiguous"):
        ra.create("soap_pump", width_mm=80)


def test_find_and_build_an_intermediate_width():
    castles = ra.designs(family="toy_castles")
    assert len(castles) == 6
    for width in (134, 191, 203, 226):
        assert ra.designs(family="toy_castles", width_mm=width) == castles
    assert not ra.designs(family="toy_castles", width_mm=133)
    assert not ra.designs(family="toy_castles", width_mm=227)
    assert not ra.search(family="toy_castles", width_mm=191)
    for invalid in (True, 0, -5, 191.5):
        with pytest.raises(ValueError, match="positive integer"):
            ra.designs(width_mm=invalid)
    (design,) = ra.designs("sandstone citadel", width_mm=191)
    assert ra.design_for("sandstone_citadel_203mm") == design
    with pytest.raises(KeyError):
        ra.design_for("sandstone_citadel_191mm")
    model = ra.create(design.key, width_mm=191, fidelity="L1")
    assert ra.create("sandstone_citadel_203mm", width_mm=191, fidelity="L1") == model
    assert ra.create("sandstone_citadel_203mm") == ra.load("sandstone_citadel_203mm")
    placed = ra.Place("citadel", model)
    np.testing.assert_allclose(np.ptp(placed.bounds, axis=0) * 1000, (191, 85, 127))
    assert model.compound
    assert model.name not in {e.name for e in ra.search()}
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert ra.designs(family="toy_castles") == castles
    result = subprocess.check_output(
        [sys.executable, "-m", "roboassets", "designs", "sandstone", "--width-mm", "191"],
        text=True,
    )
    assert result.strip() == f"{design.key}\tfree\t134..226 mm"


def test_scale_and_color():
    for key in ("fork_pin", "parallel_gripper", "toy_chest_510mm", "cup", "refrigerator"):
        fidelity = {
            "fork_pin": "L1",
            "cup": "L3",
            "parallel_gripper": "L2",
            "refrigerator": "L2",
        }.get(key, "L0")
        a = ra.load(key, fidelity=fidelity)
        b = ra.customize(a, scale=1.25, color="#aabbcc")
        assert ra.Asset.loads(b.dumps()) == b
        np.testing.assert_allclose(b.bounds, 1.25 * a.bounds)
        assert sum(p.mass for p in b.parts) == pytest.approx(sum(p.mass for p in a.parts) * 1.25**3)
        assert any(p.finish.rgb == (170, 187, 204) and p.visible for p in b.parts)
        for j, k in zip(a.joints, b.joints, strict=True):
            assert k.travel == pytest.approx(j.travel * (1 if j.pivot else 1.25))
            np.testing.assert_allclose(k.handle, np.multiply(j.handle, 1.25))
        if a.radial:
            assert b.radial.capacity == pytest.approx(a.radial.capacity * 1.25**3)
    a = ra.load("whole_milk")
    b = ra.create(a.name, part="base", finish="steel", color="#110000")
    assert a != b
    assert [p.name for p, q in zip(a.parts, b.parts, strict=True) if p != q] == ["base"]
    assert ra.load(a.name) is a


def test_sample_and_cli():
    kw = {
        "count": 5,
        "seed": 15,
        "width": (0.65, 0.8),
        "height": (1.85, 2.1),
        "shelves": (3, 5),
        "colors": ["#ffaa00", "#113366"],
    }
    a = list(ra.sample("refrigerator", fidelity="L2", **kw))
    assert a == list(ra.sample("refrigerator", fidelity="L2", **kw))
    assert len({m.dumps() for m in a}) == 5
    for opts in (
        {"width_mm": 0},
        {"width_mm": 285},
        {"scale": -1},
        {"color": "zz"},
        {"part": "missing", "finish": "steel"},
    ):
        with pytest.raises(ValueError):
            ra.create("mixing_bowls/salad_bowl", **opts)
    out = subprocess.check_output(
        [
            sys.executable,
            "-m",
            "roboassets",
            "show",
            "mixing_bowls/salad_bowl",
            "--width-mm",
            "207",
            "--color",
            "#224466",
            "--fidelity",
            "L3",
        ],
        text=True,
    )
    assert json.loads(out)["asset"]["name"] == "salad_bowl_207mm"
    a = ra.Asset.loads(out)
    assert a.radial.capacity > 0
    assert next(p for p in a.parts if p.name == "shell").finish.rgb == (34, 68, 102)
