"""Individual kitchen ingredients can be picked by a parallel gripper."""

import numpy as np
import pytest

import roboassets as ra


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
