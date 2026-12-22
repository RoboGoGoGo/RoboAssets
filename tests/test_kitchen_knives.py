"""Check the actual downloads as well as current exports under both fidelity levels."""

import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.kitchen_knives import KNIVES


@pytest.mark.parametrize("name", KNIVES)
def test_knife_geometry(name):
    pytest.importorskip("PIL")
    tm = pytest.importorskip("trimesh")
    from roboassets.exchange import _glb

    model = ra.load(name)
    with ZipFile(Path(__file__).parents[1] / "docs/retail-0.21.0.zip") as archive:
        published = archive.read(f"kitchen_essentials/{name}.glb")
    for glb in (published, _glb(model)):
        scene = tm.load(io.BytesIO(glb), file_type="glb")
        np.testing.assert_allclose(
            scene.extents, np.ptp(model.bounds, axis=0)[[0, 2, 1]], atol=1e-7
        )
        blade = scene.geometry["blade"]
        assert blade.visual.material.baseColorTexture.width == 2048
        for part in model.parts:
            if not part.visible:
                continue
            mesh = scene.geometry[part.name]
            np.testing.assert_allclose(mesh.extents, part.size, atol=1e-7)
            if not part.name.startswith("rivet"):
                uv = mesh.visual.uv
                assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
                material = mesh.visual.material
                for texture in (
                    material.normalTexture,
                    material.baseColorTexture,
                    material.metallicRoughnessTexture,
                ):
                    assert np.ptp(np.asarray(texture)[:, :, 1]) > 0
            mesh.merge_vertices(merge_tex=True, merge_norm=True)
            assert mesh.is_volume
        # In the blade's local XY plane, the lowest vertex at each X traces the edge.
        x, y, _ = blade.vertices.T
        stations = np.unique(x)
        low = np.array([y[x == at].min() for at in stations])
        peaks = (low[1:-1] > low[:-2]) & (low[1:-1] > low[2:])
        assert peaks.sum() == (32 if KNIVES[name].serrated else 0)


@pytest.mark.parametrize("name", KNIVES)
def test_grip_and_reset(name):
    model = ra.simulation_asset(name)
    assert model.compound and ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    item = ra.Place("knife", model, (0, 0, 0.01))
    points = item.interaction_points()
    np.testing.assert_allclose(points["right_side"] - points["left_side"], [0, 0.020, 0])
    assert points["left_side"][0] < model.bounds[0, 0] + KNIVES[name].handle / 1000
    pytest.importorskip("robophysics")
    world = ra.make_world([item])
    world.step(steps=200)
    settled = item.interaction_points(world)
    world.step(steps=100)
    later = item.interaction_points(world)
    world.reset()
    for key, point in points.items():
        assert 0 < settled[key][2] < point[2]
        np.testing.assert_allclose(later[key], settled[key], atol=0.0001)
        np.testing.assert_allclose(item.interaction_points(world)[key], point, atol=1e-10)
