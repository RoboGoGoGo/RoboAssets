"""Check seating against geometry with free bases, loose inserts and loose lids."""

import numpy as np
import pytest

import roboassets as ra


def piece(name, z=0, *, x=0, yaw=0):
    return ra.Place(name, ra.load(name, fidelity="L1"), (x, 0, z), yaw=yaw)


def test_sets_and_recipes():
    entries = ra.search(family="food_storage")
    assert len(entries) == 9
    for entry in entries:
        model = piece(entry.name).asset
        assert model.affordances() == entry.interactions
        assert ra.ggg.loads(ra.ggg.recipe(design=entry.name, fidelity="L1")) == model


@pytest.mark.parametrize("turned", [False, True])
@pytest.mark.parametrize("group", ["butter", "bento", "steamer"])
def test_loose_covers(group, turned):
    pytest.importorskip("robophysics")
    yaw = np.pi / 2 if turned else 0
    if group == "butter":
        base = piece("butter_dish")
        insert = piece("butter_stick", 0.018)
        lid = piece("butter_hood", 0.063, yaw=yaw)
        # A crosswise hood hits the top of the butter at 40 mm.
        heights = ("middle", 0.023, "ceiling", 0.084 if turned else 0.052)
    elif group == "bento":
        base = piece("divided_bento")
        x = base.interaction_points()["pocket"][0]
        insert = piece("bento_cup", 0.014, x=x)
        lid = piece("bento_lid", 0.074, yaw=yaw)
        heights = ("tab", 0.048, "seat", 0.069 if turned else 0.062)
    else:
        base = piece("steamer_pan")
        insert = piece("steamer_basket", 0.098)
        lid = piece("steamer_lid", 0.172, yaw=yaw)
        heights = ("slat", 0.095, "seat", 0.160 if turned else 0.150)

    world = ra.make_world([base, insert, lid], dt=0.002)
    target, z, seat, top = heights
    for steps in (150, 50):
        world.step(steps=steps)
        assert insert.interaction_points(world)[target][2] == pytest.approx(z, abs=0.0005)
        assert lid.interaction_points(world)[seat][2] == pytest.approx(top, abs=0.0005)
