import json
from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.catalog import TEAL
from roboassets.household import GOODS


@pytest.mark.parametrize("kind", ra.ITEM_KINDS)
def test_goods(kind):
    asset = ra.item(kind)
    assert asset.movable and asset.name == kind
    assert asset.bounds[0, 2] == pytest.approx(0)
    assert ra.Asset.loads(asset.dumps()) == asset
    (proxy,) = [p for p in asset.parts if p.collision]
    if kind in GOODS:
        np.testing.assert_allclose(
            asset.bounds, [proxy.center - proxy.half, proxy.center + proxy.half], atol=1e-8
        )


@pytest.mark.parametrize("kind", GOODS)
def test_drop_and_reset(kind):
    pytest.importorskip("robophysics")
    bench = ra.Place("bench", ra.table(), (1, 1, 0), yaw=0.35)
    item = bench.on("top", "sample", ra.item(kind), yaw=0.45, gap=0.03)
    world = ra.make_world([bench, item])
    key = world.key("sample.body", "position")
    before = world.observe()[key].copy()
    state = world.step(steps=100)
    np.testing.assert_allclose(state[key], before - [0, 0, 0.03], atol=1e-4)
    world.reset()
    np.testing.assert_allclose(world.observe()[key], before)


def test_profile_validation_and_legacy_schema():
    old = json.loads(ra.storage().dumps())
    assert old["schema"] == "roboassets/1"
    assert all("profile" not in p for p in old["asset"]["parts"])
    new = json.loads(ra.item("bowl").dumps())
    assert new["schema"] == "roboassets/2"
    new["schema"] = "roboassets/1"
    with pytest.raises(ValueError, match="Profiles"):
        ra.Asset.loads(json.dumps(new))
    profile = [(0, 0), (0.02, 0), (0.015, 0.08), (0, 0.08)]
    part = ra.Part.revolved("rim", profile, TEAL, xy=(1, 2))
    assert part.center == (1, 2, 0.04)
    assert part.size == (0.02, 0.08)
    for invalid in [
        profile[::-1],
        profile[:-1],
        profile[:2] + profile[1:],
        [(0, 0), (-1, 1), (0, 2)],
        [(0, 0), (1, np.nan), (0, 1)],
    ]:
        with pytest.raises(ValueError):
            ra.Part.revolved("rim", invalid, TEAL)
    for change in [{"collision": True}, {"size": (0.01, 0.08)}, {"bevel": 0.001}]:
        with pytest.raises(ValueError):
            replace(part, **change)


def test_instancing_and_lod():
    pytest.importorskip("robographics")
    from roboassets.scene import _geometry, _revolve

    vase = ra.item("vase")
    p = next(p for p in vase.parts if p.profile)
    full = _geometry(p.size, p.bevel, p.profile)
    assert full.triangles == 4 * _revolve(p.profile, 12).triangles
    assert full is _geometry(p.size, p.bevel, p.profile)
    v = ra.Visuals([ra.Place("first", vase), ra.Place("second", vase, (1, 0, 0))])
    assert v.scene.part_count == 2 * v.scene.mesh_count
    assert v.labels["first.body"] != v.labels["second.body"]
