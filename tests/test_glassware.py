"""One pressed-glass design in six catalog sizes, tested as working vessels."""

from io import BytesIO

import numpy as np
import pytest

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.glassware import PICARDIE
from roboassets.surface_maps import surface_key

# Diameter and height of the released models, published grip width, nominal ml.
GLASSES = {
    "picardie_3": (65, 67, 53.04, 90),
    "picardie_438": (70, 72, 61.32, 130),
    "picardie_675": (81, 84, 66.906, 200),
    "picardie_gray": (87, 90, 69.252, 250),
    "picardie_1038": (90, 94, 72.54, 310),
    "picardie_highball": (94, 145, 72.004, 500),
}


@pytest.mark.parametrize("name", GLASSES)
def test_stock_dimensions_grip_and_capacity(name):
    d, h, span, ml = GLASSES[name]
    model = ra.simulation_asset(name)
    assert model == ra.ggg.loads(ra.ggg.dumps(model, inline=True))
    assert ra.load(name, fidelity="L3").radial == model.radial
    info = ra.model_info(name)
    assert info["size_mm"] == [d, d, h]
    assert info["grip_width_mm"] == span
    assert info["design"] == "picardie"
    assert info["color"] == ("smoke grey" if name == "picardie_gray" else "clear")
    assert info["nominal_ml"] == ml
    assert ml <= info["interior_ml"] <= ml * 1.025
    assert info["interior_ml"] == round(model.radial.capacity * 1e6, 1)
    large = ra.customize(model, scale=1.2)
    assert large.radial.capacity == pytest.approx(model.radial.capacity * 1.2**3)
    sites = ra.Place("cup", model).interaction_points()
    np.testing.assert_allclose(sites["fill"], [0, 0, h / 1000])
    trial = ra.ParallelGrip(opening=0.085).bind(model)
    frames = trial.cycle()
    assert frames[280].state == "holding"
    assert frames[280].height == pytest.approx(0.08)
    assert frames[-1].state == "released"
    assert trial.reset().state == "open"


@pytest.mark.parametrize("name", GLASSES)
def test_glb_is_a_single_open_glass_with_contacts_on_the_flutes(name):
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("PIL")
    model = ra.simulation_asset(name)
    scene = tm.load_scene(BytesIO(_glb(model)), file_type="glb", process=False)
    (mesh,) = scene.geometry.values()
    assert mesh.is_volume and mesh.euler_number == 2
    assert mesh.visual.material.alphaMode == "BLEND"
    rgba = np.asarray(mesh.visual.material.baseColorTexture.convert("RGBA"))
    assert 0 < rgba[..., 3].min() < rgba[..., 3].max() < 255
    part = next(p for p in model.parts if p.visible)
    assert surface_key(model, part) == name
    painted = ra.customize(model, color=(10, 20, 30))
    assert surface_key(painted, next(p for p in painted.parts if p.visible)) is None
    # Read points back from glTF in local Z-up coordinates.
    xyz = np.asarray(mesh.vertices) + part.center
    np.testing.assert_allclose([xyz.min(axis=0), xyz.max(axis=0)], model.bounds, atol=1e-7)
    z, outer, inner = model.radial.sections[3]
    radius = np.linalg.norm(xyz[:, :2], axis=1)
    ring = radius[np.isclose(xyz[:, 2], z) & (radius > (outer + inner) / 2)]
    assert np.ptp(ring) > 0.001
    assert np.count_nonzero((ring > np.roll(ring, 1)) & (ring > np.roll(ring, -1))) == 9
    # Only the underside and the interior floor reach the axis. In particular
    # the pressed rim has no hidden cap spanning the opening.
    center = xyz[radius < 1e-6, 2]
    assert len(center) == 2
    assert max(center) == pytest.approx(model.radial.sections[0][0])
    points = ra.Place("cup", model).interaction_points()
    _, gap, _ = tm.proximity.closest_point_naive(
        mesh, np.array([points[k] for k in ("grasp_left", "grasp_right")]) - part.center
    )
    assert np.max(gap) < 1e-6


@pytest.mark.parametrize("name", GLASSES)
def test_liquid_starts_inside_and_spills_when_tipped(name):
    pytest.importorskip("robophysics")
    numba = pytest.importorskip("numba")
    if numba.config.DISABLE_JIT:
        pytest.skip("Particle regression needs compiled kernels")
    model = ra.load(name, fidelity="L3")
    scene = ra.LiquidScene(
        [ra.Place("cup", model, (-0.055, 0, 0))],
        fill_height=0.63 * model.bounds[1, 2],
        origin=(-0.24, -0.16, 0),
        cells=(54, 32, 27),
    )
    initial = scene.volumes()[0]["cup"]
    assert 0 < initial < model.radial.capacity
    torque = 1.83 * sum(p.mass for p in model.parts)
    for i in range(1600):
        if i == 500:
            assert scene.volumes()[1] == 0
        scene.step(torques=[[0, torque if 500 <= i < 800 else 0, 0]])
    held, outside = scene.volumes()
    assert outside > initial * 0.1
    assert held["cup"] + outside == pytest.approx(initial)


def test_all_catalog_sizes_checked():
    assert GLASSES.keys() == PICARDIE.keys()


def test_parametric_tumblers_keep_their_independent_profile():
    designs = ra.designs(family="tumblers")
    assert len(designs) == 6
    for design in designs:
        for width in (*design.widths_mm, 71):
            model = ra.create(design.key, width_mm=width, fidelity="L1")
            assert model.name not in PICARDIE
            assert len(model.radial.sections) == 8
            assert model.radial.capacity > 0
            assert max(outer for _, outer, _ in model.radial.sections) == pytest.approx(
                width / 2000
            )
            assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
