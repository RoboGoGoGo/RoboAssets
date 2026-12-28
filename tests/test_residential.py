"""Audit all room footprints, inventory choices and moving stations."""

import json
from itertools import combinations, product
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
from test_environments import _boxes, _intersects
from test_home_kitchen import _fixture_sweeps, _hits

import roboassets as ra
from roboassets.residential import (
    AISLE,
    ORDER,
    VARIATIONS,
    _laundry,
    dimensions,
    slots,
)


@pytest.fixture(scope="module")
def manifest():
    with ZipFile(Path(__file__).parents[1] / "studio/public/homes.zip") as z:
        return json.loads(z.read("index.json"))


@pytest.mark.parametrize("i", range(len(ORDER)))
def test_home(i, manifest, tmp_path):
    plan = manifest["plans"][i]
    room = ra.residential(i)
    assert room == ra.residential(**room.recipe())
    assert (room.template, room.size) == ORDER[i]
    assert len({p.name for p in room.places}) == len(room.places)
    assert all(
        p.center == tuple(row["center"])
        and p.name == row["name"]
        and p.asset.name == manifest["models"][row["model"]]["name"]
        for p, row in zip(room.places, plan["rows"], strict=True)
    )
    ra.save_layout(tmp_path / "test.zip", "home", room.places)
    choices = slots(*ORDER[i])
    for a, b in combinations(choices, 2):
        for p, q in product(a.choices, b.choices):
            assert not _intersects(_boxes(p), _boxes(q)), (p.name, q.name)
    assert not any(p.asset.name in ra.robots.ROBOT_IDS for p in room.places)
    for model in plan["robots"]:
        active = ra.residential(i, robot=model)
        assert active == ra.residential(**active.recipe())
        assert active.places[:-1] == room.places
        added = active.places[-1]
        assert added.name == model
        assert list(added.center) == plan["robots"][model]["center"]
        assert all(not _intersects(_boxes(added), _boxes(p)) for p in room.places)
    full = ra.residential(i, density="cluttered", robot="mobile_panda").places
    _fixture_sweeps(full, doors_only=False)
    width, depth = dimensions(*ORDER[i])
    robot = next(p for p in full if p.name == "mobile_panda")
    assert robot.center[0] == width - AISLE / 2
    # Sweep the stowed robot's full envelope along its straight approach.
    lo, hi = robot.bounds
    hi[1] = -0.50 + hi[1] - robot.center[1]
    sweep = (((lo + hi) / 2)[None, :], ((hi - lo) / 2)[None, :])
    for p in full:
        if p != robot:
            assert not _intersects(sweep, _boxes(p)), p.name
    assert lo[1] > -depth
    for p in full:
        if not p.asset.movable or not p.center[2]:
            continue

        def supported(q, p=p):
            c, h = _boxes(q)
            return np.any(
                (abs(c[:, :2] - p.center[:2]) <= h[:, :2]).all(axis=1)
                & (abs((c + h)[:, 2] - p.center[2]) < 1e-6)
            )

        assert any(supported(q) for q in full if p != q), p.name


@pytest.mark.parametrize("dryer", [False, True])
def test_laundry_motion(dryer):
    asset = _laundry(dryer)
    for j in asset.joints:
        fixed = [b for b in asset.parts if b.link != j.name]
        obs = (
            np.array([b.center for b in fixed]),
            np.array([b.half for b in fixed]),
            np.array([b.name for b in fixed]),
        )
        for amount in np.linspace(0, j.travel, 81):
            m = j.transform(amount)
            for b in asset.parts:
                if b.link == j.name:
                    assert not _hits(obs, m[:3, :3], (m @ [*b.center, 1])[:3], b.half)


def test_overrides():
    room = ra.residential(
        VARIATIONS - 1,
        template="laundry_room",
        size="standard",
        household=3,
        density="busy",
        finishes={"fronts": "navy"},
    )
    assert room == ra.residential(**room.recipe())
    assert {"washer", "dryer", "rowan_ironing_station"} <= {p.name for p in room.places}
    for invalid in (
        {"seed": VARIATIONS},
        {"template": "shop"},
        {"density": "packed"},
        {"household": -1},
        {"finishes": {"floor": "red"}},
    ):
        with pytest.raises(ValueError):
            ra.residential(**invalid)
