"""Physical acceptance checks for the task collection."""

import json
from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.tool_contact import TOOLS
from roboassets.inventory import DESIGNS
from roboassets.robots import RIGS, load_robot
from roboassets.room_details import WORKTOP_SPACERS
from roboassets.series import MODULES, RECIPES
from roboassets.solids import body_frame


def test_task_search():
    assert {
        e.name
        for e in ra.search(
            environment="assembly",
            interaction="expand",
            material="brass",
            mechanism="slide",
            behavior="paired",
        )
    } == {"expanding_mandrel"}
    # The kitchen fillers are cut to the hinge clearance in the room plan.
    assert {k for k in DESIGNS if k.endswith("mm")} == WORKTOP_SPACERS.keys()
    for name, d in DESIGNS.items():
        if name in WORKTOP_SPACERS:
            width = int(name.removeprefix("worktop_spacer_").removesuffix("mm"))
            model = ra.load(name)
            assert not model.movable
            assert np.ptp(model.bounds[:, 0]) == pytest.approx(width / 1000)
        if d.grams:
            assert ra.item(name) == ra.load(name)
            assert ra.load(name).supports_detail
        if d.behavior:
            a = ra.load(name, fidelity="L2")
            assert a.behavior == d.behavior
            assert ra.Asset.loads(a.dumps()) == a
        elif name in TOOLS and (fixture := ra.model_info(name).get("mechanism")):
            # A portable product can also have a clamped test fixture. Its
            # default design remains a free object with no fixed mechanism.
            a = ra.load(name, fidelity=fixture["fidelity"])
            assert a.fidelity == "L2" and not a.movable and ra.load(name).movable
            assert fixture["joint"] in {j.name for j in a.joints}
            assert ra.Asset.loads(a.dumps()) == a
        else:
            with pytest.raises(ValueError):
                ra.load(name, fidelity="L2")


def test_connected_members():
    products = [
        name
        for series in (RECIPES, MODULES)
        for name, (line, _) in series.aliases.items()
        if line.family in series.facets
    ]
    for name in (*DESIGNS, *products):
        a = ra.load(name)
        for link in {p.link for p in a.parts}:
            parts = [p for p in a.parts if p.visible and p.link == link]
            centers = np.array([p.center for p in parts])
            radii = np.array([p.half for p in parts])
            gaps = abs(centers[:, None] - centers[None, :]) - (radii[:, None] + radii[None, :])
            adjacent = (gaps <= 1e-9).all(2)
            if name in RIGS:
                # Neutral robot geometry shares a single body. Across a
                # sliding joint only, allow a quarter mm of running clearance.
                joints = load_robot(name).joints
                owners = {key: j.name for j in joints for key in j.members}
                links = np.array([owners.get(p.name, "base") for p in parts])
                for j in joints:
                    if j.kind == "prismatic":
                        across = (links[:, None] == j.name) & (links[None, :] == j.parent)
                        adjacent |= (across | across.T) & (gaps <= 0.00025 + 1e-9).all(2)
            seen = {0}
            while True:
                size = len(seen)
                seen.update(np.flatnonzero(adjacent[list(seen)].any(0)))
                if size == len(seen):
                    break
            assert len(seen) == len(parts), name


def test_mechanisms_start_at_rest():
    pytest.importorskip("robophysics")
    for name, d in DESIGNS.items():
        if not d.drives:
            continue
        asset = ra.load(name, fidelity="L2" if d.behavior else "L0")
        world = ra.make_world([ra.Place("unit", asset)])
        state = world.step(steps=45)
        for joint in asset.joints:
            assert state[world.key(f"unit.{joint.name}", "q")] == pytest.approx(0, abs=1e-7), name


def test_clearance_through_stroke():
    # All rotations in this collection are around a coordinate axis. The face
    # normals of both boxes cover all separating axes for that case.
    moving_designs = [name for name, d in DESIGNS.items() if d.drives]
    moving_designs.extend(
        name
        for name, (line, _) in MODULES.aliases.items()
        if line.family in MODULES.facets and line.motion == "articulated"
    )
    for name in moving_designs:
        a = ra.load(name)
        for j in a.joints:
            if j.pivot:
                assert np.count_nonzero(j.axis) == 1
                assert np.linalg.norm(np.cross(np.subtract(j.handle, j.pivot), j.axis)) > 0.001
            for q in np.linspace(0, j.travel, 25):
                t = j.transform(q)
                r = t[:3, :3]
                for moving in a.parts:
                    if moving.link != j.name:
                        continue
                    c = r @ moving.center + t[:3, 3]
                    assert c[2] >= (abs(r) @ moving.half)[2] - 1e-8, name
                    for other in a.parts:
                        if other.link == j.name:
                            continue
                        delta = c - other.center
                        assert np.any(
                            abs(delta) >= abs(r) @ moving.half + other.half - 1e-8
                        ) or np.any(
                            abs(r.T @ delta) >= moving.half + abs(r.T) @ other.half - 1e-8
                        ), (name, q, moving.name, other.name)


def test_rounded_axes_and_schema():
    stem = ra.load("ball_valve")
    turned = ra.assemble("tap", [ra.Place("base", stem, yaw=np.pi / 2)])
    assert any(p.round_axis == "y" for p in turned.parts)
    assert ra.Asset.loads(turned.dumps()) == turned
    doc = json.loads(turned.dumps())
    doc["schema"] = "roboassets/3"
    with pytest.raises(ValueError):
        ra.Asset.loads(json.dumps(doc))
    with pytest.raises(ValueError):
        replace(turned, compound=True)
    with pytest.raises(ValueError):
        replace(turned.parts[0], round_axis="y")
    with pytest.raises(ValueError):
        replace(ra.load("footswitch"), behavior="paired")
    with pytest.raises(ValueError):
        replace(ra.load("footswitch"), behavior="latched")


def test_compound_mass_properties():
    pytest.importorskip("robophysics")
    for name, d in DESIGNS.items():
        if not d.grams:
            continue
        a = ra.load(name, fidelity="L1")
        assert a.fidelity == "L1"
        proxy = next(p for p in a.parts if p.collision)
        if len(proxy.size) == 2:
            assert a.radial is not None and not a.compound
            radius, height = proxy.size
            envelope = np.pi * radius**2 * height
        else:
            assert a.compound
            envelope = np.prod(proxy.size)
        assert ra.Asset.loads(a.dumps()) == a
        pose, solid = body_frame(a)
        assert np.all(solid.inertia > 0)
        assert np.all(pose[:3, 3] >= a.bounds[0]) and np.all(pose[:3, 3] <= a.bounds[1])
        assert 0 < solid.volume <= envelope + 1e-12
    # The crossed blades occupy the central square just once.
    a = ra.load("cross_key", fidelity="L1")
    _, solid = body_frame(a)
    assert solid.volume == pytest.approx(
        ((2 * 49 * 15 - 15**2) * 48 + 58**2 * 8 + (39**2 - 25**2) * 19) * 1e-9
    )


@pytest.mark.parametrize(
    "fixture,key,depth",
    [
        ("mortise_block", "square_dowel", 67),
        ("punch_die", "stepped_punch", 35),
        ("tee_socket", "tee_key", 56),
        ("cruciform_die", "cross_key", 40),
        ("offset_socket", "offset_key", 51),
        ("fork_receiver", "fork_pin", 52),
        ("bridge_jig", "bridge_key", 30),
        ("cuvette_stand", "sample_cuvette", 25),
    ],
)
def test_insertion_and_rejection(fixture, key, depth):
    pytest.importorskip("robophysics")
    base = ra.Place("base", ra.load(fixture))
    a = ra.load(key, fidelity="L1")
    local, _ = body_frame(a)
    for angle, stop in [(0, 0.010), (np.pi / 4, 0.010 + depth / 1000)]:
        p = ra.Place("key", a, (0, 0, (depth + 18) / 1000), angle)
        w = ra.make_world([base, p], dt=0.002)
        state = w.step(steps=150)
        assert state[w.key("key.body", "position")][2] - local[2, 3] == pytest.approx(
            stop, abs=0.0002
        )


@pytest.mark.parametrize("entry", [e for e in ra.search() if e.behavior], ids=lambda e: e.name)
def test_controls(entry):
    pytest.importorskip("robophysics")
    a = ra.load(entry.name, fidelity="L2")
    w = ra.make_world([ra.Place("u", a)], dt=0.002)

    def step(**commands):
        return w.step({w.key("u." + k, "effort"): v for k, v in commands.items()}, steps=160)

    def read(s, alias, key="q"):
        return s[w.key("u." + alias, key)]

    if entry.behavior == "powered":
        assert read(step(), "load", "current") == pytest.approx(0, abs=1e-9)
        active = step(control=5)
        assert read(active, "load", "current") > 0
        assert read(step(control=-5), "load", "current") == pytest.approx(0, abs=1e-9)
    elif entry.behavior == "refrigerator":
        closed = read(step(), "inside", "temperature")
        w.reset()
        opened = step(door=30)
        assert read(opened, "door") > 0
        assert read(opened, "inside", "temperature") > closed
    elif entry.behavior == "spring_press":
        assert read(step(), "stamp") == pytest.approx(0, abs=1e-10)
        assert read(step(stamp=30), "stamp") == pytest.approx(a.joints[0].travel)
        assert read(step(stamp=0), "stamp") == pytest.approx(0, abs=1e-7)
    elif entry.behavior == "latched":
        assert read(step(door=4), "door") == 0
        assert read(step(door=4, release=20), "door") > 0.05
        assert read(step(release=0, door=-20), "door") == 0
        assert read(step(door=4), "door") == 0
    elif entry.behavior == "paired":
        driver, follower = a.joints
        s = step(**{driver.name: 1.0})
        fraction = read(s, driver.name) / driver.travel
        assert fraction > 0
        assert read(s, follower.name) == pytest.approx(fraction * follower.travel)
    else:
        drive = a.joints[0].name
        alias, field = ("load", "current") if entry.behavior == "signal" else ("flow", "flow")
        before = step()
        assert read(before, alias, field) == 0
        on = step(**{drive: 30})
        assert read(on, alias, field) > 0
        if alias == "flow":
            assert read(on, "basin", "volume") > 0
            assert sum(read(on, k, "volume") for k in ("basin", "supply")) == pytest.approx(0.015)
        if entry.behavior != "water":
            assert read(step(**{drive: 0}), alias, field) == 0
    w.reset()
    assert all(read(w.observe(), j.name) == 0 for j in a.joints)


def test_pair_transmission_under_load():
    pytest.importorskip("robophysics")
    places = [
        ra.Place("other", ra.load("footswitch"), (1, 1, 0)),
        ra.Place("gripper", ra.load("parallel_gripper", fidelity="L2")),
        ra.Place("pin", ra.load("square_dowel", fidelity="L1"), (0, 0, 0.038)),
    ]
    w = ra.make_world(places, dt=0.002)
    state = w.step({w.key("gripper.left", "effort"): 5}, steps=160)
    for jaw in ("left", "right"):
        # 90 mm clear aperture closes on a 24 mm dowel.
        assert state[w.key("gripper." + jaw, "q")] == pytest.approx(0.033, abs=0.0001)
