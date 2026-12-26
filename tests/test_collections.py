"""Regression checks for collection boundaries and manufacturer-dimensioned stock."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.presets import LAB_BOTTLES


def test_published_ids_are_partitioned_without_relabeling_variants():
    entries, designs = set(), set()
    for key in ra.COLLECTIONS:
        group = {e.name for e in ra.search(collection=key)}
        defaults = {t.default_id for t in ra.designs(collection=key)}
        assert defaults and defaults <= group
        assert entries.isdisjoint(group) and designs.isdisjoint(defaults)
        entries.update(group)
        designs.update(defaults)
        for n in group:
            q = ra.quality(n)
            assert q.collection == key
            assert bool(ra.product(n)) == bool(q.product_variants)
            if key == "products":
                assert ra.product(n)
            if q.product_variants:
                assert n in q.product_variants
                for other in q.product_variants:
                    assert ra.product_variants(other) == q.product_variants
    assert entries == {e.name for e in ra.search()}
    assert designs == {t.default_id for t in ra.designs()}
    assert ra.product_variants("ketchup") == ("ketchup_squeeze_bottle", "ketchup")
    assert ra.quality("anvil_to_tower").collection == "simulation"
    assert ra.quality("cabover_drop_side").collection == "parametric"
    assert ra.quality("mustard_jar_90mm").collection == "parametric"
    for name in ("keyboard", "microwave", "bench_blender", "twin_brewer"):
        assert ra.quality(name).collection == "simulation"
        assert ra.product(name)
    assert ra.quality("mustard_jar_62mm").collection == "parametric"
    for lookup in (ra.search, ra.designs):
        with pytest.raises(ValueError, match="collection"):
            lookup(collection="unknown")


def test_capacity_and_sku_search():
    expected = {"nalgene_2104_0016", "nalgene_2006_0016", "nalgene_1600_0016"}
    for term in ("500 mL", "500ml"):
        query = f"Nalgene {term}"
        assert {e.name for e in ra.search(query, collection="products")} == expected
        assert {t.default_id for t in ra.designs(query)} == expected
    assert [e.name for e in ra.search("2104-0016")] == ["nalgene_2104_0016"]
    assert {e.name for e in ra.search(family="lab_bottles")} == set(LAB_BOTTLES)
    assert len(LAB_BOTTLES) == 28


@pytest.mark.parametrize("name", LAB_BOTTLES)
def test_catalog_dimensions_and_cap_handoff(name):
    spec = LAB_BOTTLES[name]
    assert name.removeprefix("nalgene_").replace("_", "-") in ra.product(name).name
    assert ra.product_variants(name) == (name,)
    model = ra.load(name)
    expected = [spec.diameter_mm, spec.diameter_mm, spec.height_mm]
    np.testing.assert_allclose(np.ptp(model.bounds, axis=0) * 1000, expected)
    closed = ra.ScrewCap(name)
    parts = {p.name: p for p in closed.container.parts}
    assert parts["body"].profile[-2][0] * 2000 == pytest.approx(spec.bore_mm)
    assert np.ptp(closed.cap.bounds[:, 0]) * 1000 == pytest.approx(spec.closure_mm)
    closed.step(0.5, steps=2000)
    assert closed.released
    assert closed.cap.markings[0].text == f"{spec.capacity_ml} mL"
    pytest.importorskip("robophysics")
    world = closed.world(lift=0.01)
    world.step(steps=5)
    world.reset()
    assert all(np.isfinite(value).all() for value in world.observe().values())
