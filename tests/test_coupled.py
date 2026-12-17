import numpy as np
import pytest

import roboassets as ra

pytest.importorskip("robophysics")


def coupled(name, center=(0, 0, 0), yaw=0):
    model = ra.load(name, fidelity="L3")
    assert model.fidelity == "L3"
    assert ra.Asset.loads(model.dumps()) == model
    return ra.Place(name, model, center, yaw)


def test_particle_accounting():
    a, b = coupled("cup", (-0.08, 0, 0), 0.33), coupled("bowl", (0.08, 0, 0))
    scene = ra.LiquidScene([a, b], fill_height=0.021)
    held, outside = scene.volumes()
    assert held["cup"] == pytest.approx(scene.water.mass / 1000)
    assert outside == held["bowl"] == 0
    scene.step()
    scene.water.x[0] = [0.08, 0, 0.04] - scene.origin
    scene.water.x[1] = [0, 0, 0.2] - scene.origin
    held, outside = scene.volumes()
    assert held["bowl"] == outside == scene.water.volume
    assert sum(held.values()) + outside == pytest.approx(scene.water.mass / 1000)


def test_hold_and_spill():
    numba = pytest.importorskip("numba")
    if numba.config.DISABLE_JIT:
        pytest.skip("Long particle regression needs compiled kernels")
    scene = ra.LiquidScene(
        [coupled("cup", (-0.08, 0, 0))],
        fill_height=0.07,
        origin=(-0.24, -0.18, 0),
        cells=(56, 36, 28),
    )
    initial = scene.volumes()[0]["cup"]
    for i in range(1800):
        if i == 700:
            assert scene.volumes()[1] == 0
        scene.step(torques=[[0, 0.55 if 700 <= i < 1000 else 0, 0]])
    held, outside = scene.volumes()
    assert outside > initial * 0.1
    assert held["cup"] + outside == pytest.approx(initial)


@pytest.mark.parametrize("name", ["napkin", "kitchen_towel", "dishcloth", "bath_mat", "sponge"])
def test_deformation(name):
    p = coupled(name, (0.1, 0.3, 0.12), 0.3)
    model = ra.deformable(p, resolution=3)
    assert model.mass.sum() == pytest.approx(next(x.mass for x in p.asset.parts if x.collision))
    before = model.x.copy()
    model.pinned[0] = True
    dt = getattr(model, "max_dt", 0.001) / 2
    for _ in range(4):
        model.step(dt)
    np.testing.assert_allclose(before[0], model.x[0])
    assert model.x[-1, 2] < before[-1, 2]
    assert np.isfinite(model.x).all()


def test_reject_invalid():
    cup = coupled("cup")
    with pytest.raises(ValueError):
        ra.make_world([cup])
    with pytest.raises(ValueError):
        ra.deformable(cup)
    with pytest.raises(ValueError):
        ra.LiquidScene([cup], fill_height=0.2)
    with pytest.raises(ValueError):
        ra.LiquidScene([coupled("napkin")], fill_height=0.02)
    with pytest.raises(ValueError):
        ra.load("lamp", fidelity="L3")


def test_grip_pose_roundoff_keeps_inner_floor_sealed():
    scene = ra.LiquidScene([coupled("cup")], fill_height=0.021)
    scene.water.x[0] = [0, 0, 0.006] - scene.origin
    scene.bodies[0].position[2] += 0.000002
    scene.step()
    assert scene.corrections > 0
    assert scene.volumes()[1] == 0
