import numpy as np
import pytest

import roboassets as ra


def test_serialized_stock_and_nested_placements():
    for asset in [ra.rack(), ra.organizer(), ra.item("jar")]:
        assert ra.Asset.loads(asset.dumps()) == asset
        assert asset.bounds[0, 2] == pytest.approx(0)
    rack = ra.Place("shelves", ra.rack(), (1, 2, 0.1), yaw=np.pi / 2)
    tray = rack.on("shelf_0", "tray", ra.organizer(), offset=(0.12, 0.02))
    a = tray.on("cell_0", "tea", ra.item("jar"), yaw=0.2)
    b = tray.on("cell_2", "coffee", ra.item("jar"))
    np.testing.assert_allclose(tray.center, [0.98, 2.12, 0.185])
    np.testing.assert_allclose(a.center, [0.98, 2.12 - 0.157, 0.194])
    assert a.yaw == pytest.approx(np.pi / 2 + 0.2)
    assert b.center[1] - a.center[1] == pytest.approx(0.314)
    assert a.bounds[1, 1] < b.bounds[0, 1]


def test_blocked_placements():
    rack = ra.Place("rack", ra.rack(height=0.65, levels=3))
    jar = ra.item("jar")
    with pytest.raises(ValueError, match="overhangs"):
        rack.on("shelf_0", "tea", jar, offset=(0.39, 0), yaw=np.pi / 4)
    with pytest.raises(ValueError, match="intersects shelf_1"):
        rack.on("shelf_0", "drink", ra.item("bottle"))
    with pytest.raises(ValueError, match="intersects shelf_1"):
        rack.on("shelf_0", "tea", jar, gap=0.35)
    with pytest.raises(ValueError, match="intersects guard"):
        rack.on("shelf_0", "tea", jar, offset=(0, 0.15))
    for support in ["unknown", "pin_0_l"]:
        with pytest.raises(ValueError, match="box support"):
            rack.on(support, "tea", jar)
    for gap in [-0.1, float("nan")]:
        with pytest.raises(ValueError, match="gap"):
            rack.on("shelf_0", "tea", jar, gap=gap)
    drawer = ra.Place("drawers", ra.storage(drawers=3))
    with pytest.raises(ValueError, match="stationary"):
        drawer.on("drawer_0_bottom", "bin", ra.organizer())
    for build in [
        lambda: ra.rack(levels=1),
        lambda: ra.rack(height=0.5, levels=6),
        lambda: ra.organizer(cells=0),
        lambda: ra.organizer(width=0.18, cells=3),
    ]:
        with pytest.raises(ValueError):
            build()


def test_tray_catches_free_body():
    pytest.importorskip("robophysics")
    rack = ra.Place("rack", ra.rack(), (0.5, 0, 0), yaw=0.63)
    tray = rack.on("shelf_1", "tray", ra.organizer())
    fruit = tray.on("cell_0", "orange", ra.item("fruit"), gap=0.1)
    world = ra.make_world([rack, tray, fruit])
    key = world.key("orange.body", "position")
    before = world.observe()[key].copy()
    after = world.step(steps=80)[key]
    np.testing.assert_allclose(after, before - [0, 0, 0.1], atol=1e-4)
    world.reset()
    np.testing.assert_allclose(world.observe()[key], before)


def test_sliding_drawer_carries_independent_body():
    pytest.importorskip("robophysics")
    cabinet = ra.Place("unit", ra.storage(drawers=3), (0.2, -0.5, 0), yaw=0.36)
    jar = cabinet.on("drawer_1_bottom", "tea", ra.item("jar"), offset=(0.11, -0.1))
    world = ra.make_world([cabinet, jar])
    pos = world.key("tea.body", "position")
    start = world.observe()[pos].copy()
    state = world.step({world.key("unit.drawer_1", "effort"): 6}, steps=120)
    q = state[world.key("unit.drawer_1", "q")]
    assert q > 0.12
    delta = cabinet.handle("drawer_1", q) - cabinet.handle("drawer_1")
    np.testing.assert_allclose(state[pos] - start, delta, atol=1e-4)
