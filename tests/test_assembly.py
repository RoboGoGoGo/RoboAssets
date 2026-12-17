from itertools import product

import numpy as np
import pytest

import roboassets as ra


def test_component_reuse():
    parts = ra.elements.sideboard_parts()
    complete = ra.assemble("sideboard", parts)
    assert complete == ra.sideboard() == ra.Asset.loads(complete.dumps())
    assert [j.name for j in complete.joints] == ["drawer", "left_door", "right_door"]
    unit = ra.Place("unit", complete)
    assert unit.on("shelf_top", "vase", ra.item("vase")).center[2] == pytest.approx(0.314)
    open_case = ra.assemble("open_case", parts[:3])
    assert len(open_case.joints) == 1
    assert len(complete.joints) == 3
    for side in ("left", "right"):
        name = side + "_door"
        assert unit.handle(name, 1)[1] < unit.handle(name, 0)[1]
    np.testing.assert_allclose(
        unit.handle("left_door", 1) * [-1, 1, 1], unit.handle("right_door", 1)
    )


def test_quarter_turn_and_nested_aliases():
    drawer = ra.elements.drawer()
    part = ra.Place("outer", drawer, (0.4, -0.2, 0.1), yaw=np.pi / 2)
    unit = ra.Place("unit", ra.assemble("counter", [part]))
    np.testing.assert_allclose(unit.handle("outer", 0.18), part.handle("slide", 0.18))
    assert unit.asset.parts[0].size == pytest.approx((0.022, 0.592, 0.18))
    nested = ra.Place("doors", ra.sideboard(), (0, 1, 0), yaw=-np.pi / 2)
    pair = ra.Place("unit", ra.assemble("cabinet", [nested]))
    np.testing.assert_allclose(
        pair.handle("doors_right_door", 1.2), nested.handle("right_door", 1.2)
    )
    with pytest.raises(ValueError, match="quarter"):
        ra.assemble("bad", [ra.Place("wrong", drawer, yaw=0.5)])
    with pytest.raises(ValueError, match="duplicate"):
        ra.assemble("bad", [part, part])
    with pytest.raises(ValueError, match="free"):
        ra.assemble("bad", [ra.item("book")])


@pytest.mark.parametrize("asset", [ra.sideboard(), ra.lamp(), ra.oven(), ra.desk(), ra.laptop()])
def test_swept_bounds_include_interior_extrema(asset):
    p = ra.Place("unit", asset, (1.2, -0.3, 0.5), yaw=0.61)
    lo, hi = p.swept_bounds
    corners = np.array(list(product((-1, 1), repeat=3)))
    for j in asset.joints:
        points = np.vstack(
            [part.center + corners * part.half for part in asset.parts if part.link == j.name]
        )
        for q in np.linspace(0, j.travel, 101):
            transform = p.root @ j.transform(q)
            world = points @ transform[:3, :3].T + transform[:3, 3]
            assert (world >= lo - 1e-10).all() and (world <= hi + 1e-10).all()


def test_sideboard_independent_motion():
    pytest.importorskip("robophysics")
    unit = ra.Place("case", ra.sideboard())
    world = ra.make_world([unit])
    for j in unit.asset.joints:
        world.reset()
        state = world.step({world.key("case." + j.name, "effort"): 35}, steps=160)
        for other in unit.asset.joints:
            assert state[world.key("case." + other.name, "q")] == pytest.approx(
                j.travel if j == other else 0
            )
