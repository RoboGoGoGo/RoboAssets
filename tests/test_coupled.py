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


def test_spacing_symmetry_and_boundary_cells():
    from roboassets._particle_spacing import separate

    pitch = 0.005
    extent = np.full(3, 0.12)
    for offset in (0.0, 0.001, 0.0049, 0.006):
        points = np.array([[0.06, 0.06, 0.06], [0.06, 0.06, 0.06 + offset]])
        before = points.copy()
        separate(points, extent, pitch, 0.75)
        np.testing.assert_allclose(points.mean(0), before.mean(0))
        gap = np.linalg.norm(np.diff(points, axis=0))
        assert gap == pytest.approx(offset + 0.75 * max(0, pitch - offset))
    points = np.array([[0.0, 0.0, 0.0], [0.001, 0.001, 0.001], extent, extent - 0.002])
    separate(points, extent, pitch, 0.75)
    assert np.all((points >= 0) & (points <= extent))


def test_spacing_is_opt_in_and_does_not_add_particles_or_momentum():
    def advance(regularize):
        scene = ra.LiquidScene(
            [coupled("bowl")], spacing=ra.ParticleSpacing() if regularize else None
        )
        scene.emit([[0, 0, 0.16], [0, 0, 0.161]])
        for _ in range(3):
            scene.step()
        return scene

    a, b = advance(False), advance(True)
    assert a.volumes() == b.volumes()
    np.testing.assert_allclose(a.water.v, b.water.v)
    np.testing.assert_allclose(a.water.x.mean(0), b.water.x.mean(0))
    assert np.linalg.norm(np.diff(a.water.x, axis=0)) < 0.002
    assert np.linalg.norm(np.diff(b.water.x, axis=0)) > 0.004


def test_spacing_parameters_and_small_wall_clearance():
    for options in ({"strength": 0}, {"interval": 1.2}, {"pitch": np.nan}, {"clearance": -1}):
        with pytest.raises(ValueError, match="particle spacing"):
            ra.ParticleSpacing(**options)
    vessel = coupled("bowl")
    with pytest.raises(ValueError, match="half a cell"):
        ra.LiquidScene([vessel], spacing=ra.ParticleSpacing(clearance=0.006))
    scene = ra.LiquidScene([vessel], spacing=ra.ParticleSpacing(clearance=0.0015))
    base = vessel.asset.radial.sections[0][0]
    scene.emit([[0.0, 0.0, base + 0.0001]])
    scene.step()
    assert (scene.water.x[0] + scene.origin)[2] == pytest.approx(base + 0.0015, abs=1e-6)
