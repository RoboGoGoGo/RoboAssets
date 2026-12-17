import numpy as np
import pytest

import roboassets as ra
from roboassets.flooring import FLOORS, THICKNESS


@pytest.mark.parametrize("key", FLOORS)
def test_floor_envelope(key):
    asset = FLOORS[key].build(key)
    assert asset == ra.ggg.loads(ra.ggg.dumps(asset, inline=True))
    assert asset == ra.Asset.loads(asset.dumps())
    (top,) = (p for p in asset.parts if p.collision)
    assert top.name == "top" and not top.visible
    visual = [p for p in asset.parts if p.visible]
    np.testing.assert_allclose(
        np.min([p.center - p.half for p in visual], axis=0), top.center - top.half
    )
    np.testing.assert_allclose(
        np.max([p.center + p.half for p in visual], axis=0), top.center + top.half
    )
    floor = ra.Place("floor", asset, (0, 0, -THICKNESS / 1000))
    np.testing.assert_allclose(floor.interaction_points()["surface"], [0, 0, 0], atol=1e-10)
    ball = floor.on("top", "test", ra.load("table_tennis_ball"))
    assert ball.bounds[0, 2] == pytest.approx(0)


@pytest.mark.parametrize("key", FLOORS)
def test_floor_supports_objects_across_seams(key):
    pytest.importorskip("robophysics")
    floor = ra.Place("floor", FLOORS[key].build(key), yaw=0.83)
    ball = floor.on("top", "test", ra.load("table_tennis_ball"), gap=0.02)
    world = ra.make_world([floor, ball], dt=0.002)
    before = ball.state(world)["body.position"].copy()
    world.step(steps=120)
    np.testing.assert_allclose(ball.state(world)["body.position"], before - (0, 0, 0.02), atol=1e-4)
