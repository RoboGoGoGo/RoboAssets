"""Open solids admit a shaft and stop on a larger shoulder."""

from io import BytesIO

import numpy as np
import pytest

import roboassets as ra
from roboassets.exchange import _glb, portable_shapes
from roboassets.machined import TURNINGS
from roboassets.solids import body_frame


@pytest.mark.parametrize("name", TURNINGS)
def test_through_stock(name):
    model = ra.load(name, fidelity="L1")
    stock = TURNINGS[name]
    r = stock.radius
    assert model.radial.foot == model.radial.capacity == 0
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert ra.Asset.loads(model.dumps()) == model
    assert ra.customize(model, scale=1.5).radial.sections[0][2] == pytest.approx(r * 1.5)
    with pytest.raises(ValueError):
        ra.load(name, fidelity="L3")
    sites = ra.Place("stock", model).interaction_points()
    np.testing.assert_allclose(sites["right_bore"] - sites["left_bore"], (2 * r, 0, 0))
    visuals = [p for p, physical, _, _ in portable_shapes(model, model.parts) if not physical]
    assert all(p.name.startswith("radial_wall_") for p in visuals)
    shapes = [
        (p, angles) for p, contact, _, angles in portable_shapes(model, model.parts) if contact
    ]
    assert len(visuals) == len(shapes) == 32 * (len(stock.outside) - 1)
    for part, angles in shapes:
        assert part.name.startswith("radial_wall_")
        assert angles[1] == 0
        assert np.hypot(*part.center[:2]) - part.half[0] == pytest.approx(r)
    tm = pytest.importorskip("trimesh")
    mesh = tm.load_scene(BytesIO(_glb(model)), file_type="glb", process=False).to_geometry()
    assert mesh.is_volume and mesh.euler_number == 0
    assert np.hypot(mesh.vertices[:, 0], mesh.vertices[:, 2]).min() == pytest.approx(r, abs=1e-7)
    density = {"steel": 7850, "bronze": 8800, "aluminum": 2700}[stock.material]
    assert mesh.volume * density == pytest.approx(stock.grams / 1000, rel=0.012)


@pytest.mark.parametrize(
    "name,width,bore",
    [
        ("skate_wheel_75mm", None, 8),
        ("castors/skate_wheel", 79, 8),
        ("filament_reel", None, 52),
        ("spools/paracord", 71, 12),
    ],
)
def test_axle_diameter(name, width, bore):
    model = ra.create(name, width_mm=width, fidelity="L1")
    assert model.radial.foot == 0
    assert {inner for _, _, inner in model.radial.sections} == {bore / 2000}
    for part, _, _, _ in portable_shapes(model, model.parts):
        assert np.hypot(*part.center[:2]) - part.half[0] >= bore / 2000 - 1e-10
    # The visual opening must also remain clear for an axle of this diameter.
    tm = pytest.importorskip("trimesh")
    mesh = tm.load_scene(BytesIO(_glb(model)), file_type="glb").to_geometry()
    assert np.hypot(mesh.vertices[:, 0], mesh.vertices[:, 2]).min() == pytest.approx(
        bore / 2000, abs=1e-7
    )


@pytest.mark.parametrize(
    "name,width",
    [
        *((name, None) for name in TURNINGS),
        ("filament_reel", None),
        ("skate_wheel_75mm", None),
        ("spools/paracord", 71),
    ],
)
@pytest.mark.parametrize("clearance", [0.00025, -0.0005])
def test_drop_onto_shaft(name, width, clearance):
    pytest.importorskip("robophysics")
    stock = ra.create(name, width_mm=width, fidelity="L1")
    r = stock.radial.sections[0][2] - clearance
    h = 0.04
    part = ra.Part("probe", (0, 0, h / 2), (r, h), ra.Finish((65, 85, 99)), "body", 0.12)
    pin = ra.Asset("shaft", [part], radial=ra.Radial(r, ((h, r, 0),), 32))
    world = ra.make_world(
        [ra.Place("shaft", pin), ra.Place("workpiece", stock, (0, 0, 0.064))], dt=0.002
    )
    state = world.step(steps=86)

    def point(link, model, height):
        # Both bodies are free to tilt. Compare the actual mating faces.
        local = body_frame(model)[0]
        offset = local[:3, :3].T @ ((0, 0, height) - local[:3, 3])
        return state[world.key(link, "position")] + state[world.key(link, "rotation")] @ offset

    bottom = point("workpiece.body", stock, 0)
    target = point("shaft.body", pin, 0 if clearance > 0 else h)
    np.testing.assert_allclose(bottom, target, atol=0.0001)
    assert bottom[2] == pytest.approx(0 if clearance > 0 else h, abs=0.0001)


@pytest.mark.parametrize(
    "sections",
    [
        ((0, 1.0, 0),),
        ((0.1, 1.0, 0.8), (0.4, 1.0, 0.8)),
        ((0, 1.0, 0.999), (0.4, 1.0, 0.999)),
    ],
)
def test_invalid_bore(sections):
    with pytest.raises(ValueError):
        ra.Radial(0, sections)
