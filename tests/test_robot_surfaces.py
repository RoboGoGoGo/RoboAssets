"""Rounded GLB casings must keep their authored dimensions and outward normals."""

from io import BytesIO

import numpy as np
import pytest

from roboassets.exchange import _glb
from roboassets.robots import ROBOT_MODELS
from roboassets.robots.bodywork import rotation, skin
from roboassets.robots.surfaces import housing

tm = pytest.importorskip("trimesh")


@pytest.mark.parametrize("axis", ["x", "y", "z", None])
def test_housing(axis):
    size = (0.042, 0.12) if axis else (0.17, 0.06, 0.19)
    mesh = housing("cylinder" if axis else "box", size, axis, 0.005)
    assert mesh.is_volume and mesh.is_watertight
    extent = np.full(3, 2 * size[0]) if axis else size
    if axis:
        extent["xyz".index(axis)] = size[1]
    np.testing.assert_allclose(mesh.extents, extent, atol=1e-10)
    np.testing.assert_allclose(np.linalg.norm(mesh.vertex_normals, axis=1), 1, atol=1e-8)
    assert (np.einsum("ni,ni->n", mesh.vertex_normals, mesh.vertices) > 0).all()


def test_ellipsoid():
    size = (0.52, 0.3, 0.38)
    mesh = housing("ellipsoid", size, None, 0)
    assert mesh.is_volume and mesh.is_watertight
    np.testing.assert_allclose(mesh.extents, size, atol=1e-12)
    normals = mesh.vertices / np.square(size)
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    np.testing.assert_allclose(mesh.vertex_normals, normals, atol=1e-12)


@pytest.mark.parametrize("name", ROBOT_MODELS)
def test_robot_glb(name):
    model = ROBOT_MODELS[name].build(name)
    panels = {p.name: p for p in ROBOT_MODELS[name].members}
    scene = tm.load_scene(BytesIO(_glb(model)), file_type="glb", process=False)
    for p in model.parts:
        if not p.visible:
            continue
        transform, key = scene.graph[p.name]
        mesh = scene.geometry[key]
        profile = skin(p, panels.get(p.name))
        if profile:
            # Fillets inset the extreme corners of a rotated box. Check exact
            # dimensions in the member's axes and containment in the room proxy.
            local = mesh.vertices @ rotation(profile.angles)
            np.testing.assert_allclose(np.ptp(local, axis=0), profile.size, atol=1e-6)
            assert (mesh.extents <= np.add(p.size, 1e-6)).all()
        else:
            np.testing.assert_allclose(mesh.extents, p.size, atol=1e-6)
        np.testing.assert_allclose(
            transform[:3, 3], np.array(p.center)[[0, 2, 1]] * [1, 1, -1], atol=1e-7
        )
        assert np.isfinite(mesh.vertex_normals).all()
        assert mesh.is_volume, p.name
