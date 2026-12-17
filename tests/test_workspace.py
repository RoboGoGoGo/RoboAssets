import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize("build", [ra.desk, ra.chair, ra.laptop, ra.monitor, ra.lamp, ra.chest])
def test_workspace_roundtrip(build):
    model = build()
    assert ra.Asset.loads(model.dumps()) == model
    assert model.bounds[0, 2] == pytest.approx(0)
    pytest.importorskip("robographics")
    visuals = ra.Visuals([ra.Place("obj", model)])
    assert len(visuals.labels) == 1 + len(model.joints)


@pytest.mark.parametrize(
    ("build", "effort"),
    [(ra.desk, 6), (ra.laptop, 1.05), (ra.monitor, 0.42), (ra.lamp, 0.19), (ra.chest, 1.75)],
)
def test_workspace_travel(build, effort):
    pytest.importorskip("robophysics")
    place = ra.Place("work", build(), (0.6, -0.5, 0.8), yaw=-0.42)
    (joint,) = place.asset.joints
    world = ra.make_world([place])
    name = "work." + joint.name
    e, q = world.key(name, "effort"), world.key(name, "q")
    assert world.step(steps=50)[q] == pytest.approx(0)
    assert world.step({e: effort}, steps=250)[q] == pytest.approx(joint.travel)
    assert world.step({e: -effort}, steps=250)[q] == pytest.approx(0, abs=1e-8)


def test_sliding_equipment():
    pytest.importorskip("robophysics")
    desk = ra.Place("desk", ra.desk(), yaw=0.69)
    keys = desk.on("tray", "keys", ra.item("keyboard"), offset=(-0.073, -0.044))
    mouse = desk.on("tray", "mouse", ra.item("mouse"), offset=(0.218, -0.044))
    world = ra.make_world([desk, keys, mouse])
    start = world.observe()
    state = world.step({world.key("desk.slide", "effort"): 4.7}, steps=180)
    q = state[world.key("desk.slide", "q")]
    assert 0.16 < q < 0.26
    expected = desk.handle("slide", q) - desk.handle("slide")
    for label in ("keys", "mouse"):
        pos = world.key(label + ".body", "position")
        np.testing.assert_allclose(state[pos] - start[pos], expected, atol=1e-4)
    world.reset()
    np.testing.assert_allclose(world.observe()[pos], start[pos])


def test_supports():
    desk = ra.Place("desk", ra.desk(height=0.83))
    assert desk.on("top", "light", ra.lamp()).center[2] == pytest.approx(0.83)
    assert ra.Place("chair", ra.chair()).on("seat", "bag", ra.item("parcel")).center[
        2
    ] == pytest.approx(0.477)
    with pytest.raises(ValueError, match="intersects top"):
        desk.on("tray", "parcel", ra.item("parcel"))
    with pytest.raises(ValueError, match="intersects lid"):
        ra.Place("box", ra.chest()).on("bottom", "tall", ra.item("thermos"))
    with pytest.raises(ValueError):
        ra.desk(width=0.5)
