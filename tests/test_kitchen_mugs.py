"""Swap drinking vessels without moving the coffee service or invalidating a saved grasp."""

import json

import numpy as np
import pytest

import roboassets as ra
from roboassets.kitchen_design import ORDER, mug_route, slots
from roboassets.kitchen_stock import supports

MUGS = ra.models_for("mug")
COUNTER = "cortado_mug"


def test_camping_mug_avoids_the_handle_without_changing_replay_or_span():
    key = "pbr_camping_mug"
    stock = ra.load(key)
    saved = ra.ggg.dumps(stock)
    original = ra.ParallelGrip().bind(stock)
    revised = ra.ParallelGrip().bind(ra.surface_grasp(key))
    assert original.span == pytest.approx(revised.span, abs=1e-8)
    assert original.left[1] == original.right[1] == 0
    assert revised.left[0] == revised.right[0] == pytest.approx(stock.parts[1].center[0], abs=1e-8)
    assert revised.left[1] == pytest.approx(-0.032, abs=1e-8)
    assert revised.right[1] == pytest.approx(0.032, abs=1e-8)
    assert ra.ggg.loads(saved) == stock


def test_mug_grips_follow_the_selected_body_and_replay():
    options = ra.kitchen_options(706812)[COUNTER]["choices"]
    fits = set(ra.variants_for("mug", grasp_mm=(0, 85)))
    assert len(fits) == 8
    for row in options:
        key = row["model"]
        if key.startswith("scan_"):
            assert "grip_sites" not in row and key not in fits
            continue
        asset = ra.load_variant("mug", key, fidelity="L1")
        assert row["grip_sites"] == ra.model_info(key)["grip_sites"]
        trial = ra.ParallelGrip().bind(asset)
        assert row["grip_width_mm"] == pytest.approx(trial.span * 1000, abs=0.00051)
        np.testing.assert_allclose(
            row["grip_points_mm"], np.array([trial.left, trial.right]) * 1000, atol=0.00051
        )
        assert trial.fits == (key in fits)
        if not trial.fits:
            assert all(frame.state == "blocked" for frame in trial.cycle())
            trial = ra.ParallelGrip(opening=trial.span + 0.01).bind(asset)
        frames = trial.cycle()
        assert frames[280].state == "holding" and frames[280].height == pytest.approx(0.08)
        assert frames[-1].state == "released" and frames[-1].height == 0
        assert trial.reset() == frames[0]


def test_all_mug_footprints_and_table_handles():
    # Test the full projected envelope, including a handle. A collision-free
    # handle could still hang past the front edge of the counter.
    found = {"table": set(), "counter": set(), "shelf": set()}
    for plan in ORDER:
        inventory = slots(*plan)
        surfaces = supports(inventory)
        fixed = {s.choices[0].name: s.choices[0] for s in inventory}
        flatware = [p for p in fixed.values() if p.asset.name == "butter_spreader"]
        for slot in inventory:
            if not slot.swappable:
                continue
            for mug in slot.choices:
                if mug.asset.name not in MUGS:
                    continue
                owner, key = surfaces[mug.name]
                unit = fixed[owner]
                surface = next(part for part in unit.asset.parts if part.name == key)
                transform = np.linalg.inv(unit.root) @ mug.root
                extent = abs(transform[:3, :3]) @ np.ptp(mug.asset.bounds, axis=0) / 2
                center = (transform @ [*mug.asset.bounds.mean(axis=0), 1])[:3] - surface.center
                assert center[2] - extent[2] == pytest.approx(surface.half[2])
                # Intermediate offsets are linear between these two extremes.
                for dx in (0, 0.052) if mug.name == COUNTER else (0,):
                    local = center - dx * unit.root[0, :3]
                    assert np.all(abs(local[:2]) + extent[:2] <= surface.half[:2] + 1e-8)
                if owner.startswith("table"):
                    nearby = min(flatware, key=lambda p: np.linalg.norm(p.root[:3, 3] - mug.center))
                    # The two turned mugs use -Y for their handles. The white
                    # scan has its handle on -X. The remaining mugs use +X.
                    direction = (1, 0)
                    if mug.asset.name in (COUNTER, "stoneware_diner_mug"):
                        direction = (0, -1)
                    if mug.asset.name == "scan_threshold_porcelain_coffee_mug_all_over_bead_white":
                        direction = (-1, 0)
                    np.testing.assert_allclose(
                        mug.root[:2, :2] @ direction, nearby.root[:2, 0], atol=1e-8
                    )
                    found["table"].add(mug.asset.name)
                elif mug.name == COUNTER:
                    found["counter"].add(mug.asset.name)
                else:
                    found["shelf"].add(mug.asset.name)
    assert all(choices == set(MUGS) for choices in found.values())


@pytest.mark.parametrize("placement", range(5))
def test_counter_choices_preserve_coffee_service_and_replay(placement):
    base = ra.kitchen_recipe(706812, template="townhouse_bar", size="standard", placement=placement)
    room = ra.kitchen(**base)
    index = next(i for i, p in enumerate(room.places) if p.name == COUNTER)
    options = ra.kitchen_options(**base)[COUNTER]
    assert options["object_type"] == "mug"
    assert options["installed"] == COUNTER
    assert {q["model"] for q in options["choices"]} == set(MUGS)
    for choice in options["choices"]:
        recipe = {**base, "swaps": {COUNTER: choice["model"]}}
        changed = ra.kitchen(**json.loads(json.dumps(recipe)))
        assert changed.recipe() == recipe
        mug = changed.places[index]
        assert mug.asset.name == choice["model"]
        assert list(mug.center) == choice["origin_m"]
        assert mug.yaw == choice["yaw_rad"]
        assert mug.center[0] == room.places[index].center[0]
        assert changed.places[:index] == room.places[:index]
        assert changed.places[index + 1 :] == room.places[index + 1 :]


def test_mug_variants_are_independent_of_the_preset_robot_approach():
    recipe = ra.kitchen_recipe(30, robot="mobile_panda")
    assert mug_route(ra.kitchen(**recipe).places)
    samples = [ra.sample_variants(recipe, seed=n, slots=COUNTER) for n in range(len(MUGS))]
    assert {s["swaps"][COUNTER] for s in samples} == set(MUGS)
    for sample in samples:
        room = ra.kitchen(**sample)
        if sample["swaps"][COUNTER] == COUNTER:
            assert mug_route(room.places)
        else:
            with pytest.raises(ValueError, match="original cortado_mug"):
                mug_route(room.places)
