from pathlib import Path

import numpy as np
import pytest

import roboassets as ra
from roboassets import captures
from roboassets.collection import daily, ikea


def test_lookup():
    assert tuple(e.name for e in ra.search(motion="free")) == ra.ITEM_KINDS
    assert ra.search("Olive OIL", family="bottles")[0].name == "olive_oil"
    assert not ra.search("olive_oil", motion="fixed")
    assert ra.load("olive_oil") is ra.load("olive_oil")
    with pytest.raises(KeyError):
        ra.load("unknown")
    with pytest.raises(ValueError):
        ra.search(motion="unknown")


def test_all_geometry_is_distinct():
    seen = {}
    for entry in ra.search():
        a = ra.load(entry.name)
        assert a.name == entry.name
        assert a.movable == (entry.motion == "free")
        assert bool(a.joints) == (entry.motion == "articulated")
        assert ra.Asset.loads(a.dumps()) == a
        assert a.bounds[0, 2] == pytest.approx(0, abs=1e-8)
        key = tuple(sorted((p.size, p.center, p.profile) for p in a.parts if p.visible))
        # A SKU may share a layout within its documented recipe family.
        # Keep the original uniqueness invariant across all other catalog IDs.
        if key in seen:
            other = seen[key]
            assert (
                a.name in ikea.MODELS
                or other in ikea.MODELS
                or (a.name in daily.MODELS and other in daily.MODELS)
            ), (other, a.name)
            assert ra.quality(other).group == ra.quality(a.name).group, (other, a.name)
        if key not in seen or a.name not in ikea.MODELS:
            seen[key] = a.name
        if a.movable:
            (proxy,) = [p for p in a.parts if p.collision]
            assert (a.bounds[0] >= proxy.center - proxy.half - 0.001).all()
            assert (a.bounds[1] <= proxy.center + proxy.half + 0.001).all()


def test_catalog_index():
    docs = Path(__file__).resolve().parents[1] / "docs"
    index = (docs / "catalog.md").read_text(encoding="utf-8")
    rows = [line.split("|") for line in index.splitlines() if line.startswith("| `")]
    entries = {row[1].strip(" `"): row for row in rows}
    assert len(entries) == len(rows) == len(ra.designs())
    for design in ra.designs():
        row = entries[design.default_id]
        if design.widths_mm:
            assert tuple(map(int, row[2].split(","))) == design.widths_mm
        assert (docs / "catalog" / (design.family + ".jpg")).is_file()


def test_render_bindings():
    pytest.importorskip("robographics")
    for e in ra.search():
        a = ra.load(e.name)
        v = ra.Visuals([ra.Place("unit", a)])
        if e.name in captures.MODELS:
            # The source scene can bind multiple primitives to the one rigid proxy.
            import json
            import struct

            data = captures.visual(e.name)
            length = struct.unpack_from("<I", data, 12)[0]
            gltf = json.loads(data[20 : 20 + length])
            expected = sum(
                len(gltf["meshes"][node["mesh"]]["primitives"])
                for node in gltf["nodes"]
                if "mesh" in node
            )
            assert v.scene.part_count == expected, e.name
        else:
            assert v.scene.part_count == sum(p.visible for p in a.parts) + len(a.markings)


def test_all_free_objects_settle():
    pytest.importorskip("robophysics")
    for e in ra.search(motion="free"):
        obj = ra.load(e.name)
        p = ra.Place("sample", obj, (0, 0, 0.01), yaw=0.27)
        # Use the normal contact solver here. The separate low-iteration
        # functionality audit records lateral drift on thin objects.
        world = ra.make_world([p])
        key = world.key("sample.body", "position")
        start = world.observe()[key].copy()
        state = world.step(steps=48)
        np.testing.assert_allclose(state[key], start - [0, 0, 0.01], atol=5e-4, err_msg=e.name)
        world.reset()
        np.testing.assert_array_equal(world.observe()[key], start)


def test_fixture_contacts():
    pytest.importorskip("robophysics")
    surfaces = {
        "chair": "seat",
        "rack": "shelf_0",
        "organizer": "cell_0",
        "racks": "shelf_0",
        "sorting": "cell_0",
    }
    for e in ra.search(motion="fixed"):
        base = ra.Place("fixture", ra.load(e.name), yaw=0.3)
        support = surfaces.get(e.name, surfaces.get(e.family, "top"))
        if e.family == "cubbies":
            support = max(
                (p for p in base.asset.parts if p.name.startswith("shelf_")),
                key=lambda p: p.center[2],
            ).name
        obj = base.on(support, "ball", ra.load("table_tennis_ball"), gap=0.015)
        world = ra.make_world([base, obj])
        key = world.key("ball.body", "position")
        initial = world.observe()[key].copy()
        np.testing.assert_allclose(
            world.step(steps=60)[key], initial - [0, 0, 0.015], atol=1e-4, err_msg=e.name
        )


def test_articulated_presets_and_reset():
    pytest.importorskip("robophysics")
    for e in ra.search(motion="articulated"):
        unit = ra.Place("fixture", ra.load(e.name), yaw=0.2)
        world = ra.make_world([unit])
        lo, hi = unit.swept_bounds
        # Large sliding panels and bench lids need extra force or torque.
        # Lifting desks must also overcome the weight of the entire moving top.
        commands = {
            world.key(f"fixture.{j.name}", "effort"): (
                650
                if j.name == "desktop_1"
                else 90
                if e.name in ikea.MODELS and j.name.startswith(("lid_", "slider_"))
                else 30
            )
            for j in unit.asset.joints
        }
        # Apply the usual 30 N above the static load when a lift would
        # otherwise stall against gravity and its holding resistance.
        for joint in unit.asset.joints:
            if joint.pivot is None and joint.axis[2] > 0:
                mass = sum(p.mass for p in unit.asset.parts if p.link == joint.name)
                load = joint.resistance + 9.81 * mass * joint.axis[2]
                key = world.key(f"fixture.{joint.name}", "effort")
                if load >= commands[key]:
                    commands[key] = load + 30
        state = world.step(commands, steps=160)
        if e.name in {"launch_davit", "roof_access", "plover_turnstile"}:
            # The boom, steel door and turnstile take more than 0.8 s
            # to turn through their arcs under a constant 30 N m.
            hinge = next(j for j in unit.asset.joints if j.pivot is not None)
            assert 0 < state[world.key(f"fixture.{hinge.name}", "q")] < hinge.travel
            state = world.step(commands, steps=160)
        elif e.name == "gull_hanging_scale":
            # The hook balances its own weight. A 30 N pull reads below
            # the 5 kg rating, so check both that deflection and full scale.
            hook = next(j for j in unit.asset.joints if j.name == "hook")
            assert state[world.key("fixture.hook", "q")] == pytest.approx(
                30 / hook.spring.stiffness
            )
            state = world.step({world.key("fixture.hook", "effort"): 5 * 9.81}, steps=160)
        elif e.name == "adjustable_care_bed":
            # A 14.6 kg backrest with its center of mass about 0.5 m
            # from the hinge needs over 70 N m just to balance gravity.
            assert state[world.key("fixture.backrest", "q")] == 0
            state = world.step({world.key("fixture.backrest", "effort"): 100}, steps=160)
        for j in unit.asset.joints:
            q = state[world.key(f"fixture.{j.name}", "q")]
            assert q == pytest.approx(j.travel), (e.name, j.name)
            handle = unit.handle(j.name, q)
            assert (handle >= lo - 1e-8).all() and (handle <= hi + 1e-8).all()
        world.reset()
        initial = world.observe()
        for j in unit.asset.joints:
            assert initial[world.key(f"fixture.{j.name}", "q")] == 0
