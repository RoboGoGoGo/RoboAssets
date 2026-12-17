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
