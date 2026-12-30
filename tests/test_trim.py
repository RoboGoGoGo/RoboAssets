"""The detailed surface changes appearance while keeping the native frame."""

import io

import numpy as np
import pytest

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.trim import UPHOLSTERY, shells


def test_shells_preserve_envelopes_and_wheel_centers():
    for name in (*ra.ROAD_IDS, *UPHOLSTERY):
        asset = ra.load(name)
        details = shells(asset)
        assert details
        points = []
        for part in asset.parts:
            if not part.visible:
                continue
            if part.name not in details:
                points.extend([part.center - part.half, part.center + part.half])
                continue
            v, f, n, _ = details[part.name]
            assert f.min() >= 0 and f.max() < len(v)
            assert np.isfinite(v).all() and v.shape == n.shape
            np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1)
            points.extend([v.min(0) + part.center, v.max(0) + part.center])
            if part.round_axis == "y":
                np.testing.assert_allclose(v.min(0) + v.max(0), 0, atol=1e-8)
        np.testing.assert_allclose([np.min(points, 0), np.max(points, 0)], asset.bounds, atol=1e-8)


@pytest.mark.parametrize("name", ["family_sedan", "crew_cab_chassis", "city_bus", "cinema_sofa"])
def test_glb_uses_part_local_shells(name):
    tm = pytest.importorskip("trimesh")
    asset = ra.load(name)
    scene = tm.load_scene(io.BytesIO(_glb(asset)), file_type="glb", process=False)
    for key, (vertices, _, _, _) in shells(asset).items():
        _, mesh = scene.graph[key]
        surface = scene.geometry[mesh]
        np.testing.assert_allclose(surface.vertices, vertices, atol=1e-6)
        surface.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=8)
        assert surface.is_volume and surface.area_faces.min() > 0, key


@pytest.mark.parametrize(
    "name,detail",
    [
        ("oven", "pull"),
        ("espresso_machine", "head"),
        ("slot_toaster", "knob"),
    ],
)
def test_export_checks_visual_shell_extents(name, detail):
    tm = pytest.importorskip("trimesh")
    from examples.export_glb import _convert

    asset = ra.load(name)
    entry = next(row for row in ra.search() if row.name == name)
    scene = tm.load_scene(io.BytesIO(_convert(entry)), file_type="glb", process=False)
    part = next(part for part in asset.parts if part.name == detail)
    points = shells(asset)[detail][0]
    assert not np.allclose(np.ptp(points, axis=0), part.size)
    _, mesh = scene.graph[detail]
    np.testing.assert_allclose(scene.geometry[mesh].vertices, points, atol=1e-6)
