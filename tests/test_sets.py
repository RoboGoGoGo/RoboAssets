"""Physical layout and public access checks for everyday collections."""

from itertools import combinations

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize("name", ra.SETS)
def test_set_geometry_and_recipes(name):
    members = ra.place_set(name)
    assert len({p.name for p in members}) == len(members)
    bounds = {}
    for p in members:
        assert ra.item(p.name) == ra.load(p.name)
        assert p.asset == ra.ggg.loads(ra.ggg.recipe(design=p.name, fidelity="L1"))
        assert p.asset.affordances() and p.asset.sites
        parts = [b for b in p.asset.parts if b.visible]
        centers = np.array([b.center for b in parts]) + p.center
        half = np.array([b.half for b in parts])
        bounds[p.name] = centers, half
    # Enclosing proxies overlap for stacked objects. Compare the actual L1 members.
    for a, b in combinations(bounds, 2):
        ac, ah = bounds[a]
        bc, bh = bounds[b]
        depth = ah[:, None] + bh - np.abs(ac[:, None] - bc)
        assert not (depth > 1e-9).all(2).any(), (a, b)


@pytest.mark.parametrize("name", ra.SETS)
def test_settles_without_tipping(name):
    pytest.importorskip("robophysics")
    members = ra.place_set(name)
    world = ra.make_world(members, dt=0.002)
    world.step(steps=120)
    for p in members:
        after = p.interaction_points(world)
        for site, point in p.interaction_points().items():
            np.testing.assert_allclose(after[site], point, atol=0.0005, err_msg=p.name)


def test_set_placement_and_names():
    source = ra.place_set("home_media")
    moved = ra.place_set("home_media", (1, 2, 0.8), yaw=np.pi / 2, prefix="other_")
    for a, b in zip(source, moved, strict=True):
        assert b.name == "other_" + a.name and a.asset == b.asset
        for site, (x, y, z) in a.interaction_points().items():
            np.testing.assert_allclose(b.interaction_points()[site], (1 - y, 2 + x, 0.8 + z))
    with pytest.raises(KeyError):
        ra.place_set("missing")


def test_download_matches_layouts():
    import json
    from pathlib import Path
    from zipfile import ZipFile

    path = Path(__file__).resolve().parents[1] / "docs" / "everyday.zip"
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        sets = json.loads(archive.read("index.json"))["sets"]
        assert set(sets) == set(ra.SETS)
        for key, rows in sets.items():
            assert archive.read(f"sets/{key}.glb").startswith(b"glTF")
            for p, row in zip(ra.place_set(key), rows, strict=True):
                assert (row["name"], tuple(row["center"]), row["yaw"]) == (p.name, p.center, p.yaw)
                assert archive.read(f"objects/{p.name}.glb").startswith(b"glTF")
                assert ra.ggg.loads(archive.read(f"objects/{p.name}.ggg")) == p.asset


def test_display_catalog_and_geometry():
    """Changing size, finish or naming alone must not count as another product."""
    seen = {}
    for family in ra.DISPLAYS:
        members = ra.place_set(family)
        # Display sets contain free objects. Articulated tools also share some families.
        catalog = ra.search(family=family, motion="free")
        assert {p.name for p in members} == {e.name for e in catalog}
        for p in members:
            lo, hi = p.asset.bounds
            parts = [b for b in p.asset.parts if b.visible]
            centers = np.array([b.center for b in parts])
            radii = np.array([b.half for b in parts])
            depth = radii[:, None] + radii - np.abs(centers[:, None] - centers)
            assert not np.triu((depth > 1e-9).all(2), k=1).any(), p.name
            normalized = np.column_stack(((centers - lo) / (hi - lo), radii / (hi - lo)))
            key = tuple(sorted(map(tuple, np.round(normalized, 6))))
            assert key not in seen, (p.name, seen.get(key))
            seen[key] = p.name
