"""Verify fits in aligned orientations and independent bodies in the room downloads."""

import json
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.guides import WAYS


def _boxes(p):
    rotation = p.root[:3, :3]
    parts = [b for b in p.asset.parts if b.visible]
    return (
        np.array([rotation @ b.center + p.center for b in parts]),
        np.array([abs(rotation) @ b.half for b in parts]),
    )


def _intersects(a, b, offset=(0, 0, 0)):
    x, h = a
    y, j = b
    return bool((abs(x[:, None] - y - offset) < h[:, None] + j - 1e-8).all(2).any())


def test_rail_travel_and_rejection():
    rails = {key: _boxes(ra.Place("rail", ra.load(key + "_rail"))) for key in WAYS}
    for profile in WAYS:
        slides = ra.search(component=profile, interaction="slide")
        assert len(slides) == 12
        for entry in slides:
            carriage = _boxes(ra.Place("slide", ra.load(entry.name)))
            for other, rail in rails.items():
                for x in (-0.16, 0, 0.16):
                    assert _intersects(rail, carriage, (x, 0, 0.012)) == (profile != other), (
                        entry.name
                    )
                assert _intersects(rail, carriage, (0, 0, 0.011))


def test_drive_fit():
    arbors = ra.search(family="drive_shafts", interaction="drive")
    assert len(arbors) == 6
    for e in arbors:
        base = _boxes(ra.Place("arbor", ra.load(e.name)))
        for hub in ra.place_set("square_drive_hubs"):
            shape = _boxes(ra.Place("hub", hub.asset))
            assert not _intersects(base, shape, (0, 0, 0.016)), (e.name, hub.name)
            assert _intersects(base, shape, (0.002, 0, 0.016))


def test_width_overrides_are_local_and_keep_anchors():
    default = ra.place_environment("turning_cell", prefix="east_", yaw=0.3)
    overrides = {"field_case_480mm_2": 391}
    adjusted = ra.place_environment("turning_cell", prefix="east_", yaw=0.3, widths_mm=overrides)
    assert overrides == {"field_case_480mm_2": 391}
    changed = []
    for original, current in zip(default, adjusted, strict=True):
        assert original.name == current.name
        np.testing.assert_allclose(original.root, current.root)
        if original.asset != current.asset:
            changed.append(current.name)
            assert current.asset == ra.create("field_case_480mm", width_mm=391, fidelity="L1")
            assert np.ptp(current.asset.bounds[:, 0]) == pytest.approx(0.391)
    assert changed == ["east_field_case_480mm_2"]
    suite = ra.place_environment("guest_suite", widths_mm={"piano_bench_1100mm": 965})
    bench = next(p for p in suite if p.name == "piano_bench_1100mm")
    assert bench.asset.name == "piano_bench_965mm"
    assert np.ptp(bench.asset.bounds[:, 0]) == pytest.approx(0.965)
    for a, b in combinations(suite, 2):
        assert not _intersects(_boxes(a), _boxes(b)), (a.name, b.name)


@pytest.mark.parametrize(
    "label, width, message",
    [
        ("missing", 965, "Unknown width override"),
        ("wingback_queen", 965, "no adjustable width"),
        ("piano_bench_1100mm", 1461, "740..1460"),
        ("piano_bench_1100mm", None, "integer width"),
        ("piano_bench_1100mm", 965.5, "integer width"),
    ],
)
def test_invalid_width_override(label, width, message):
    with pytest.raises(ValueError, match=message):
        ra.place_environment("guest_suite", widths_mm={label: width})


@pytest.mark.parametrize("key", ra.ENVIRONMENTS)
def test_environment(key):
    places = ra.place_environment(key)
    assert len({p.name for p in places}) == len(places)
    setups = ra.robot_setups(key)
    optional = {name for robot, cargo in setups.items() for name in (robot, *cargo)}
    full = ra.place_environment(key, robot="preset")
    assert not any(p.asset.name in ra.robots.ROBOT_IDS for p in places)
    assert {p.name for p in full} - {p.name for p in places} == optional
    assert tuple(p for p in full if p.name not in optional) == places
    for robot, cargo in setups.items():
        active = ra.place_environment(key, robot=robot)
        assert {p.name for p in active} == {p.name for p in places} | {robot, *cargo}
    for change in ra.room_poses(key).values():
        assert not {k.split(".")[0] for k in change} & optional
    moved = ra.place_environment(key, (2, 3, 0), yaw=np.pi / 2, prefix="copy_")
    for p, q in zip(places, moved, strict=True):
        assert q.name == "copy_" + p.name
        x, y, z = p.center
        np.testing.assert_allclose(q.center, (2 - y, 3 + x, z), atol=1e-10)
        assert q.yaw == pytest.approx(p.yaw + np.pi / 2)
    for a, b in combinations(places, 2):
        assert not _intersects(_boxes(a), _boxes(b)), (a.name, b.name)
    with ZipFile(Path(__file__).resolve().parents[1] / "docs/environments.zip") as archive:
        index = json.loads(archive.read("index.json"))
        assert index["environments"][key] == ra.environment_info(key)
        rows = index["sets"][key]
        assert archive.read(f"sets/{key}.glb").startswith(b"glTF")
        original = ra.place_environment(key, simulation=False, robot="preset")
        for p, row in zip(original, rows, strict=True):
            assert (p.name, p.asset.name, p.center, p.yaw) == (
                row["name"],
                row["asset"],
                tuple(row["center"]),
                row["yaw"],
            )
            stem = row.get("object", p.asset.name)
            assert ra.ggg.loads(archive.read(f"objects/{stem}.ggg")) == p.asset
            if "options" in row:
                assert ra.create(row["asset"], **row["options"]) == p.asset
                assert archive.read(f"objects/{stem}.glb").startswith(b"glTF")


@pytest.mark.parametrize("key", ra.ENVIRONMENTS)
def test_environment_at_rest(key):
    pytest.importorskip("robophysics")
    places = ra.place_environment(key)
    world = ra.make_world(places, dt=0.002)
    state = world.observe()
    initial = {
        world.key(p.name + ".body", "position"): state[
            world.key(p.name + ".body", "position")
        ].copy()
        for p in places
        if p.asset.movable
    }
    final = world.step(steps=120)
    for name, pos in initial.items():
        np.testing.assert_allclose(final[name], pos, atol=0.0005, err_msg=name)


def _members(places):
    """Compare shape, finish and absolute pose independent of automatic part IDs."""
    return sorted(
        (
            tuple(np.round(p.root[:3, :3] @ b.center + p.center, 7)),
            b.size,
            b.round_axis,
            b.finish.rgb,
        )
        for p in places
        for b in p.asset.parts
        if b.visible
    )


def test_truck_interchange():
    chassis = ra.search(family="truck_chassis")
    bodies = ra.search(family="truck_bodies")
    assert (len(chassis), len(bodies)) == (4, 12)
    for cab in chassis:
        assemblies = {e.components[1]: e.name for e in ra.search(component=cab.name)}
        assert len(assemblies) == len(bodies)
        for body in bodies:
            truck, module = ra.place_truck(
                cab.name, body.name, (3, 1, 0), yaw=np.pi / 2, prefix="test_"
            )
            assert truck.name == "test_" + cab.name and module.name == "test_" + body.name
            assert truck.asset.fidelity == module.asset.fidelity == "L1"
            a, b = _boxes(truck), _boxes(module)
            assert not _intersects(a, b)
            # Off the deck by 25 mm laterally or 50 mm longitudinally hits the stops.
            for delta in (
                (0.025, 0, 0),
                (-0.025, 0, 0),
                (0, 0.05, 0),
                (0, -0.05, 0),
                (0, 0, -0.001),
            ):
                assert _intersects(a, b, delta)
            bounds = np.stack([truck.bounds, module.bounds])
            center = (bounds[:, 0].min(0) + bounds[:, 1].max(0)) / 2
            center[2] = 0
            assembled = ra.Place("combined", ra.load(assemblies[body.name]), center, np.pi / 2)
            assert _members((truck, module)) == _members((assembled,))
    with pytest.raises(ValueError):
        ra.place_truck("family_sedan", bodies[0].name)
    with pytest.raises(ValueError):
        ra.place_truck(chassis[0].name, "can")


def test_fixture_hole_clearance():
    from roboassets.fixture_grid import PATTERNS

    for key, pattern in PATTERNS.items():
        plate = ra.Place("plate", ra.load(key, fidelity="L1"))
        openings = plate.interaction_points()
        centers = np.array(pattern) * 0.04
        centers = centers - (centers.min(0) + centers.max(0)) / 2
        for i, (x, y) in enumerate(centers):
            np.testing.assert_allclose(openings[f"hole_{i}"], [x - 0.007, y, 0.008], atol=1e-10)
            for entry in ra.search(family="fixture_studs"):
                stud = ra.load(entry.name, fidelity="L1")
                post = next(p for p in stud.parts if p.name == "post")
                base = post.center[2] - post.half[2]
                fixture = _boxes(ra.Place("stud", stud, (x, y, -base)))
                assert not _intersects(_boxes(plate), fixture)
                assert _intersects(_boxes(plate), fixture, (0.002, 0, 0))


def test_stock_labels():
    codes = set()
    for entry in ra.search(environment="supermarket", interaction="scan"):
        model = ra.load(entry.name, fidelity="L1")
        if entry.name in ra.robots.ROBOT_IDS:
            assert any("scan" in s.actions for s in model.sites)
            continue
        title, barcode = model.markings
        assert title.text == entry.name.replace("_", " ").upper()
        assert barcode.style == "barcode" and barcode.face == "back"
        assert barcode.text not in codes
        codes.add(barcode.text)
    assert len(codes) == 34
    assert all(
        not ({"textile", "wood", "leather"} & set(e.materials))
        for e in ra.search(environment="supermarket", interaction="scan")
    )
    assert all(
        set(entry.materials) <= {"paper", "polymer"} for entry in ra.search(family="dry_groceries")
    )
    assert ra.search("paper_grocery_bag")[0].materials == ("paper",)


def test_studio_robot_setups():
    manifest = Path(__file__).parents[1] / "studio/data/room-setups.json"
    assert json.loads(manifest.read_text()) == {
        room: {key: list(cargo) for key, cargo in ra.robot_setups(room).items()}
        for room in ra.ENVIRONMENTS
    }
    with pytest.raises(ValueError, match="Unknown robot preset"):
        ra.place_environment("home_kitchen", robot="unknown")
