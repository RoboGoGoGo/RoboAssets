import numpy as np
import pytest

import roboassets as ra
from roboassets.softgoods import CLOTHING, FOOD, SOFT

pytest.importorskip("robophysics")


@pytest.mark.parametrize("name", SOFT)
def test_material_placement_and_response(name):
    asset = ra.reference(name, color="#39BB9A", scale=0.85)
    placed = ra.Place("sample", asset, (0.12, -0.2, 0.13), yaw=0.53)
    body, groups = ra.deformable(placed, with_surfaces=True)
    expected = ra.deformable(ra.Place("rest", ra.reference(name)))
    np.testing.assert_allclose(
        body.x, expected.x @ placed.root[:3, :3].T * 0.85 + placed.center, atol=1e-12
    )
    assert body.mass.sum() == pytest.approx(next(p.mass for p in asset.parts if p.collision))
    assert all(len(f) > 0 for f in groups.values())
    assert any(stock.rgb == (57, 187, 154) for stock in groups)
    faces = np.vstack(list(groups.values()))
    initial = body.x.copy()
    if name in FOOD:
        # An oriented closed surface must enclose the full tetrahedral volume.
        a, b, c = (body.x[faces] - placed.center).transpose(1, 0, 2)
        assert (a * np.cross(b, c)).sum() / 6 == pytest.approx(body.volume.sum())
        np.testing.assert_allclose(body.internal_forces(), 0, atol=1e-10)
        body.pinned[:] = body.x[:, 2] == body.x[:, 2].max()
        dt = body.max_dt / 2
    else:
        assert sorted(map(tuple, faces)) == sorted(map(tuple, body.faces))
        assert len({len(r) for r in CLOTHING[name]["pattern"]}) == 1
        body.pinned[0] = True
        dt = 0.002
    for _ in range(6):
        body.step(dt)
    np.testing.assert_allclose(body.x[body.pinned], initial[body.pinned])
    assert (body.x - initial)[:, 2].min() < -(dt**2)
    assert np.isfinite(body.x).all()


def test_openings_are_physical():
    def mesh(name):
        return ra.deformable(ra.Place("sample", ra.reference(name)), resolution=8)

    ring = mesh("glazed_doughnut")
    assert np.linalg.norm(ring.rest[:, :2], axis=1).min() == pytest.approx(0.01)
    center = ring.rest[ring.cells].mean(axis=1)
    assert np.linalg.norm(center[:, :2], axis=1).min() > 0.009
    pants = mesh("leggings")
    center = pants.x[pants.faces].mean(axis=1)
    assert not ((abs(center[:, 0]) < 0.044) & (center[:, 1] < 0)).any()


def test_compression_stores_energy_and_releases():
    body = ra.deformable(ra.Place("sample", ra.reference("custard_flan")), resolution=3)
    body.x[:, 2] *= 0.85
    assert body.energy() > 0
    before = body.x[:, 2].max()
    for _ in range(12):
        body.step(body.max_dt / 2, floor=0)
    assert body.x[:, 2].max() > before
    assert np.linalg.det(body.gradients()).min() > 0
