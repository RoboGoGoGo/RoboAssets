"""Individual kitchen ingredients can be picked by a parallel gripper."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.produce import PRODUCE


@pytest.mark.parametrize(
    "name,diameter", [("egg", 44), ("salad_tomato", 60), ("lime", 54), ("plum", 59)]
)
def test_ingredient_envelope(name, diameter):
    assert any(e.name == name for e in ra.search(name, motion="free"))
    model = ra.load(name, fidelity="L1")
    assert ra.Asset.loads(model.dumps()) == model
    left, right = (
        ra.Place(name, model).interaction_points()[side + "_side"] for side in ("left", "right")
    )
    assert 0 < left[2] < model.bounds[1, 2]
    np.testing.assert_allclose(right - left, [diameter / 1000, 0, 0])
    assert model.radial.foot == pytest.approx(diameter / 2000)


def test_sorting_selection():
    entries = ra.search(family="produce", collection="products", interaction="sort")
    assert len(entries) == len({e.product.source for e in entries}) == 16
    assert {e.name for e in entries} == PRODUCE.keys()
    for entry in entries:
        assert ra.quality(entry.name).definition == "produce.py"
        assert entry.motion == "free" and "grasp" in entry.interactions


@pytest.mark.parametrize("name", PRODUCE)
def test_opposing_grasps_touch_skin_and_collision_envelope(name):
    model = ra.simulation_asset(name)
    assert model.fidelity == "L1"
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    points = ra.Place(name, model).interaction_points()
    assert points.keys() == {"left_side", "right_side"}
    r = model.radial.foot
    np.testing.assert_allclose(
        points["right_side"] - points["left_side"], [2 * r, 0, 0], atol=1e-12
    )
    for site in model.sites:
        part = next(p for p in model.parts if p.name == site.part)
        x, y, z = points[site.name] - part.center
        # The normalised site offset must hit a real ring on the named surface,
        # including the two different cloves of the garlic bulb.
        ring = np.array([np.hypot(x, y), z])
        assert min(np.linalg.norm(ring - row) for row in part.profile) < 1e-12
        assert site.actions == ("grasp",)


@pytest.mark.parametrize("name", PRODUCE)
def test_produce_grasps_follow_body_through_drop_and_reset(name):
    pytest.importorskip("robophysics")
    item = ra.Place(name, ra.simulation_asset(name), (0.1, 0.2, 0.01), yaw=0.45)
    world = ra.make_world([item])
    start = item.interaction_points()
    world.step(steps=100)
    settled = item.interaction_points(world)
    world.reset()
    restored = item.interaction_points(world)
    for key, point in start.items():
        np.testing.assert_allclose(settled[key], point - [0, 0, 0.01], atol=1e-4)
        np.testing.assert_allclose(restored[key], point, atol=1e-10)
