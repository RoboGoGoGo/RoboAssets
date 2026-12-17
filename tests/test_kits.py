import numpy as np
import pytest

import roboassets as ra
from roboassets.kits import KITS
from roboassets.solids import body_frame


def test_component_search():
    assert len(ra.designs(component="palm")) == 160
    assert len(ra.search(component="dough_scraper")) == 8
    assert ra.search(component="unknown") == ()
    assert len(ra.search("reach", component="grout_brush", interaction="scrub")) == 1
    assert ra.load("grout_brush_reach").affordances() == ("grasp", "lift", "scrub")
    assert ra.designs(component="grout_brush")[0].components == ("grout_brush", "palm")
    assert len({e.components for e in ra.search() if e.components}) == len(KITS)


def test_connected_and_distinct():
    seen = {}
    broken = []
    for name in KITS:
        model = ra.load(name)
        assert model.sites and model.affordances()
        assert model.affordances() == KITS[name].actions
        for link in {p.link for p in model.parts}:
            members = [p for p in model.parts if p.visible and p.link == link]
            pos = np.array([p.center for p in members])
            half = np.array([p.half for p in members])
            connected = (
                np.abs(pos[:, None] - pos[None, :]) <= half[:, None] + half[None, :] + 1e-8
            ).all(2)
            reached = connected[0]
            while True:
                expanded = connected[reached].any(0)
                if np.array_equal(reached, expanded):
                    break
                reached = expanded
            if not reached.all():
                broken.append((name, link, np.flatnonzero(~reached).tolist()))
        # Reject geometries that only differ by a per-axis rescaling or finish.
        lo, hi = model.bounds
        key = tuple(
            sorted(
                tuple(np.round(np.r_[(p.center - lo) / (hi - lo), p.half / (hi - lo)], 5))
                for p in model.parts
                if p.visible
            )
        )
        assert key not in seen, (name, seen.get(key))
        seen[key] = name
    assert not broken, broken[:10]


def test_detailed_inertia():
    pytest.importorskip("robophysics")
    for name, spec in KITS.items():
        if spec.motion != "free":
            continue
        model = ra.load(name, fidelity="L1")
        frame, solid = body_frame(model)
        assert (solid.inertia > 0).all(), name
        assert (frame[:3, 3] >= model.bounds[0]).all(), name
        assert (frame[:3, 3] <= model.bounds[1]).all(), name
        assert solid.volume > 0, name


def test_all_dock_combinations():
    entries = [e for e in ra.search(interaction="receive") if e.components]
    receivers = {e.components[1]: ra.dock(e.components[1]) for e in entries}
    assert len(entries) == 400 and len(receivers) == 20
    # Translating the whole part down 16 mm must admit exactly one key pattern.
    for e in entries:
        a = ra.load(e.name, fidelity="L1")
        pins = np.asarray([p.center[:2] for p in a.parts if p.name.startswith("pin_")])
        assert len(pins) == 5
        plug, socket = e.components
        for key in (plug, socket):
            lands = np.array(
                [(*p.center[:2], *p.half[:2]) for p in receivers[key].parts if p.center[2] > 0.008]
            )
            overlap = np.abs(pins[:, None] - lands[:, :2]) < lands[:, 2:] + 0.006 - 1e-8
            assert bool(np.any(overlap.all(2))) == (key != plug), e.name


def test_keyed_drop_and_wrong_socket():
    pytest.importorskip("robophysics")
    obj = ra.Place("adapter", ra.load("anvil_to_tower", fidelity="L1"), (0, 0, 0.031))
    for key, target in [("anvil", 0.010), ("hook", 0.026)]:
        world = ra.make_world([ra.Place("dock", ra.dock(key)), obj])
        world.step(steps=80)
        assert obj.interaction_points(world)["plug"][2] == pytest.approx(target, abs=0.0005)
        world.reset()
        assert obj.interaction_points(world)["plug"][2] == pytest.approx(0.031)


def test_open_case_placement():
    pytest.importorskip("robophysics")
    for access in ("hatch", "wings", "bypass", "fold", "pullout"):
        case = ra.Place("case", ra.load("snacks_sled_" + access))
        world = ra.make_world([case])
        before = case.interaction_points(world)
        commands = {world.key("case." + j.name, "effort"): 18 for j in case.asset.joints}
        world.step(commands, steps=160)
        after = case.interaction_points(world)
        for j in case.asset.joints:
            assert np.linalg.norm(after[j.name] - before[j.name]) > 0.09
        shift = after["floor"] - before["floor"]
        np.testing.assert_allclose(shift, [0, -0.208 if access == "pullout" else 0, 0], atol=1e-7)


def test_landing_in_each_insert():
    cases = ra.search(component="feet", mechanism="hinge")
    assert len(cases) == 72
    for entry in cases:
        model = ra.load(entry.name)
        center = ra.Place("bin", model).interaction_points()["floor"]
        for p in model.parts:
            if p.link == "fixed" and p.center[2] > center[2]:
                assert (np.abs(p.center[:2] - center[:2]) >= p.half[:2] + 0.010 - 1e-9).any(), (
                    entry.name
                )


def test_preview_joint_limits():
    pytest.importorskip("robographics")
    a = ra.Place("unit", ra.load("spools_feet_hatch"))
    view = ra.Visuals([a])
    view.set_joint("unit", "lid", 1)
    with pytest.raises(ValueError):
        view.set_joint("unit", "lid", 2)
    with pytest.raises(ValueError):
        view.set_joint("other", "lid", 1)
