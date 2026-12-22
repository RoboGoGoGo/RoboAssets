"""Verify portable PBR surfaces and the corresponding simulation models."""

import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.textured_goods import GOODS


@pytest.mark.parametrize("name", GOODS)
def test_materials_and_geometry(name):
    pytest.importorskip("PIL")
    tm = pytest.importorskip("trimesh")
    from roboassets.exchange import _glb

    spec = GOODS[name]
    model = ra.load(name)
    assert ra.quality(name).definition == "textured_goods.py"
    with ZipFile(Path(__file__).parents[1] / "docs/retail-0.21.0.zip") as archive:
        published = archive.read(f"{spec.family}/{name}.glb")
    for glb in (published, _glb(model)):
        end = 20 + int.from_bytes(glb[12:16], "little")
        data = json.loads(glb[20:end])
        assert all("bufferView" in image for image in data["images"])
        scene = tm.load(io.BytesIO(glb), file_type="glb")
        np.testing.assert_allclose(
            scene.extents, np.ptp(model.bounds, axis=0)[[0, 2, 1]], atol=1e-7
        )
        mesh = scene.geometry[spec.shell.name]
        uv = mesh.visual.uv
        assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
        assert np.ptp(uv[mesh.faces, 0], axis=1).max() < 0.02
        mat = mesh.visual.material
        for image in (mat.baseColorTexture, mat.normalTexture, mat.metallicRoughnessTexture):
            assert image.size == (512, 384)
            assert np.ptp(np.asarray(image)[:, :, 1]) > 0
        # Smooth glazed surfaces have only a few levels of normal variation.
        normals = np.asarray(mat.normalTexture, dtype=float) / 127.5 - 1
        np.testing.assert_allclose(np.linalg.norm(normals, axis=2), 1, atol=0.015)
        mesh.merge_vertices(merge_tex=True, merge_norm=True)
        assert mesh.is_volume


@pytest.mark.parametrize("name", GOODS)
def test_contact_and_sites(name):
    model = ra.simulation_asset(name)
    spec = GOODS[name]
    assert model.fidelity == "L1"
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    if spec.bore:
        assert model.radial.foot == 0
        assert model.radial.sections[0][2] == pytest.approx(spec.bore / 1000)
    if spec.vessel:
        assert model.radial.capacity > 0
    item = ra.Place("sample", model, (0, 0, 0.01))
    points = item.interaction_points()
    np.testing.assert_allclose(
        points["right_side"] - points["left_side"], [np.ptp(model.bounds[:, 0]), 0, 0]
    )
    pytest.importorskip("robophysics")
    world = ra.make_world([item])
    world.step(steps=100)
    settled = item.interaction_points(world)
    world.reset()
    for key, point in points.items():
        np.testing.assert_allclose(settled[key], point - [0, 0, 0.01], atol=1e-4)
        np.testing.assert_allclose(item.interaction_points(world)[key], point, atol=1e-10)
