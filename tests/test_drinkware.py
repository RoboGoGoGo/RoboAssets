"""Test the rendered shell, separate handle contacts and usable cavity."""

from io import BytesIO

import numpy as np
import pytest

import roboassets as ra
from roboassets.drinkware import DRINKWARE
from roboassets.exchange import _glb


@pytest.mark.parametrize("name", DRINKWARE)
def test_vessel(name):
    simple = ra.load(name)
    assert simple == ra.item(name) and simple.supports_detail
    solid = ra.load(name, fidelity="L1")
    filled = ra.load(name, fidelity="L3")
    assert solid.radial == filled.radial == DRINKWARE[name].radial
    assert 0.000075 < solid.radial.capacity < 0.00065
    assert filled.behavior == "liquid"
    assert ra.Asset.loads(filled.dumps()) == filled
    assert ra.ggg.loads(ra.ggg.dumps(solid, inline=True)) == solid
    assert ra.customize(filled, scale=2).radial.capacity == pytest.approx(solid.radial.capacity * 8)
    np.testing.assert_allclose(solid.bounds, simple.bounds, atol=1e-12)
    assert bool(solid.attachments) == bool(DRINKWARE[name].handle)
    if solid.attachments:
        lower, upper, grip = (
            next(p for p in solid.parts if p.name == k) for k in solid.attachments
        )
        assert lower.center[2] + lower.half[2] == pytest.approx(grip.center[2] - grip.half[2])
        assert upper.center[2] - upper.half[2] == pytest.approx(grip.center[2] + grip.half[2])
        assert -grip.center[1] - grip.half[1] - solid.parts[0].size[0] >= 0.015


@pytest.mark.parametrize("name", DRINKWARE)
def test_open_inside(name):
    pytest.importorskip("robophysics")
    model = ra.load(name, fidelity="L1")
    ball = ra.customize(ra.load("table_tennis_ball"), scale=0.55)
    world = ra.make_world(
        [ra.Place("tableware", model), ra.Place("probe", ball, (0, 0, 0.18))], dt=0.0025
    )
    state = world.step(steps=135)
    pos = state[world.key("probe.body", "position")]
    np.testing.assert_allclose(pos, [0, 0, model.radial.sections[0][0] + 0.011], atol=0.0003)


@pytest.mark.parametrize("name", DRINKWARE)
def test_closed_mesh_and_tangent_handle(name):
    tm = pytest.importorskip("trimesh")
    model = ra.load(name, fidelity="L1")
    scene = tm.load_scene(BytesIO(_glb(model)), file_type="glb", process=False)
    for mesh in scene.geometry.values():
        assert mesh.is_volume and mesh.is_watertight
        np.testing.assert_allclose(np.linalg.norm(mesh.vertex_normals, axis=1), 1, atol=1e-6)

    def ring(key, high):
        matrix, node = scene.graph[key]
        mesh = scene.geometry[node]
        vertices = tm.transform_points(mesh.vertices, matrix)
        normals = mesh.vertex_normals @ matrix[:3, :3].T
        y = vertices[:, 1]
        face = np.isclose(y, y.max() if high else y.min(), atol=1e-8, rtol=0)
        # Omit the internal cap centers.
        return np.hstack((vertices, normals))[face & (abs(normals[:, 1]) < 1e-6)]

    if model.attachments:
        for segment, high in (("lower_bridge", True), ("upper_bridge", False)):
            end = ring(segment, high)
            grip = ring("handle", not high)
            assert len(end) == len(grip) == 32
            distance = np.linalg.norm(end[:, None] - grip, axis=2)
            assert np.max(np.min(distance, axis=1)) < 1e-7


@pytest.mark.parametrize("name", DRINKWARE)
def test_holds_initial_fill(name):
    pytest.importorskip("robophysics")
    cup = ra.load(name, fidelity="L3")
    scene = ra.LiquidScene([ra.Place("cup", cup)], fill_height=0.034)
    scene.step()
    held, lost = scene.volumes()
    assert 0 < held["cup"] < cup.radial.capacity
    assert lost == 0
