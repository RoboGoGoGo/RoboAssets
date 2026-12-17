"""Reusable room dressing has the same shape in a scene and in a standalone GLB."""

from io import BytesIO

import numpy as np
import pytest

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.robots.bodywork import casings, skin
from roboassets.room_details import ROOM_DETAILS


@pytest.mark.parametrize("key", ROOM_DETAILS)
def test_room_model(key):
    model = ra.load(key)
    assert model.bounds[0, 2] == pytest.approx(0)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert ra.create(f"room_decor/{key}") == model
    tm = pytest.importorskip("trimesh")
    scene = tm.load_scene(BytesIO(_glb(model)), file_type="glb", process=False)
    profiles = casings(key)
    assert profiles.keys() <= {p.name for p in model.parts if p.visible}
    for p in model.parts:
        if p.name in profiles:
            profile = skin(p, profiles[p.name])
            assert profile
            transform, name = scene.graph[p.name]
            mesh = scene.geometry[name]
            assert mesh.is_volume and mesh.is_watertight
            np.testing.assert_allclose(
                transform[:3, 3], np.asarray(p.center)[[0, 2, 1]] * [1, 1, -1], atol=1e-7
            )
            if profile.kind == "ellipsoid":
                np.testing.assert_allclose(mesh.extents, p.size, atol=1e-7)
                np.testing.assert_allclose(
                    np.linalg.norm(mesh.vertex_normals, axis=1), 1, atol=1e-6
                )
            else:
                assert np.all(mesh.extents <= np.add(p.size, 1e-6))
