from pathlib import Path

import numpy as np
import pytest

import roboassets as ra


def test_lookup():
    assert tuple(e.name for e in ra.search(motion="free")) == ra.ITEM_KINDS
    assert ra.search("Olive OIL", family="bottles")[0].name == "olive_oil"
    assert not ra.search("olive_oil", motion="fixed")
    assert ra.load("olive_oil") is ra.load("olive_oil")
    with pytest.raises(KeyError):
        ra.load("unknown")
    with pytest.raises(ValueError):
        ra.search(motion="unknown")


def test_all_geometry_is_distinct():
    seen = {}
    for entry in ra.search():
        a = ra.load(entry.name)
        assert a.name == entry.name
        assert a.movable == (entry.motion == "free")
        assert bool(a.joints) == (entry.motion == "articulated")
        assert ra.Asset.loads(a.dumps()) == a
        assert a.bounds[0, 2] == pytest.approx(0, abs=1e-8)
        key = tuple(sorted((p.size, p.center, p.profile) for p in a.parts if p.visible))
        assert key not in seen, (seen.get(key), entry.name)
        seen[key] = a.name
        if a.movable:
            (proxy,) = [p for p in a.parts if p.collision]
            assert (a.bounds[0] >= proxy.center - proxy.half - 0.001).all()
            assert (a.bounds[1] <= proxy.center + proxy.half + 0.001).all()


def test_catalog_index():
    docs = Path(__file__).resolve().parents[1] / "docs"
    index = (docs / "catalog.md").read_text(encoding="utf-8")
    for e in ra.search():
        assert f"| `{e.name}` |" in index
        assert (docs / "catalog" / (e.family + ".jpg")).is_file()


def test_render_bindings():
    pytest.importorskip("robographics")
    for e in ra.search():
        a = ra.load(e.name)
        v = ra.Visuals([ra.Place("unit", a)])
        assert v.scene.part_count == sum(p.visible for p in a.parts)


def test_all_free_objects_settle():
    pytest.importorskip("robophysics")
    for e in ra.search(motion="free"):
        obj = ra.load(e.name)
        p = ra.Place("sample", obj, (0, 0, 0.01), yaw=0.27)
        world = ra.make_world([p], iterations=8)
        key = world.key("sample.body", "position")
        start = world.observe()[key].copy()
        state = world.step(steps=48)
        np.testing.assert_allclose(state[key], start - [0, 0, 0.01], atol=5e-4, err_msg=e.name)
        world.reset()
        np.testing.assert_array_equal(world.observe()[key], start)
