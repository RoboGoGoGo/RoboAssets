from math import pi

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize(
    ("build", "effort"), [(ra.oven, 23), (ra.dishwasher, 24), (ra.microwave, 1.5), (ra.sink, 0.22)]
)
def test_joint_motion(build, effort):
    pytest.importorskip("robophysics")
    asset = build()
    (joint,) = asset.joints
    unit = ra.Place("unit", asset, (0.25, -0.49, 0), 0.7)
    world = ra.make_world([unit])
    name = "unit." + joint.name
    q = world.key(name, "q")
    action = world.key(name, "effort")
    assert world.step(steps=40)[q] == pytest.approx(0)
    state = world.step({action: effort}, steps=260)
    assert state[q] == pytest.approx(joint.travel)
    assert np.linalg.norm(unit.handle(joint.name, state[q]) - unit.handle(joint.name)) > 0.15
    if build in (ra.oven, ra.dishwasher):
        assert state[q] == pytest.approx(pi / 2)
        assert unit.handle(joint.name, state[q])[2] == pytest.approx(0.046)
    assert world.step({action: -effort}, steps=300)[q] == pytest.approx(0, abs=1e-8)
    world.reset()
    assert world.observe()[q] == 0


@pytest.mark.parametrize("build", [ra.oven, ra.microwave, ra.sink, ra.dishwasher])
def test_render_pose(build):
    pytest.importorskip("robographics")
    unit = ra.Place("unit", build(), (1, 0, 0), 0.68)
    visual = ra.Visuals([unit])
    (joint,) = unit.asset.joints
    link = f"unit.{joint.name}"
    pytest.importorskip("robophysics")
    world = ra.make_world([unit])
    state = world.step({world.key(link, "effort"): 2.0}, steps=35)
    visual.update(world, state)
    q = state[world.key(link, "q")]
    assert q > 0
    local = joint.transform(q)
    for live, part in visual._groups[link]:
        np.testing.assert_allclose(live, unit.root @ local @ part, atol=1e-6)


@pytest.mark.parametrize(
    ("build", "support"),
    [
        (ra.microwave, "floor"),
        (ra.oven, "tray_0"),
        (ra.oven, "cooktop"),
        (ra.dishwasher, "basket_0"),
        (ra.dishwasher, "basket_1"),
        (ra.sink, "basin"),
    ],
)
def test_supports(build, support):
    unit = ra.Place("unit", build(), yaw=-0.35)
    assert ra.Asset.loads(unit.asset.dumps()) == unit.asset
    assert unit.bounds[0, 2] == 0
    item = unit.on(support, "fruit", ra.item("fruit"), gap=0.045)
    pytest.importorskip("robophysics")
    world = ra.make_world([unit, item])
    key = world.key("fruit.body", "position")
    start = world.observe()[key].copy()
    np.testing.assert_allclose(world.step(steps=100)[key], start - [0, 0, 0.045], atol=1e-4)


def test_reject_obstructions():
    unit = ra.Place("unit", ra.microwave())
    with pytest.raises(ValueError, match="top"):
        unit.on("floor", "drink", ra.item("bottle"))
    with pytest.raises(ValueError, match="controls"):
        unit.on("floor", "fruit", ra.item("fruit"), offset=(0.18, 0))
