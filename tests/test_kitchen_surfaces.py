"""The mesh is visual. The placement, contact model and link motion stay native."""

from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.visual import camera_primitive, kitchen_surfaces
from roboassets.kitchen_stock import article

rg = pytest.importorskip("robographics")
pytest.importorskip("trimesh")
pytest.importorskip("PIL")
pytestmark = pytest.mark.skipif(
    not hasattr(rg, "mesh_from_trimesh"), reason="Requires RoboGraphics with kitchen mesh support"
)


@pytest.mark.parametrize(
    "name",
    [
        "pbr_bell_pepper",
        "pbr_carrot",
        "pbr_cucumber",
        "pbr_banana",
        "pbr_olipop_classic_grape",
        "pbr_balloon_whisk",
        "pbr_cast_iron_skillet",
        *(k for k in ra.models_for("mug") if k.startswith("pbr_")),
        "pbr_stamling_dish_rack",
        "pbr_svampig_sponge",
        "pbr_yamazaki_paper_towel_dispenser_steel_wood",
    ],
)
def test_kitchen_uses_authored_surfaces_at_the_native_scale(name):
    model = article(name)
    encoded = model.dumps()
    p = ra.Place("item", model, (0.3, 0.2, 0.4), 0.75)
    source = kitchen_surfaces(model)
    assert set(source) == {part.name for part in model.parts if part.visible}
    detailed = ra.Visuals([p])
    simple = ra.Visuals([p], kitchen_detail=False)
    assert detailed.kitchen_detail and not simple.kitchen_detail
    assert detailed.labels == simple.labels
    assert detailed.scene.part_count == simple.scene.part_count == len(source)
    assert detailed.scene.triangle_count != simple.scene.triangle_count
    assert model.dumps() == encoded
    camera_primitive.cache_clear()
    restored = ra.Visuals([replace(p, asset=ra.Asset.loads(encoded))], kitchen_detail=True)
    assert detailed.placement_signature == restored.placement_signature
    np.testing.assert_array_equal(
        rg.WorldBatch([detailed.scene]).transforms(), rg.WorldBatch([restored.scene]).transforms()
    )


def test_kitchen_preserves_caller_overrides_and_old_camera_runtimes(monkeypatch):
    a = article("pbr_bell_pepper")
    p = ra.Place("pepper", a)
    parts = list(a.parts)
    parts[1] = replace(parts[1], size=(0.081, 0.082, 0.091))
    assert not kitchen_surfaces(replace(a, parts=tuple(parts)))
    assert not ra.Visuals([p], background=["pepper"]).kitchen_detail
    with pytest.raises(ValueError, match="boolean"):
        ra.Visuals([p], kitchen_detail="yes")
    monkeypatch.delattr(rg, "mesh_from_trimesh")
    assert not ra.Visuals([p]).kitchen_detail
    with pytest.raises(ValueError, match="mesh_from_trimesh"):
        ra.Visuals([p], kitchen_detail=True)


def test_all_detail_moves_with_only_the_animated_lid_or_vegetable():
    pytest.importorskip("robophysics")
    pan, lid = ra.split_lid(ra.Place("pot", article("pbr_hemlagad_saucepan")))
    pepper = article("pbr_bell_pepper")
    places = [
        pan,
        lid,
        ra.Place("left", pepper, (0, 0.32, 0)),
        ra.Place("right", pepper, (0.3, 0.32, 0), 0.8),
    ]
    assert all(kitchen_surfaces(p.asset) for p in places)
    view = ra.Visuals(places, kitchen_detail=True)
    world = ra.make_world(places)
    batch = rg.WorldBatch([view.scene])
    state = world.observe()
    view.update(world, state)
    initial = batch.transforms()
    expected = initial.copy()
    moved = dict(state)
    for name in [lid.name, "left"]:
        key = name + ".body"
        pos = world.key(key, "position")
        moved[pos] = state[pos] + [0, 0, 0.19]
        rows = batch.placement_indices(instances=[view.labels[key]])
        assert len(rows) > 1
        expected[rows, 2, 3] += 0.19
    view.update_placements(world, (lid.name, "left"), moved)
    np.testing.assert_allclose(batch.transforms(), expected, atol=2e-7)
    view.update(world, state)
    np.testing.assert_array_equal(batch.transforms(), initial)


@pytest.mark.parametrize(
    "name,signature",
    [
        (
            "pbr_cast_iron_skillet",
            "c916d4e73b0760384b1dcb92034d9f88309341815ed6138a72a31750ccb1b385",
        ),
        ("pbr_frying_pan", "527e407dac14c9bb6501a6360bce2a108164a113b9ab1b32181ac82b5f0525a6"),
        ("pbr_steel_wok", "8aabbbfa2833254e02e5536b425c1e238adc91b6959ae078e0ca5dc2d1cc1d0c"),
    ],
)
def test_saved_parts_select_the_recorded_surface(name, signature):
    # Recorded with fa371fc. Mixing an old and new model with the same ID
    # must work independently of which one populated the mesh cache first.
    from roboassets.collection.pans import recorded_pan

    parts, _ = recorded_pan(name)
    saved = ra.Asset.loads(ra.Asset(name, parts).dumps())
    current = article(name)
    for obj in (current, saved, current):
        view = ra.Visuals([ra.Place("pan", obj)], kitchen_detail=True, label_resolution=0)
        assert view.kitchen_detail
        if view.placement_signature:
            assert (view.placement_signature == signature) == (obj is saved)

    custom = list(parts)
    custom[1] = replace(custom[1], center=(0, 0, 0.2))
    assert not kitchen_surfaces(replace(saved, parts=tuple(custom)))
