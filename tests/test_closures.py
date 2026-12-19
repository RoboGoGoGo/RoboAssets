import math

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize("name", ra.CLOSURES)
def test_seat_release_mass_and_serialization(name):
    c = ra.ScrewCap(name)
    initial = ra.load(name)
    # A released lid must take its trim and any off-axis flip hinge with it.
    moving = {"knob", "disk", "skirt", "hinge", "cap", "lid", "nozzle"}
    if any(p.name == "body_3" for p in initial.parts):
        moving.update({"body_3", "body_4", "body_5", "head", "trigger"})
    before = {p.name: p for p in initial.parts if p.visible}
    on_cap = {p.name: p for p in c.cap.parts if p.visible}
    assert on_cap.keys() == moving & before.keys()
    assert {p.name for p in c.container.parts if p.visible} == before.keys() - moving
    for key, part in on_cap.items():
        np.testing.assert_allclose(
            np.add(part.center, (*c.axis, c.seat)), before[key].center, atol=1e-12
        )
    assert all(m.part in on_cap for m in c.cap.markings)
    assert c.step(0.1, steps=20) == 0
    assert c.step(0.4, steps=30) > 0
    assert not c.released
    assert c.rise == pytest.approx(c.angle * c.pitch / (2 * math.pi))
    assert c.step(-0.4, steps=40) == 0
    c.step(0.5, steps=2000)
    assert c.released
    container, cap = c.placements()
    assert cap.bounds[0, 2] - container.bounds[1, 2] == pytest.approx(0.001)
    assert sum(p.mass for a in (container.asset, cap.asset) for p in a.parts) == pytest.approx(
        sum(p.mass for p in initial.parts)
    )
    for p in (container, cap):
        assert ra.Asset.loads(p.asset.dumps()) == p.asset
    c.reset()
    assert c.rise == 0 and c.speed == 0 and not c.released


def test_forces_and_guards():
    c = ra.ScrewCap("olive_oil")
    with pytest.raises(ValueError, match="Release"):
        c.world()
    with pytest.raises(ValueError, match="Lift"):
        c.placements(lift=0.01)
    assert c.step(0.275, axial_force=20) > 0
    c.step(0.5, steps=1000)
    with pytest.raises(ValueError, match="released"):
        c.step(0.1)
    for name in ("dinner_fork", ra.load("cup"), "missing"):
        with pytest.raises(ValueError):
            ra.ScrewCap(name)
    for kw in ({"pitch": 0}, {"resistance": -1}, {"cap_mass": 10}, {"damping": float("nan")}):
        with pytest.raises(ValueError):
            ra.ScrewCap("honey_jar", **kw)


def test_reference_and_rigid_handoff():
    pytest.importorskip("robophysics")
    c = ra.ScrewCap(ra.reference("water_bottle", texts={"label": "WATER"}))
    assert c.container.markings[0].text == "WATER"
    assert c.cap.sites[0].name == "lid"
    c.step(0.42, steps=800)
    p, q = c.placements(lift=0.03)
    world = c.world(lift=0.03)
    initial = q.interaction_points(world)["lid"]
    world.step(steps=20)
    np.testing.assert_allclose(
        q.interaction_points(world)["lid"], initial - [0, 0, 0.031], atol=0.001
    )
    np.testing.assert_allclose(
        p.interaction_points(world)["body"], p.interaction_points()["body"], atol=0.001
    )
    world.reset()
    np.testing.assert_allclose(q.interaction_points(world)["lid"], initial, atol=1e-8)


@pytest.mark.parametrize(
    "name", ["surface_cleaner_bottle", "window_cleaner_bottle", "stain_remover_bottle"]
)
def test_sprayer_turns_about_its_offset_neck(name):
    initial = ra.load(name)
    neck = next(p for p in initial.parts if p.name == "body_2")
    c = ra.ScrewCap(name)
    assert c.axis == neck.center[:2] and c.axis[0] != 0
    c.step(0.4, steps=20)
    _, lid = c.placements()
    assert lid.yaw > 0
    collar = next(p for p in lid.asset.parts if p.name == "body_3")
    np.testing.assert_allclose((lid.root @ np.r_[collar.center, 1])[:2], neck.center[:2])
    assert {"head", "trigger", "nozzle"} <= {p.name for p in lid.asset.parts}
    c.step(0.6, steps=2000)
    assert c.released
    pytest.importorskip("robophysics")
    world = c.world(lift=0.01)
    world.step(steps=5)
