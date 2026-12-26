from pathlib import Path

import pytest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_saved_title_sizes(monkeypatch):
    monkeypatch.syspath_prepend(str(EXAMPLES))
    from audit_ikea import title_mm

    assert title_mm("Storage, 16 ½x7x12 5/8″ · 40216357") == pytest.approx((419.1, 177.8, 320.675))
    assert title_mm("Bin, 15 ¼x11x5 ½″/3 gallon") == pytest.approx((387.35, 279.4, 139.7))
    for title in ("Rails, 68 1/2-94 1/2x15 3/4x87″", "Frame, 28x34″", "Set, 1x2x3 cm"):
        assert title_mm(title) is None


def test_visual_site_distances(monkeypatch):
    trimesh = pytest.importorskip("trimesh")
    monkeypatch.syspath_prepend(str(EXAMPLES))
    from audit_ikea_grasps import measure

    # A 20 mm wide object centered 50 mm above ground and 30 mm along native Y.
    mesh = trimesh.creation.box(extents=(0.020, 0.040, 0.010))
    mesh.apply_translation((0, 0.050, -0.030))
    points = {"left_side": (-0.010, 0.030, 0.050), "right_side": (0.013, 0.030, 0.050)}
    assert measure(points, mesh) == pytest.approx([23, 0, 3])
