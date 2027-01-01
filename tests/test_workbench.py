"""Motion, clearances and released downloads for individual originals."""

import csv
import json
from hashlib import sha256
from importlib.metadata import version
from inspect import getmodule
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.workbench import DESIGNS, INDEX, volumes

ROOT = Path(__file__).resolve().parents[1]


def test_volume_boundaries(monkeypatch):
    import roboassets.workbench as bench

    # Exercise a rollover without checking artificial IDs into the catalog.
    rows = tuple(range(151))
    monkeypatch.setattr(bench, "ORIGINALS", rows)
    assert bench.volumes() == {
        "workbench": rows[:75],
        "workbench02": rows[75:150],
        "workbench03": rows[150:],
    }


def test_pack_members_and_provenance():
    with (ROOT / "docs/workbench.csv").open() as stream:
        records = list(csv.DictReader(stream))
    ledger = {entry["id"]: entry for entry in records}
    assert len(ledger) == len(records) == len(DESIGNS)
    assert [d.name for pack in volumes().values() for d in pack] == list(DESIGNS)
    assert len(set(DESIGNS.values())) == len(ledger)
    for volume, designs in volumes().items():
        with ZipFile(ROOT / f"docs/{volume}-{version('roboassets')}.zip") as archive:
            index = json.loads(archive.read("index.json"))
            assert index.get("volume", "workbench") == volume
            rows = index["models"]
            assert [row["name"] for row in rows] == [d.name for d in designs]
            assert archive.read("README.txt").decode().splitlines()[3:] == [
                d.notes for d in designs
            ]
            for row in rows:
                name = row["name"]
                assert ra.quality(name).origin.kind == "created"
                assert ra.catalog_status(name) == "active"
                model = ra.load(name)
                assert model.name == name
                actions = row["interactions"]
                assert actions == list(INDEX[name].interactions)
                assert set(actions) == set(ledger[name]["actions"].split())
                assert {a for site in model.sites for a in site.actions} <= set(actions), name
                if row["behavior"]:
                    assert ra.load(name, fidelity="L2").behavior == row["behavior"]
                else:
                    with pytest.raises(ValueError, match="No functional behavior"):
                        ra.load(name, fidelity="L2")
                stem = row["family"] + "/" + name
                assert ra.ggg.loads(archive.read(stem + ".ggg")) == model
                assert archive.read("previews/" + name + ".webp")[8:12] == b"WEBP"
                glb = archive.read(stem + ".glb")
                for kind, path in (
                    ("glb", stem + ".glb"),
                    ("ggg", stem + ".ggg"),
                    ("preview", "previews/" + name + ".webp"),
                ):
                    assert sha256(archive.read(path)).hexdigest() == ledger[name][kind + "_sha256"]
                assert glb[:4] == b"glTF"
                scene = json.loads(glb[20 : 20 + int.from_bytes(glb[12:16], "little")])
                nodes = {node["name"] for node in scene["nodes"]}
                assert {p.name for p in model.parts if p.visible} <= nodes
                # A forgotten registration leaves convincing but incorrect proxy shapes.
                drawing = INDEX[name]
                assert getattr(getmodule(drawing.build), "shells", None) is drawing.shells, name
                if drawing.shells:
                    meshes = {n["name"]: n["mesh"] for n in scene["nodes"] if "mesh" in n}
                    for key, (verts, faces, _, _) in drawing.shells(model).items():
                        (primitive,) = scene["meshes"][meshes[key]]["primitives"]
                        accessors = scene["accessors"]
                        assert accessors[primitive["indices"]]["count"] == 3 * len(faces), (
                            name,
                            key,
                        )
                        positions = accessors[primitive["attributes"]["POSITION"]]
                        np.testing.assert_allclose(
                            [positions["min"], positions["max"]],
                            [verts.min(0), verts.max(0)],
                            atol=1e-7,
                            err_msg=f"{name}.{key}",
                        )
                assert len(model.joints) == len(row["joints"])
                for joint in row["joints"]:
                    assert set(joint["members"]) == {
                        p.name for p in model.parts if p.link == joint["name"] and p.visible
                    }
                np.testing.assert_allclose(
                    np.ptp(model.bounds, axis=0) * 1000, row["size"], atol=0.051
                )


def test_paddle_contact_and_release():
    pytest.importorskip("robophysics")
    m = ra.load("kestrel_twin_paddle_key")
    parts = {p.name: p for p in m.parts}
    w = ra.make_world([ra.Place("key", m)], dt=0.002)
    for j, other in (m.joints, m.joints[::-1]):
        tip = parts[j.name + "_tip"]
        contact = parts[j.name + "_contact"]
        gap = abs(tip.center[0] - contact.center[0]) - tip.half[0] - contact.half[0]
        assert gap == pytest.approx(0.00075)
        # Track the outer tip and innermost paddle corner over the full stroke.
        a = np.linspace(0, j.travel, 101)
        closure = (tip.center[1] - j.pivot[1]) * np.sin(a) + (
            abs(tip.center[0] - j.pivot[0]) + tip.half[0]
        ) * (np.cos(a) - 1)
        assert max(closure) <= gap
        assert gap - closure[-1] < 0.00001
        pad = parts[j.name + "_pad"]
        assert (
            min(
                abs(j.pivot[0])
                - pad.half[0] * np.cos(a)
                - (j.pivot[1] - pad.center[1] + pad.half[1]) * np.sin(a)
            )
            > 0.002
        )
        q = w.key("key." + j.name, "q")
        effort = w.key("key." + j.name, "effort")
        state = w.step({effort: 0.03}, steps=125)
        assert state[q] == pytest.approx(j.travel)
        assert state[w.key("key." + other.name, "q")] == 0
        assert w.step({effort: 0}, steps=50)[q] == 0


def test_light_clears_switch_and_yoke():
    model = ra.load("oriole_darkroom_safelight")
    tilt, control = model.joints
    parts = {p.name: p for p in model.parts}
    a = np.linspace(0, tilt.travel, 151)
    top = max(p.center[2] + p.half[2] for p in model.parts if p.link == control.name)
    fork = parts["right_fork"]
    for p in model.parts:
        if p.link != tilt.name:
            continue
        assert abs(p.center[0]) + p.half[0] < fork.center[0] - fork.half[0]
        z = (
            tilt.pivot[2]
            + (p.center[2] - p.half[2] - tilt.pivot[2]) * np.cos(a)
            - (p.center[1] + p.half[1] - tilt.pivot[1]) * np.sin(a)
        )
        assert min(z) > top


def test_cairn_leaves_clear_center_bridge_and_partition():
    model = ra.load("cairn_split_lid_tool_chest")
    parts = {p.name: p for p in model.parts}
    for joint in model.joints:
        a = np.linspace(0, joint.travel, 201)
        for p in model.parts:
            if p.link != joint.name:
                continue
            toward_center = abs(joint.pivot[1]) - abs(p.center[1])
            height = p.center[2] - joint.pivot[2]
            # Conservative projected corners through simultaneous full opening.
            y = abs(joint.pivot[1]) - toward_center * np.cos(a) + height * np.sin(a)
            z = joint.pivot[2] + toward_center * np.sin(a) + height * np.cos(a)
            dy = p.half[1] * abs(np.cos(a)) + p.half[2] * np.sin(a)
            dz = p.half[1] * np.sin(a) + p.half[2] * abs(np.cos(a))
            assert min(y - dy) > parts["spine"].half[1]
            assert np.all((y - dy > 0.014) | (z + dz < 0.204))
            if "knuckle" not in p.name:
                assert min(z - dz) > 0.126


def test_clock_keys_press_and_return_without_touching_each_other():
    pytest.importorskip("robophysics")
    model = ra.load("tandem_chess_clock")
    w = ra.make_world([ra.Place("game", model)], dt=0.001)
    for j in model.joints:
        q = w.key("game." + j.name, "q")
        effort = w.key("game." + j.name, "effort")
        assert w.step({effort: 3}, steps=100)[q] == pytest.approx(j.travel)
        assert w.step({effort: 0}, steps=300)[q] == pytest.approx(0, abs=0.00005)
    left, right, pause = model.joints
    assert abs(left.handle[0] - pause.handle[0]) > 0.041
    assert abs(right.handle[0] - pause.handle[0]) > 0.041


def test_ticket_channel_clearance_and_feed_overlap():
    model = ra.load("ferry_queue_dispenser")
    parts = {p.name: p for p in model.parts}
    ticket = model.joints[0]
    for p in model.parts:
        if p.link != ticket.name:
            continue
        assert abs(p.center[0]) + p.half[0] < 0.0315
        assert 0.118 < p.center[2] - p.half[2]
        assert p.center[2] + p.half[2] < 0.122
    strip = parts["paper"]
    assert strip.center[1] + strip.half[1] - ticket.travel > -0.097
    assert parts["stub"].center[1] + parts["stub"].half[1] < -0.097


def test_sora_swivel_uncovers_well_and_clears_rim():
    model = ra.load("sora_swivel_salt_cellar")
    (lid,) = model.joints
    parts = {p.name: p for p in model.parts}
    rim = parts["crock"]
    a = np.linspace(0, lid.travel, 181)
    distance = 2 * lid.pivot[1] * np.sin(a / 2)
    assert min(np.diff(distance)) > 0
    assert distance[-1] - parts["lid"].half[0] > 0.047
    for p in model.parts:
        if p.link == "lid":
            assert p.center[2] - p.half[2] > rim.center[2] + rim.half[2]
            if p.name.startswith("lid_contact"):
                assert np.hypot(*(np.abs(p.center[:2]) + p.half[:2])) <= 0.0595001


def test_arden_gearing_and_nip_clearance():
    pytest.importorskip("robophysics")
    model = ra.load("arden_countertop_pasta_roller", fidelity="L2")
    assert model.behavior == "paired"
    driver, follower = model.joints
    assert driver.travel == follower.travel == 2 * np.pi
    assert driver.axis == tuple(-v for v in follower.axis)
    # Every strip stays inside its drum through the complete rotation.
    for j in model.joints:
        for p in model.parts:
            if p.link != j.name or not p.collision:
                continue
            radius = np.linalg.norm(np.abs(np.subtract(p.center[1:], j.pivot[1:])) + p.half[1:])
            if "_contact_" in p.name:
                assert abs(j.pivot[1]) - radius >= 0.00099999
            else:
                assert p.center[0] - p.half[0] > 0.114
                assert j.pivot[2] > radius
    w = ra.make_world([ra.Place("roller", model)], dt=0.001)
    for torque in (0.24, 0.24, -0.4):
        state = w.step({w.key("roller.crank", "effort"): torque}, steps=70)
        q = state[w.key("roller.crank", "q")]
        assert 0 < q < driver.travel
        assert q == pytest.approx(state[w.key("roller.idler", "q")])


def test_finch_bow_passes_between_ribs():
    model = ra.load("finch_wire_egg_slicer")
    (bow,) = model.joints
    parts = {p.name: p for p in model.parts}
    a = np.linspace(0, bow.travel, 201)
    # Rotation about X preserves wire spacing. Check each physical wire.
    for i in range(9):
        wire = parts[f"wire_{i}"]
        for j in (i, i + 1):
            rib = parts[f"nest_{j}_2"]
            assert abs(wire.center[0] - rib.center[0]) - wire.half[0] - rib.half[0] > 0.0006
    for p in model.parts:
        if p.link != "bow" or not p.collision:
            continue
        y, z = np.subtract(p.center[1:], bow.pivot[1:])
        bottom = (
            bow.pivot[2] - (y + p.half[1]) * np.sin(a) + z * np.cos(a) - p.half[2] * abs(np.cos(a))
        )
        assert min(bottom) >= 0.008 - 1.0e-10
        if p.name in ("crossbar", "paddle"):
            nearest = (
                bow.pivot[1] + y * np.cos(a) + p.half[1] * abs(np.cos(a)) + p.half[2] * np.sin(a)
            )
            assert np.all((nearest < -0.0215) | (bottom > 0.029))


def test_pipit_stroke_return_and_tray():
    pytest.importorskip("robophysics")
    model = ra.load("pipit_cherry_pitter")
    punch, tray = model.joints
    parts = {p.name: p for p in model.parts}
    pin = parts["pin"]
    tip = pin.center[2] - pin.half[2] - punch.travel
    assert max(p.center[2] + p.half[2] for p in model.parts if p.link == tray.name) < tip < 0.057
    assert pin.half[0] < 0.007
    assert parts["button"].center[2] - parts["button"].half[2] - punch.travel > 0.169
    assert parts["tray_end"].center[1] - tray.travel < -0.019
    w = ra.make_world([ra.Place("press", model)], dt=0.001)
    key = w.key("press.punch", "q")
    force = w.key("press.punch", "effort")
    assert w.step({force: 14}, steps=160)[key] == pytest.approx(punch.travel)
    assert w.step({force: 0}, steps=300)[key] == pytest.approx(0, abs=1.0e-5)


def test_rill_table_clears_buttons_and_supports_a_full_turn():
    pytest.importorskip("robophysics")
    m = ra.load("rill_photo_turntable")
    p = {part.name: part for part in m.parts}
    platter, *keys = m.joints
    assert platter.travel == 2 * np.pi
    assert len(keys) == 5
    assert p["rim"].center[2] - p["rim"].half[2] > 0.0335
    world = ra.make_world([ra.Place("stage", m)], dt=0.001)
    for j in keys:
        key = p[j.name + "_key"]
        assert key.center[1] + key.half[1] < platter.pivot[1] - p["rim"].size[0]
        assert key.center[2] - key.half[2] - j.travel > 0.0335
        position = world.key("stage." + j.name, "q")
        effort = world.key("stage." + j.name, "effort")
        assert world.step({effort: 1.5}, steps=100)[position] == pytest.approx(j.travel)
        assert world.step({effort: 0}, steps=100)[position] == 0


def test_meridian_needle_clearance_and_button_return():
    pytest.importorskip("robophysics")
    m = ra.load("meridian_cell_tester")
    sample, test, needle = m.joints
    parts = {p.name: p for p in m.parts}
    tip = parts["tip"]
    assert needle.travel == np.pi
    # All 31 tick centers lie on the same arc, in the reading direction.
    for i, a in enumerate(np.linspace(0, needle.travel, 31)):
        dot = parts[f"tick_{i}"]
        expected = np.array(needle.pivot)[[0, 2]] + 0.051 * np.array([-np.cos(a), np.sin(a)])
        np.testing.assert_allclose(np.array(dot.center)[[0, 2]], expected, atol=1e-12)
        assert tip.center[1] + tip.half[1] < dot.center[1] - dot.half[1]
    slider = parts["slider"]
    assert (
        slider.center[0] + sample.travel + slider.half[0]
        < parts["socket"].center[0] - parts["socket"].half[0]
    )
    button = parts["switch"]
    assert button.center[2] - button.half[2] - test.travel > 0.0295
    world = ra.make_world([ra.Place("meter", m)], dt=0.001)
    q = world.key("meter.test", "q")
    effort = world.key("meter.test", "effort")
    assert world.step({effort: 3}, steps=100)[q] == pytest.approx(test.travel)
    assert world.step({effort: 0}, steps=100)[q] == 0


def test_wren_track_and_moving_clearances():
    m = ra.load("wren_rail_paper_trimmer")
    fence, clamp, carriage = m.joints
    p = {part.name: part for part in m.parts}

    # Clamp rotates around X so its lateral clearance cannot change.
    def span(link):
        items = [part for part in m.parts if part.link == link]
        return (
            min(v.center[0] - v.half[0] for v in items),
            max(v.center[0] + v.half[0] for v in items),
        )

    assert span(fence.name)[1] + fence.travel < span(clamp.name)[0]
    assert span(clamp.name)[1] < span(carriage.name)[0]
    for part in m.parts:
        if part.link == clamp.name:
            a = np.linspace(0, clamp.travel, 201)
            low = (
                clamp.pivot[2]
                + (part.center[2] - part.half[2] - clamp.pivot[2]) * np.cos(a)
                + (clamp.pivot[1] - part.center[1] - part.half[1]) * np.sin(a)
            )
            assert min(low) > 0.02212
        if part.link != carriage.name:
            continue
        assert part.center[1] - part.half[1] > -0.176
        assert part.center[1] + part.half[1] + carriage.travel < 0.176
        for rod in [p["rod_0"], p["rod_1"]]:
            assert any(
                abs(part.center[k] - rod.center[k]) > part.half[k] + rod.half[k] for k in (0, 2)
            )
    assert abs(p["blade"].center[0] - 0.094) + p["blade"].half[0] < 0.0015
    assert p["blade"].center[2] - p["blade"].half[2] > 0.0164


def test_linden_page_stops_fold_clear_of_the_shelf():
    m = ra.load("linden_reading_stand")
    tilt, left, right = m.joints
    assert np.array_equal(left.axis, np.negative(right.axis))
    for j in m.joints:
        a = np.linspace(0, j.travel, 181)
        for p in m.parts:
            if p.link != j.name:
                continue
            height = p.center[2] - p.half[2] - j.pivot[2]
            if j == tilt:
                side = p.center[1] + p.half[1] - j.pivot[1]
                assert abs(p.center[0]) + p.half[0] < 0.152
            else:
                side = p.half[0]
                assert p.center[1] + p.half[1] < -0.052
            assert min(j.pivot[2] + height * np.cos(a) - side * np.sin(a)) > 0.032


def test_rook_rollers_keep_the_sleeve_clear_through_the_feed():
    m = ra.load("rook_badge_laminator")
    feed, lower, upper, *keys = m.joints
    np.testing.assert_allclose(lower.axis, np.negative(upper.axis))
    radius = feed.travel / lower.travel
    assert upper.travel == lower.travel
    assert lower.pivot[2] - radius > 0.0046
    assert upper.pivot[2] + radius < 0.0355
    for p in m.parts:
        if p.link == "feed":
            assert p.center[2] - p.half[2] > lower.pivot[2] + radius
            assert p.center[2] + p.half[2] + 0.00012 < upper.pivot[2] - radius
            assert abs(p.center[0]) + p.half[0] < 0.045
            assert p.center[1] - p.half[1] + feed.travel >= -1e-12
            assert p.center[1] + p.half[1] <= 1e-12
        if p.collision and p.link in ("lower", "upper"):
            j = lower if p.link == "lower" else upper
            assert (
                np.linalg.norm(abs(np.subtract(p.center[1:], j.pivot[1:])) + p.half[1:])
                <= radius + 1e-10
            )
    assert len(keys) == 3 and all(k.spring for k in keys)


def test_porter_catch_blocks_the_closed_door_and_releases_under_load():
    pytest.importorskip("robophysics")
    m = ra.load("porter_key_cabinet", fidelity="L2")
    door, release = m.joints[:2]
    p = {part.name: part for part in m.parts}
    catch_left = p["catch"].center[0] - p["catch"].half[0]
    assert catch_left < p["front"].center[0] + p["front"].half[0]
    # The farthest corner must clear the retracted catch, including over-travel past 90 degrees.
    for part in m.parts:
        if part.link == "door":
            reach = np.linalg.norm(
                abs(np.subtract(part.center[:2], door.pivot[:2])) + part.half[:2]
            )
            assert door.pivot[0] + reach < catch_left + release.travel
    w = ra.make_world([ra.Place("keys", m)], dt=0.001)
    torque = w.key("keys.door", "effort")
    force = w.key("keys.release", "effort")
    q = w.key("keys.door", "q")
    for t, f, angle in [(4, 0, 0), (4, 20, door.travel), (-9, 20, 0), (-9, 0, 0), (4, 0, 0)]:
        assert w.step({torque: t, force: f}, steps=350)[q] == pytest.approx(angle)


def test_gull_readings_and_bail():
    pytest.importorskip("robophysics")
    from roboassets.originals.gull import bend

    m = ra.load("gull_hanging_scale")
    assert m.bounds[0, 2] == pytest.approx(0)
    for p in m.parts:
        if p.name in ("bail", "crook"):
            v, f, n = bend(p.size, 1 if p.name == "bail" else -1)
            np.testing.assert_allclose(np.ptp(v, axis=0), p.size)
            a, b, c = v[f].transpose(1, 0, 2)
            normals = np.cross(b - a, c - a)
            assert np.all(np.sum(normals * n[f[:, 0]], axis=1) > 0)
    w = ra.make_world([ra.Place("gull", m, (0, 0, 0.2))], dt=0.001)
    for kg in (0, 1, 2.5, 5, 0):
        s = w.step({w.key("gull.hook", "effort"): 9.81 * kg}, steps=350)
        assert s[w.key("gull.hook", "q")] == pytest.approx(m.joints[0].travel * kg / 5, abs=1e-8)


def test_relay_shutters_fit_inside_their_pockets():
    m = ra.load("relay_parcel_hatch")
    for j in m.joints:
        if j.name not in ("front", "rear"):
            assert j.spring
            continue
        for part in m.parts:
            if part.link != j.name:
                continue
            assert abs(part.center[0] + 0.022) + part.half[0] < 0.19
            assert abs(part.center[1]) - part.half[1] > 0.1265
            assert abs(part.center[1]) + part.half[1] < 0.151
            assert part.center[2] - part.half[2] >= 0.038 - 1e-10
            assert part.center[2] + part.half[2] + j.travel < 0.567


def test_strait_independent_throttle_quadrants():
    m = ra.load("strait_twin_throttle")
    for j, sign in zip(m.joints[:2], [-1, 1], strict=True):
        for p in m.parts:
            if p.link != j.name:
                continue
            # The drums are confined to separate channels. Both grips clear
            # the center crown radially, including asynchronous strokes.
            x = sign * p.center[0] - p.half[0]
            assert x >= 0.0049
            if x < 0.0185 or x + 2 * p.half[0] > 0.06:
                assert p.center[2] - p.half[2] - j.pivot[2] > 0.052
        assert j.transform(j.travel)[1, 2] == pytest.approx(np.sin(np.pi / 3))


def test_bower_carrier_and_focus_limits():
    m = ra.load("bower_inspection_scope")
    focus, scan = m.joints[:2]
    p = {a.name: a for a in m.parts}
    for i in range(3):
        assert p[f"target_{i}"].center[0] + i * scan.travel / 2 == pytest.approx(0)
    lowest = min(a.center[2] - a.half[2] for a in m.parts if a.link == "focus") - focus.travel
    for a in m.parts:
        if a.link == "scan":
            assert a.half[2] + a.center[2] < lowest
            assert abs(a.center[1] + 0.025) + a.half[1] < 0.0245


def test_bramble_pocket_isolates_the_hopper_during_discharge():
    m = ra.load("bramble_coffee_doser")
    p = {part.name: part for part in m.parts}

    def opening(front, back):
        a, b = p[front], p[back]
        return np.array([a.center[1] + a.half[1], b.center[1] - b.half[1]])

    fill = opening("in_front", "in_back")
    discharge = opening("out_front", "out_back")
    pocket = opening("scoop", "shutter")
    travel = m.joints[0].travel
    np.testing.assert_allclose(pocket, fill)
    np.testing.assert_allclose(pocket - travel, discharge)
    assert fill[0] - discharge[1] > pocket[1] - pocket[0]
    assert p["shutter"].center[1] + p["shutter"].half[1] - travel > fill[1]
    assert p["scoop"].center[1] - p["scoop"].half[1] < discharge[0]
    for name in ("scoop", "shutter", "port_rail", "star_rail"):
        moving = p[name]
        assert moving.center[2] - moving.half[2] > 0.171
        assert moving.center[2] + moving.half[2] < 0.197
        assert abs(moving.center[0]) + moving.half[0] < 0.0295


def test_kite_pointer_targets_and_stroke():
    m = ra.load("kite_response_console")
    p = {part.name: part for part in m.parts}
    pointer = m.joints[0]
    for i, j in enumerate(m.joints[1:4], 1):
        dot = p[j.name + "_target"]
        tip = pointer.transform(pointer.travel * i / 3) @ np.array([*pointer.handle, 1])
        np.testing.assert_allclose(tip[:2] / 0.035, np.array(dot.center[:2]) / 0.0494, atol=1e-10)
        cap = p[j.name + "_cap"]
        well = p[j.name + "_well"]
        assert cap.center[2] - cap.half[2] - j.travel > well.center[2] + well.half[2]


def test_gale_hemispheres_and_rotor_clearance():
    from roboassets.originals.gale import shells

    m = ra.load("gale_cup_anemometer")
    cups = shells(m)
    assert len(cups) == 4
    p = {part.name: part for part in m.parts}
    for name, (v, f, n, _) in cups.items():
        np.testing.assert_allclose(np.ptp(v, axis=0), p[name].size)
        a, b, c = v[f].transpose(1, 0, 2)
        assert np.min(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1)) > 0
        center = np.subtract(p[name].center, m.joints[0].pivot)
        assert np.min(np.linalg.norm(v[:, :2] + center[:2], axis=1)) > 0.073
        assert np.min(v[:, 2]) + p[name].center[2] > p["console"].center[2] + p["console"].half[2]


def test_tern_pressure_bar_stays_above_the_strip():
    m = ra.load("tern_impulse_sealer")
    p = {v.name: v for v in m.parts}
    j = m.joints[0]
    bar = p["bar"]
    strip = p["ribbon"]
    assert np.all(bar.half[:2] > strip.half[:2])
    np.testing.assert_allclose(bar.center[:2], strip.center[:2])
    for angle in np.linspace(0, j.travel, 65):
        t = j.transform(angle)
        bottom = t[2] @ np.array([*bar.center, 1]) - abs(t[2, :3]) @ bar.half
        assert bottom >= strip.center[2] + strip.half[2] + 0.000099


def test_vesper_captive_basket_and_plunger():
    m = ra.load("vesper_coffee_press")
    p = {part.name: part for part in m.parts}
    press, basket = m.joints
    for i in range(2):
        rail, tab = p[f"guideway_{i}"], p[f"tongue_{i}"]
        assert abs(tab.center[0] - rail.center[0]) + tab.half[0] < rail.half[0]
        assert tab.center[1] + tab.half[1] - basket.travel > rail.center[1] - rail.half[1] + 0.027
        assert tab.center[2] - tab.half[2] > rail.center[2] + rail.half[2]
    assert p["bridge"].center[2] - p["bridge"].half[2] - press.travel > 0.278
    assert p["guide"].center[2] - p["guide"].half[2] < 0.25
    assert p["guide"].center[2] + p["guide"].half[2] - press.travel > 0.262
    assert p["palm"].center[2] - p["palm"].half[2] - press.travel > 0.278
    assert p["seal"].center[2] - p["seal"].half[2] - press.travel > 0.165
    for part in m.parts:
        if part.name.startswith(("north_", "east_")):
            closest = np.maximum(
                abs(np.subtract(part.center[:2], p["seal"].center[:2])) - part.half[:2], 0
            )
            assert np.linalg.norm(closest) > p["seal"].size[0]


def test_pinion_needle_and_plate_share_the_quadrant():
    m = ra.load("pinion_angle_plate")
    p = {part.name: part for part in m.parts}
    j = m.joints[0]
    for i in range(19):
        t = j.transform(i * j.travel / 18)
        center = t @ np.array([*p["pointer"].center, 1])
        radial = center[[0, 2]] - np.array(j.pivot)[[0, 2]]
        tick = np.subtract(p[f"grad_{i}"].center, j.pivot)[[0, 2]]
        np.testing.assert_allclose(radial * 2.5, tick, atol=1e-10)
        table = p["table"]
        low = t[2] @ np.array([*table.center, 1]) - abs(t[2, :3]) @ table.half
        assert low > 0.0427


def test_mallow_access_window_and_positions():
    from roboassets.originals.mallow import shells

    m = ra.load("mallow_pet_feeder")
    p = {v.name: v for v in m.parts}
    v, f, n, _ = shells(m)["cover"]
    a, b, c = v[f].transpose(1, 0, 2)
    assert np.min(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1)) > 0
    assert np.min(np.linalg.norm(v[:, :2] + (0, 0.081), axis=1)) == pytest.approx(0.0525)
    tray = m.joints[0]
    for i in range(3):
        bowl = p[f"bowl_{i}"]
        target = tray.transform(i * tray.travel / 3) @ np.array([*bowl.center, 1])
        np.testing.assert_allclose(target[:2], (0, -0.081), atol=1e-9)
        assert bowl.center[2] + bowl.half[2] < 0.071


def test_brook_return_and_water_transfer():
    pytest.importorskip("robophysics")
    m = ra.load("brook_paw_fountain", fidelity="L2")
    w = ra.make_world([ra.Place("brook", m)], dt=0.001)
    for effort in (0, 25, 0):
        s = w.step({w.key("brook.valve", "effort"): effort}, steps=300)
        assert (s[w.key("brook.flow", "flow")] > 0) == (effort > 0)
        assert s[w.key("brook.valve", "q")] == pytest.approx(0.01 if effort else 0)
        assert sum(
            s[w.key("brook." + tank, "volume")] for tank in ["supply", "basin"]
        ) == pytest.approx(0.015)
    assert s[w.key("brook.basin", "volume")] == pytest.approx(0.000021, abs=0.000001)


def test_gable_opening_and_mount_clearance():
    from roboassets.originals.gable import shells

    m = ra.load("gable_roadside_mailbox")
    for v, f, n, _ in shells(m).values():
        a, b, c = v[f].transpose(1, 0, 2)
        assert np.all(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1) > 0)
    door, flag = m.joints
    for q in np.linspace(0, door.travel, 81):
        t = door.transform(q)
        for part in m.parts:
            if part.link == "door":
                assert t[2] @ np.array([*part.center, 1]) - abs(t[2, :3]) @ part.half > 0.008
            elif part.link == "flag":
                assert part.center[0] - part.half[0] > 0.104
    assert (flag.transform(flag.travel) @ np.array([*flag.handle, 1]))[2] > 0.3


def test_cove_shield_clears_optics():
    m = ra.load("cove_entry_intercom")
    p = {part.name: part for part in m.parts}
    cover = p["shield"]
    for name in ("ring", "lens", "pupil", "coat", "bezel"):
        lens = p[name]
        assert cover.center[1] + cover.half[1] < lens.center[1] - lens.half[1]
        assert cover.center[0] - cover.half[0] > lens.center[0] + lens.half[0]
        assert cover.center[0] - m.joints[0].travel == pytest.approx(lens.center[0])
        assert cover.half[0] > lens.half[0]


def test_aspen_arms_never_share_height():
    m = ra.load("aspen_towel_warmer")
    low = 0.125
    for j in m.joints[:3]:
        parts = [p for p in m.parts if p.link == j.name]
        assert min(p.center[2] - p.half[2] for p in parts) > low
        low = max(p.center[2] + p.half[2] for p in parts)
        for angle in np.linspace(0, j.travel, 37):
            t = j.transform(angle)
            for p in parts:
                assert t[1] @ np.array([*p.center, 1]) + abs(t[1, :3]) @ p.half < 0.009


def test_mica_basket_clears_liners_but_requires_open_lid():
    m = ra.load("mica_jewelry_cleaner")
    lid, lift = m.joints[:2]
    basket = [p for p in m.parts if p.link == "basket"]
    for p in basket:
        assert abs(p.center[0]) + p.half[0] < 0.0985
        assert abs(p.center[1]) + p.half[1] < 0.0535
        assert p.center[2] - p.half[2] > 0.042
    top = max(p.center[2] + p.half[2] for p in basket)
    t = lid.transform(lid.travel)
    for p in m.parts:
        if p.link == "lid":
            assert t[1] @ np.array([*p.center, 1]) - abs(t[1, :3]) @ p.half > 0.05
            assert top < p.center[2] - p.half[2] < top + lift.travel


def test_badger_tufts_clear_bridges_and_extended_tray():
    from roboassets.originals.badger import shells

    m = ra.load("badger_boot_cleaner")
    p = {part.name: part for part in m.parts}
    v, f, n, _ = shells(m)["tufts"]
    a, b, c = v[f].transpose(1, 0, 2)
    assert np.min(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1)) > 0
    radius = np.max(np.linalg.norm(v[:, 1:], axis=1))
    assert np.isclose(radius, p["tufts"].half[2])
    assert np.isclose(v[:, 2].max(), radius)
    assert abs(v[:, 0]).max() < 0.083
    for i in range(2):
        bridge = p[f"bridge_{i}"]
        assert abs(bridge.center[1]) - bridge.half[1] > radius
        edge = p[f"rim_{i}"]
        assert edge.center[2] + edge.half[2] < p["tufts"].center[2] - radius
    assert p["pan"].half[1] + p["bed"].half[1] > m.joints[0].travel + 0.06


def test_rowan_table_and_rack_clear_floor_and_each_other():
    m = ra.load("rowan_ironing_station")
    for j in m.joints:
        for a in np.linspace(0, j.travel, 51):
            t = j.transform(a)
            for p in m.parts:
                if p.link != j.name:
                    continue
                lo = t[2] @ np.array([*p.center, 1]) - abs(t[2, :3]) @ p.half
                assert lo > 0.029
                if j.name == "board":
                    assert abs(p.center[0]) + p.half[0] < 0.19
                else:
                    assert p.center[0] - p.half[0] > 0.25


def test_plover_rotating_arms_pass_between_comb_and_clear_both_posts():
    m = ra.load("plover_turnstile")
    fixed = {p.name: p for p in m.parts if p.link == "fixed"}
    throat = min(abs(fixed[name].center[0]) - fixed[name].half[0] for name in ("post", "console"))
    for p in m.parts:
        if p.link != "rotor":
            continue
        radius = np.linalg.norm(np.abs(p.center[:2]) + p.half[:2])
        assert radius + 0.03 < throat
        for name, bar in fixed.items():
            if name.startswith(("tip_", "comb_", "seat_")):
                if radius >= abs(bar.center[0]) - bar.half[0]:
                    assert abs(p.center[2] - bar.center[2]) > p.half[2] + bar.half[2] + 0.078


def test_puff_plunger_and_palm_clear_bore_and_seal():
    m = ra.load("puff_pressure_trainer")
    p = {part.name: part for part in m.parts}
    piston = p["plunger"]
    travel = m.joints[0].travel
    assert np.isclose(travel, 0.107)
    assert p["outlet"].center[2] + 0.006 < piston.center[2] - piston.half[2] - travel
    assert np.isclose(min(r for r, z in p["cylinder"].profile), 0.016)
    assert 0 < 0.016 - piston.size[0] < 0.0003
    assert piston.center[2] - piston.half[2] - travel > p["foot"].center[2] + p["foot"].half[2]
    assert (
        p["boss"].center[2] - p["boss"].half[2] - travel > p["gland"].center[2] + p["gland"].half[2]
    )
    for i in range(4):
        guide = p["guide_" + str(i)]
        assert np.any(
            np.abs(np.subtract(piston.center[:2], guide.center[:2]))
            > guide.half[:2] + piston.size[0]
        )


def test_lyra_pointer_and_lens_track_all_four_indices_without_scuffing():
    m = ra.load("lyra_slide_viewer")
    p = {part.name: part for part in m.parts}
    for i in range(4):
        slide = m.joints[0].travel * i / 3
        assert np.isclose(p["lens"].center[0] + slide, p[f"index_{i}"].center[0])
        assert np.isclose(p["tip"].center[0] + slide, p[f"division_{16 * i}"].center[0])
    assert min(a.center[2] - a.half[2] for a in m.parts if a.link == "carriage") > 0.0543
    assert (
        p["truck"].center[0] + m.joints[0].travel + p["truck"].half[0]
        < p["seat_1"].center[0] - p["seat_1"].half[0]
    )


def test_morrow_frames_align_with_all_printed_tiles_and_stay_on_separate_tracks():
    m = ra.load("morrow_wall_calendar")
    p = {part.name: part for part in m.parts}
    bottom = np.inf
    for j, count in zip(m.joints, (12, 31, 7), strict=True):
        moving = [part for part in m.parts if part.link == j.name]
        assert max(part.center[2] + part.half[2] for part in moving) < bottom
        bottom = min(part.center[2] - part.half[2] for part in moving)
        for i, q in enumerate(np.linspace(0, j.travel, count)):
            tile = p[f"{j.name}_tile_{i}"]
            tab = p[j.name + "_tab"]
            assert np.isclose(tile.center[0], tab.center[0] + q)
            assert all(
                part.center[1] + part.half[1] < tile.center[1] - tile.half[1] for part in moving
            )


def test_cinder_entire_vertical_sweep_clears_gantry_and_shelf():
    m = ra.load("cinder_bell_kiln")
    travel = m.joints[0].travel
    for part in m.parts:
        if part.link != "hood" or not part.collision:
            continue
        for wall in m.parts:
            if wall.link != "fixed" or not wall.collision:
                continue
            delta = np.subtract(part.center, wall.center) + [0, 0, travel / 2]
            assert np.any(abs(delta) >= part.half + wall.half + [0, 0, travel / 2]), (
                part.name,
                wall.name,
            )


def test_ibis_gravity_crossings_align_with_gate():
    m = ra.load("ibis_gate_timer")
    p = {part.name: part for part in m.parts}
    j = m.joints[0]
    center = (j.transform(j.travel / 2) @ [*p["bob"].center, 1])[:3]
    assert np.allclose(center, [0, 0, p["pulse"].center[2]])
    assert center[2] - p["bob"].half[2] > p["deck"].center[2] + p["deck"].half[2]
    for part in m.parts:
        if part.link == "swing":
            assert abs(part.center[1]) + part.half[1] < 0.041
    w = ra.make_world([ra.Place("timer", m)], dt=0.002)
    key = w.key("timer.swing", "q")
    path = np.array([float(w.step(steps=10)[key]) for _ in range(85)])
    crossings = 0.02 * (1 + np.flatnonzero(np.diff(path > j.travel / 2)))
    assert np.allclose(crossings, [0.28, 0.84, 1.41], atol=0.02)


def test_milpa_cam_releases_and_raised_lever_clears_the_plate():
    m = ra.load("milpa_tortilla_press")
    p = {part.name: part for part in m.parts}
    lever, lid = m.joints

    def edge(a, name, axis, sign):
        part = p[name]
        row = a[axis]
        return row @ [*part.center, 1] + sign * abs(row[:3]) @ part.half

    rest = lever.transform(0)
    assert edge(rest, "die", 2, -1) - edge(rest, "anvil", 2, 1) == pytest.approx(0.002)
    assert edge(rest, "heel", 2, -1) == pytest.approx(edge(rest, "stop", 2, 1))
    for q in np.linspace(0.001, lever.travel, 100):
        assert edge(lever.transform(q), "heel", 2, -1) > edge(rest, "stop", 2, 1)
    raised = lever.transform(lever.travel)
    rear = max(edge(raised, a.name, 1, 1) for a in m.parts if a.link == "lever")
    for q in np.linspace(0, lid.travel, 90):
        for a in m.parts:
            if a.link == "lid":
                assert edge(lid.transform(q), a.name, 1, -1) > rear


def test_sencha_wire_basket_clears_cup_at_both_ends_of_its_stroke():
    from roboassets.originals.sencha import shells

    m = ra.load("sencha_tea_steeper")
    p = {part.name: part for part in m.parts}
    down, out = m.joints[:2]
    v, f, n, _ = shells(m)["mesh"]
    assert np.max(np.linalg.norm(v[:, :2], axis=1)) <= 0.024001
    a, b, c = v[f].transpose(1, 0, 2)
    assert np.all(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1) > 0)
    rim = p["cup_body"].center[2] + p["cup_body"].half[2]
    for part in m.parts:
        if part.link != "basket":
            continue
        low = part.center[2] - part.half[2]
        assert low > rim
        if low - down.travel <= rim:
            assert np.linalg.norm(part.half[:2]) < 0.042
            assert low - down.travel > 0.077
    assert p["rail_0"].half[1] + p["shoe_0"].half[1] - out.travel > 0.04


def test_flicker_clapper_meets_only_the_strike_face():
    m = ra.load("flicker_timecode_slate")
    p = {part.name: part for part in m.parts}
    j = m.joints[0]
    strike = p["stop"].center[2] + p["stop"].half[2]
    assert p["clapper"].center[2] - p["clapper"].half[2] == pytest.approx(strike)
    for q in np.linspace(0.001, j.travel, 100):
        t = j.transform(q)
        for part in (p["clapper"], p["grip"]):
            edge = t[2] @ [*part.center, 1] - abs(t[2, :3]) @ part.half
            assert edge > p["board"].center[2] + p["board"].half[2]
        # At the left edge of the strike plate the bottom of the stick
        # rises by dx tan(q) minus half the thickness times sec(q)-1.
        dx = p["stop"].center[0] - p["stop"].half[0] - j.pivot[0]
        assert dx * np.sin(q) > p["clapper"].half[2] * (1 - np.cos(q))


def test_fresno_flags_stay_in_separate_swept_volumes():
    m = ra.load("fresno_panel_light")
    boxes = []
    for j in m.joints[:4]:
        bounds = []
        for q in np.linspace(0, j.travel, 121):
            t = j.transform(q)
            for p in m.parts:
                if p.link != j.name:
                    continue
                c = t[:3] @ [*p.center, 1]
                h = abs(t[:3, :3]) @ p.half
                bounds.extend((c - h, c + h))
        lo, hi = np.min(bounds, axis=0), np.max(bounds, axis=0)
        assert lo[2] > 0.15 and hi[1] < -0.052
        for a, b in boxes:
            assert np.any((lo > b) | (hi < a))
        boxes.append((lo, hi))


def test_swift_lens_tracks_level_arc_beyond_pedestal():
    m = ra.load("swift_arc_camera")
    p = {part.name: part for part in m.parts}
    j = m.joints[0]
    for a in np.linspace(0, j.travel, 100):
        t = j.transform(a)
        xyz = t @ [*p["lens"].center, 1]
        assert np.isclose(np.linalg.norm(xyz[:2]), 0.447)
        assert np.isclose(xyz[2], 0.319)
        assert np.allclose(t[:3, 2], [0, 0, 1])
    for part in m.parts:
        if part.link == "sweep" and part.center[2] - part.half[2] < 0.449:
            assert np.linalg.norm(np.maximum(0, np.abs(part.center[:2]) - part.half[:2])) > 0.09


def test_atlas_dial_centers_every_bore_on_clear_working_axis():
    from roboassets.originals.atlas import shells

    m = ra.load("atlas_aperture_wheel")
    p = {part.name: part for part in m.parts}
    v, f, n, _ = shells(m)["wheel"]
    a, b, c = v[f].transpose(1, 0, 2)
    assert np.all(np.sum(np.cross(b - a, c - a) * n[f[:, 0]], axis=1) > 0)
    # Sight along Y through the wheel. Test center plus rays just inside
    # and outside each nominal aperture, independently of the brass rings.
    for i, mm in enumerate((8, 14, 20, 26, 32, 40)):
        t = m.joints[0].transform(i * np.pi / 3)
        xyz = t @ [*p[f"rim_{i}"].center, 1]
        assert np.allclose(xyz[[0, 2]], [0, 0.185])
        assert p["cap"].center[2] + p["cap"].half[2] < xyz[2] - mm / 2000
        tri = ((v + p["wheel"].center) @ t[:3, :3].T + t[:3, 3])[f][:, :, [0, 2]]
        step = np.roll(tri, -1, axis=1) - tri
        for radius, hit in [(0, False), (0.49 * mm, False), (0.52 * mm, True)]:
            rel = np.array([radius / 1000, 0.185]) - tri
            cross = step[:, :, 0] * rel[:, :, 1] - step[:, :, 1] * rel[:, :, 0]
            assert np.any((cross >= -1e-14).all(axis=1) | (cross <= 1e-14).all(axis=1)) == hit
        for part in m.parts:
            if part.name.startswith("strip_"):
                distance = np.maximum(
                    0, np.abs(np.subtract(part.center, p[f"rim_{i}"].center)) - part.half
                )
                assert np.linalg.norm(distance[[0, 2]]) + 1e-10 >= mm / 2000


def test_turner_sweep_centers_both_sides_of_test_card_above_window():
    m = ra.load("turner_counter_scanner")
    p = {part.name: part for part in m.parts}
    j = m.joints[0]
    window = p["glass"]
    for name in ("target", "sample"):
        center = j.transform(j.travel) @ [*p[name].center, 1]
        assert np.allclose(center[:2], window.center[:2])
        assert p[name].center[2] - p[name].half[2] > window.center[2] + window.half[2] + 0.005
    marks = [a for a in m.markings if a.style == "barcode"]
    assert {a.face for a in marks} == {"top", "bottom"}
    assert {a.text for a in marks} == {"CR-08"}


def test_ducat_tabs_and_revealed_tokens_clear_their_neighbors():
    m = ra.load("ducat_change_trainer")
    p = {part.name: part for part in m.parts}
    for j in m.joints:
        tab = p[j.name + "_tab"]
        assert tab.collision and tab.mass > 0
        assert np.isclose(j.handle[1], tab.center[1] - tab.half[1])
        token = p[j.name + "_rim"]
        assert token.center[1] + token.half[1] - j.travel < p["deck"].center[1] - p["deck"].half[1]
        for part in m.parts:
            if part.link != j.name or not part.collision:
                continue
            for wall in m.parts:
                if not wall.name.startswith("web_"):
                    continue
                assert abs(part.center[0] - wall.center[0]) > part.half[0] + wall.half[0]


def test_larch_parcel_can_touch_all_three_stops_simultaneously():
    from itertools import product

    m = ra.load("larch_parcel_gauge")
    for x, y, z in product((0, 0.5, 1), repeat=3):
        size = np.array([0.400 - 0.300 * x, 0.300 - 0.240 * y, 0.060 + 0.260 * z])
        middle = size * [0.5, -0.5, 0.5] + [0, 0, 0.066]
        shifts = {
            j.name: np.array(j.axis) * j.travel * u
            for j, u in zip(m.joints[:3], (x, y, z), strict=True)
        }
        for part in m.parts:
            center = part.center + shifts.get(part.link, np.zeros(3))
            gap = np.abs(center - middle) - part.half - size / 2
            if part.collision:
                assert max(gap) >= -1e-9, part.name
            if part.name in ("right_pad", "front_pad", "top_pad", "bed", "side", "rear"):
                assert np.isclose(max(gap), 0), part.name


def test_selvedge_each_leaf_clears_table_and_lands_over_core():
    m = ra.load("selvedge_folding_board")
    for j in m.joints:
        grip = next(p for p in m.parts if p.name == j.name + "_grip")
        assert grip.collision and grip.link == j.name
        for q in np.linspace(0, 1, 89):
            t = j.transform(q * j.travel)
            for part in m.parts:
                if part.link != j.name:
                    continue
                center = t[:3, :3] @ part.center + t[:3, 3]
                half = abs(t[:3, :3]) @ part.half
                assert center[2] > half[2]
                if q >= 0.5 and not ("root" in part.name or "eye" in part.name):
                    assert center[2] - half[2] > 0.018
        end = t[:3, :3] @ grip.center + t[:3, 3]
        assert abs(end[0]) < 0.123 and abs(end[1]) < 0.300
        assert 0.018 < end[2] < 0.05


def test_vireo_flag_clears_channel_and_call_cap_stays_inside_the_bezel():
    m = ra.load("vireo_service_call")
    p = {part.name: part for part in m.parts}
    call, flag = m.joints
    assert call.spring and call.spring.rest < 0
    panel = p["panel_0"]
    card = p["flag"]
    assert card.half[0] < p["guide_1"].center[0] - p["guide_1"].half[0]
    for i in (0, 1):
        side = p[f"panel_{i}"]
        assert abs(card.center[1] - side.center[1]) > card.half[1] + side.half[1]
    top = panel.center[2] + panel.half[2]
    assert p["rail"].center[2] - p["rail"].half[2] > top
    assert card.center[2] + flag.travel - card.half[2] < top
    assert card.center[2] + flag.travel > top + 0.016
    assert p["plunger"].half[0] < 0.036
    for part in m.parts:
        if part.link == "call" and part.collision:
            assert part.center[2] - part.half[2] - call.travel > 0.030


def test_vellum_rule_travel_and_clamps_clear_the_drawing_surface():
    m = ra.load("vellum_tracing_board")
    p = {part.name: part for part in m.parts}
    rule, *others = m.joints
    top = p["diffuser"].center[2] + p["diffuser"].half[2]
    blade = p["blade"]
    assert blade.center[2] - blade.half[2] > top
    assert np.isclose(blade.center[1] - blade.half[1], p["index_0"].center[1])
    assert np.isclose(blade.center[1] - blade.half[1] + rule.travel, p["index_28"].center[1])
    for i in range(2):
        shoe = p[f"carriage_{i}"]
        assert shoe.center[1] - shoe.half[1] > p[f"stop_{i}_0"].center[1] + p[f"stop_{i}_0"].half[1]
        assert (
            shoe.center[1] + rule.travel + shoe.half[1]
            < p[f"stop_{i}_1"].center[1] - p[f"stop_{i}_1"].half[1]
        )
    for j in others[:2]:
        pad = p[j.name + "_pad"]
        for q in np.linspace(0, j.travel, 40):
            t = j.transform(q)
            center = t[:3, :3] @ pad.center + t[:3, 3]
            half = abs(t[:3, :3]) @ pad.half
            assert center[2] - half[2] > top
            assert center[1] - half[1] > blade.center[1] + rule.travel + blade.half[1]
        assert center[2] - half[2] > top + 0.01


def test_secant_inside_edges_intersect_on_axis_and_blade_clears_keys():
    m = ra.load("secant_angle_rule")
    p = {part.name: part for part in m.parts}
    angle, *buttons = m.joints
    arm = p["straightedge"]
    assert np.isclose(p["fence"].center[1] + p["fence"].half[1], 0)
    assert np.isclose(arm.center[1] - arm.half[1], 0)
    for joint in buttons:
        k = p[joint.name + "_key"]
        assert k.center[2] - k.half[2] - joint.travel > p["stock"].center[2] + p["stock"].half[2]
    for q in np.linspace(0, angle.travel, 181):
        t = angle.transform(q)
        end = t @ np.array([arm.center[0] + arm.half[0], 0, arm.center[2], 1])
        assert np.isclose(np.arctan2(end[1], end[0]), q)
        lo = t[:2, :3] @ arm.center - abs(t[:2, :3]) @ arm.half
        hi = t[:2, :3] @ arm.center + abs(t[:2, :3]) @ arm.half
        for joint in buttons:
            k = p[joint.name + "_key"]
            assert hi[0] < k.center[0] - k.half[0] or lo[1] > k.center[1] + k.half[1]
    assert arm.center[2] - arm.half[2] > p["washer"].center[2] + p["washer"].half[2]


def test_sienna_all_paint_chips_and_codes_are_visible_in_the_full_spread():
    m = ra.load("sienna_pigment_fan")
    p = {part.name: part for part in m.parts}
    leaves = ["umber", *(j.name for j in m.joints)]
    heights = [p[name + "_card"].center[2] for name in leaves]
    assert min(np.diff(heights)) > 0.004
    for a, b in zip(m.joints, m.joints[1:], strict=False):
        left = p[a.name + "_tab"]
        right = p[b.name + "_tab"]
        assert left.center[0] + left.half[0] < right.center[0] - right.half[0]
    for i, name in enumerate(leaves[:-1]):
        for upper in m.joints[i:]:
            # In the higher card's frame even the nearest corner of each
            # color and code must clear both its body and projecting tab.
            rotation = upper.transform(upper.travel)[:2, :2].T
            if i:
                lower = m.joints[i - 1]
                rotation = rotation @ lower.transform(lower.travel)[:2, :2]
            for swatch in range(4):
                for mark in ("chip", "plate"):
                    part = p[f"{name}_{mark}_{swatch}"]
                    center = rotation @ part.center[:2]
                    half = abs(rotation) @ part.half[:2]
                    for tag in ("card", "tab", "heel"):
                        obstruction = p[upper.name + "_" + tag]
                        assert np.any(
                            abs(center - obstruction.center[:2]) > half + obstruction.half[:2]
                        )


def test_mavis_layout_and_independent_pin_clearances():
    m = ra.load("mavis_braille_cell")
    p = {part.name: part for part in m.parts}
    for i, j in enumerate(m.joints[:6]):
        assert j.name == f"dot_{i + 1}"
        pin = p[j.name + "_dome"]
        assert np.sign(pin.center[0]) == (-1 if i < 3 else 1)
        assert np.allclose(j.axis, [0, 0, 1]) and j.travel == 0.009
        if i % 3:
            above = p[m.joints[i - 1].name + "_rim"]
            assert above.center[1] - above.half[1] > pin.center[1] + pin.half[1]
        rim = p[j.name + "_rim"]
        assert rim.center[1] - rim.half[1] > p["next_cap"].center[1] + p["next_cap"].half[1]
        assert rim.center[1] + rim.half[1] < p["display"].center[1] - p["display"].half[1]
        stem = p[j.name + "_stem"]
        assert (
            stem.center[2] - stem.half[2] + j.travel
            < p[j.name + "_seal"].center[2] + p[j.name + "_seal"].half[2]
        )


def test_rally_sweeps_stay_in_separate_lanes_and_land_on_their_pads():
    m = ra.load("rally_knockdown_game")
    p = {part.name: part for part in m.parts}
    base = p["board"].center[2] + p["board"].half[2]
    for j in m.joints:
        pad = p[j.name + "_pad"]
        disk = p[j.name + "_disk"]
        moving = [part for part in m.parts if part.link == j.name and part.collision]
        for part in moving:
            assert abs(part.center[0] - j.pivot[0]) + part.half[0] < 0.038
        for q in np.linspace(0, j.travel, 46):
            t = j.transform(q)
            for part in moving:
                center = t[:3, :3] @ part.center + t[:3, 3]
                half = abs(t[:3, :3]) @ part.half
                assert center[2] - half[2] > base
                if part is disk:
                    assert center[2] - half[2] + 1e-10 >= pad.center[2] + pad.half[2]
        down = t[:3, :3] @ disk.center + t[:3, 3]
        assert np.allclose(down[:2], pad.center[:2])
        assert np.isclose(down[2] - disk.half[1], pad.center[2] + pad.half[2])


def test_sirocco_vanes_clear_each_other_and_open_a_continuous_passage():
    m = ra.load("sirocco_wall_register")
    p = {part.name: part for part in m.parts}
    for j in m.joints[:4]:
        z = j.pivot[2]
        parts = [part for part in m.parts if part.link == j.name]
        for part in parts:
            assert abs(part.center[0]) + part.half[0] < 0.32
            radius = np.linalg.norm(abs(np.array(part.center[1:]) - j.pivot[1:]) + part.half[1:])
            assert radius < 0.05
        t = j.transform(j.travel)
        for part in parts:
            rotated = t[:3, :3] @ part.center + t[:3, 3]
            half = abs(t[:3, :3]) @ part.half
            assert abs(rotated[2] - z) + half[2] < 0.021
        assert p[j.name + "_tab"].collision


def test_tundra_extensions_retain_engagement_and_clear_the_collars():
    m = ra.load("tundra_boot_dryer")
    p = {part.name: part for part in m.parts}
    for j in m.joints:
        if j.spring:
            continue
        tube = p[j.name + "_tube"]
        bottom = tube.center[2] - tube.half[2]
        assert bottom > 0.087
        assert bottom + j.travel < 0.225
        collar = p[j.name + "_collar"]
        assert collar.center[2] - collar.half[2] > 0.251
        for i in range(4):
            wall = p[f"{j.name}_wall_{i}"]
            assert np.any(
                abs(np.array(tube.center[:2]) - wall.center[:2]) > tube.half[:2] + wall.half[:2]
            )


def test_alder_elbow_winding_wall_clearance_and_tip_height():
    from roboassets.originals.alder import shells

    m = ra.load("alder_hook_rail")
    p = {part.name: part for part in m.parts}
    shapes = shells(m)
    face = p["rail"].center[1] - p["rail"].half[1]
    for j in m.joints:
        name = j.name + "_elbow"
        v, f, n, _ = shapes[name]
        a, b, c = v[f].transpose(1, 0, 2)
        assert np.all((np.cross(b - a, c - a) * n[f].mean(axis=1)).sum(axis=1) > 0)
        assert np.allclose(v.min(axis=0), -p[name].half)
        assert np.allclose(v.max(axis=0), p[name].half)
        tip = p[j.name + "_button"]
        neck = p[j.name + "_cuff"]
        for q in np.linspace(0, j.travel, 84):
            t = j.transform(q)
            center = t[:3, :3] @ tip.center + t[:3, 3]
            half = abs(t[:3, :3]) @ tip.half
            assert center[1] + half[1] < face
            assert center[2] - half[2] > 0
        cuff = t[:3, :3] @ neck.center + t[:3, 3]
        assert center[2] - cuff[2] > 0.03
        assert center[1] < -0.13


def test_otter_leaves_retract_into_clear_pockets_behind_the_treadle():
    m = ra.load("otter_pet_passage")
    p = {part.name: part for part in m.parts}
    plate, left, right, *_ = m.joints
    assert p["mat"].center[2] - p["mat"].half[2] - plate.travel > 0.020
    for j in (left, right):
        for part in m.parts:
            if part.link != j.name:
                continue
            assert abs(part.center[1]) + part.half[1] < 0.028
            assert part.center[2] - part.half[2] > 0.023
            assert part.center[2] + part.half[2] < 0.3765
            x = abs(part.center[0]) + j.travel
            assert x - part.half[0] > 0.183
            assert x + part.half[0] < 0.383


def test_rainier_umbrella_collider_clears_all_three_ring_guides_and_tray_walls():
    m = ra.load("rainier_umbrella_stand")
    p = {part.name: part for part in m.parts}
    umbrella = ra.load("pbr_umbrella")
    hull = next(part for part in umbrella.parts if part.collision)
    lift, tray = m.joints
    # Vertical insertion and removal share the full column above the mat.
    for i in range(3):
        ring = p[f"ring_{i}"]
        assert min(r for r, _ in ring.profile) > np.linalg.norm(hull.half[:2])
        assert ring.center[2] + lift.travel + ring.half[2] < 2 * hull.half[2]
        for part in m.parts:
            if not part.collision or part.name == "mat":
                continue
            if part.center[2] + part.half[2] < 0.0615:
                continue
            assert np.any(
                abs(np.array(part.center[:2]) - ring.center[:2]) > hull.half[:2] + part.half[:2]
            ), part.name
    moving = [part for part in m.parts if part.link == "tray" and part.mass]
    com = sum(part.center[1] * part.mass for part in moving) / sum(part.mass for part in moving)
    track = p["track_0"]
    assert track.center[1] - track.half[1] < com - tray.travel
    assert p["rod"].center[2] + lift.travel - p["rod"].half[2] < 0.34


def test_tangelo_flutes_sweepers_and_chute():
    from roboassets.originals.tangelo import shells

    m = ra.load("tangelo_citrus_juicer")
    p = {part.name: part for part in m.parts}
    rotor, spout, *_ = m.joints
    v, f, n, _ = shells(m)["cone"]
    assert np.isfinite(n).all()
    assert np.allclose(np.linalg.norm(n, axis=1), 1)
    row = v[np.isclose(v[:, 2] + p["cone"].center[2], 0.212)]
    r = np.linalg.norm(row[:, :2], axis=1)
    assert np.sum((r > np.roll(r, 1)) & (r > np.roll(r, -1))) == 10
    for i in range(2):
        sweep = p[f"sweeper_{i}"]
        radius = np.linalg.norm(abs(np.array(sweep.center[:2])) + sweep.half[:2])
        assert radius < 0.080
        assert sweep.center[2] - sweep.half[2] > 0.186
    assert rotor.travel == 2 * np.pi
    for q in np.linspace(0, spout.travel, 47):
        t = spout.transform(q)
        lip = t[:3, :3] @ p["lip"].center + t[:3, 3]
        assert lip[1] < -0.147
    assert lip[2] > 0.19


def test_russet_bagel_corridor_and_crumb_pan_clearances():
    m = ra.load("russet_roller_toaster")
    length, width, height = np.ptp(ra.load("pbr_bagel").bounds, axis=0)
    rollers = m.joints[:11]
    centers = np.array([j.pivot[0] for j in rollers])
    assert np.all(np.diff(centers) > 0.045)
    assert length > 2 * max(np.diff(centers))
    for part in m.parts:
        if not part.collision:
            continue
        if part.link == "fixed":
            # Unobstructed corridor along the X axis above the rollers.
            assert (
                part.center[2] + part.half[2] < 0.148
                or part.center[2] - part.half[2] > 0.148 + height
                or abs(part.center[1]) - part.half[1] > width / 2
            )
        if part.link == "crumbs":
            assert abs(part.center[0]) + part.half[0] < 0.242
            assert part.center[2] + part.half[2] < 0.091
            assert part.center[2] - part.half[2] > 0.063 or part.center[1] < -0.14


def test_chirp_pager_clears_bumpers_and_charger():
    m = ra.load("chirp_pickup_pager")
    p = {part.name: part for part in m.parts}
    pager = m.joints[0]
    coaster = p["coaster"]
    assert np.isclose(coaster.center[0], p["charger"].center[0])
    assert np.isclose(
        coaster.center[2] - coaster.half[2], p["runner_0"].center[2] + p["runner_0"].half[2]
    )
    for part in m.parts:
        if part.link != "pager":
            continue
        assert abs(part.center[1]) + part.half[1] < p["fence_1"].center[1] - p["fence_1"].half[1]
        assert part.center[0] - part.half[0] > p["bumper_0"].center[0] + p["bumper_0"].half[0]
        assert (
            part.center[0] + part.half[0] + pager.travel
            < p["bumper_1"].center[0] - p["bumper_1"].half[0]
        )
        assert (
            part.center[0] - part.half[0] + pager.travel
            > p["charger"].center[0] + p["charger"].half[0]
        )


def test_dulce_spouts_align_and_graduations_match_the_taper():
    m = ra.load("dulce_syrup_station")
    p = {part.name: part for part in m.parts}
    cocoa, vanilla, cup = m.joints
    glass = p["graduate"]
    for j, x in ((cocoa, 0), (vanilla, cup.travel)):
        port = p[j.name + "_port"]
        assert np.allclose(port.center[:2], np.array(glass.center[:2]) + (x, 0))
        assert port.center[2] - j.travel > glass.center[2] + glass.half[2]
        assert j.spring.rest < 0
    (top, z1), (bottom, z0) = glass.profile[-3:-1]
    for i in range(10):
        h = p[f"level_{i}"].center[2] - glass.center[2] - z0
        assert 0 < h < z1 - z0
        r = bottom + h * (top - bottom) / (z1 - z0)
        volume = np.pi * h * (bottom**2 + bottom * r + r**2) / 3
        assert np.isclose(volume * 1e6, (i + 1) * 10)


def test_clover_probe_clears_pitcher_lip_and_floor():
    m = ra.load("clover_steam_trainer")
    p = {part.name: part for part in m.parts}
    wand, valve = m.joints
    rim = p["pitcher"].center[2] + p["pitcher"].half[2]
    tip = p["tip"]
    assert tip.center[2] - tip.half[2] > rim
    assert tip.center[2] + tip.half[2] - 0.6 * wand.travel < rim
    assert tip.center[2] - tip.half[2] - wand.travel > p["bottom"].center[2] + p["bottom"].half[2]
    for k in range(24):
        wall = p[f"pitcher_arc_{k}"]
        for key in ("tip", "lance"):
            part = p[key]
            assert np.any(
                abs(np.array(wall.center[:2]) - part.center[:2]) > wall.half[:2] + part.half[:2]
            )
    assert valve.pivot[0] - p["knob"].half[0] > p["bearing"].center[0] + p["bearing"].half[0]


def test_largo_transport_clearance_and_index():
    m = ra.load("largo_reel_deck")
    p = {v.name: v for v in m.parts}
    feed, takeup, *buttons = m.joints
    assert takeup.pivot[0] - feed.pivot[0] > p["feed_lip"].size[0]
    for joint in (feed, takeup):
        radius = p[joint.name + "_lip"].half[0]
        for v in m.parts:
            if v.link == joint.name and v.collision:
                far = np.abs(np.array(v.center) - joint.pivot) + v.half
                assert np.hypot(far[0], far[2]) <= radius + 1e-8
            if v.name.startswith(("turn_", "idler_", "shoe_", "shield", "heads")):
                gap = np.maximum(np.abs(np.array(v.center) - joint.pivot) - v.half, 0)
                assert np.hypot(gap[0], gap[2]) > radius
        index = p[joint.name + "_index"]
        for a in np.linspace(0, joint.travel, 49):
            turned = joint.transform(a) @ np.r_[index.center, 1]
            assert np.allclose(
                turned[[0, 2]],
                np.array(joint.pivot)[[0, 2]] + 0.066 * np.array([-np.sin(a), np.cos(a)]),
            )
    for key in buttons:
        cap = p[key.name + "_key"]
        assert cap.center[1] + cap.half[1] + key.travel < p["apron"].center[1] - p["apron"].half[1]
        assert key.spring.rest < 0


def test_linnet_hand_off_above_live_button():
    m = ra.load("linnet_conference_mic")
    p = {v.name: v for v in m.parts}
    aim, talk = m.joints
    for angle in np.linspace(0, aim.travel, 41):
        mat = aim.transform(angle)
        for v in m.parts:
            if v.link == "aim":
                center = (mat @ np.r_[v.center, 1])[:3]
                half = np.abs(mat[:3, :3]) @ v.half
                for key in (p["stripe"], p["paddle"], p["surround"]):
                    assert np.any(abs(center - key.center) > half + key.half)
    assert np.allclose((mat @ np.r_[p["capsule"].center, 1])[:3], (0.159, 0.04, 0.206))
    assert (
        p["paddle"].center[2] - p["paddle"].half[2] - talk.travel
        > p["deck"].center[2] + p["deck"].half[2]
    )
    assert talk.spring.rest < 0


def test_estuary_rings_and_mute_clearance():
    m = ra.load("estuary_monitor_router")
    p = {v.name: v for v in m.parts}
    bus, gain, mute = m.joints
    # Radial bounds are invariant under either independent turn.
    for v in m.parts:
        if not v.collision or v.link == "fixed":
            continue
        low, high = {"gain": (0.016, 0.034), "bus": (0.036, 0.052), "mute": (0, 0.01400001)}[v.link]
        xy = np.abs(v.center[:2])
        assert np.linalg.norm(xy + v.half[:2]) <= high
        assert np.linalg.norm(np.maximum(0, xy - v.half[:2])) >= low
    assert (
        p["key"].center[2] - p["key"].half[2] - mute.travel
        > p["bore"].center[2] + p["bore"].half[2]
    )
    for i in range(4):
        pointer = (bus.transform(i * bus.travel / 3) @ np.r_[p["pointer"].center, 1])[:2]
        assert np.allclose(pointer / 0.045, np.array(p[f"disc_{i}"].center[:2]) / 0.071)
    assert gain.travel == 1.5 * np.pi


def test_bracken_wings_clear_the_center_and_linnet_at_rest():
    m = ra.load("bracken_reflection_shield")
    mic = ra.load("linnet_conference_mic")
    near, far = mic.bounds + [0, -0.132, 0]
    for v in m.parts:
        if v.link == "fixed":
            assert np.any((v.center + v.half < near) | (v.center - v.half > far))
    for j, sign in zip(m.joints, (-1, 1), strict=True):
        for angle in np.linspace(0, j.travel, 41):
            mat = j.transform(angle)
            for v in m.parts:
                if v.link != j.name:
                    continue
                center = (mat @ np.r_[v.center, 1])[:3]
                half = np.abs(mat[:3, :3]) @ v.half
                if len(v.size) == 2:  # Z-axis cylinders keep their radius during yaw.
                    half = v.half
                # Entire swept wing stays outboard of the stationary center panel.
                assert sign * center[0] - half[0] > 0.1315
                assert sign * center[0] - half[0] > max(abs(near[0]), far[0])


def test_lagoon_carriage_and_disc_clearance():
    m = ra.load("lagoon_record_cleaner")
    p = {v.name: v for v in m.parts}
    disc, brush, *buttons = m.joints
    rim = p["record"]
    assert rim.center[2] - rim.half[2] > p["liner"].center[2] + p["liner"].half[2]
    for key in buttons:
        cap = p[key.name + "_cap"]
        assert (
            cap.center[1] + cap.half[1] + key.travel < p["side_0"].center[1] - p["side_0"].half[1]
        )
    for name in ("track", "velvet", "rear", "pad", "sled", "thumb"):
        v = p[name]
        gap = (
            abs(v.center[1] + (brush.travel if v.link == "brush" else 0)) - v.half[1] - rim.half[1]
        )
        assert gap >= 0.00006999
        if name in ("velvet", "pad"):
            assert gap == pytest.approx(0.00007)
            assert v.center[2] + v.half[2] < p["label"].center[2] - p["label"].half[2]
    for angle in np.linspace(0, disc.travel, 81):
        index = (disc.transform(angle) @ np.r_[p["index"].center, 1])[:3]
        assert np.linalg.norm(index[[0, 2]] - np.array(disc.pivot)[[0, 2]]) == pytest.approx(0.039)


def test_cress_automatic_and_manual_valve_clearance():
    m = ra.load("cress_irrigation_timer")
    p = {v.name: v for v in m.parts}
    valve, *buttons = m.joints
    for j in buttons:
        cap = p[j.name + "_cap"]
        assert cap.center[1] + cap.half[1] + j.travel < p["fascia"].center[1] - p["fascia"].half[1]
        for q in np.linspace(0, valve.travel, 81):
            mat = valve.transform(q)
            for key in ("hub", "wing", "line"):
                v = p[key]
                assert (mat @ np.r_[v.center, 1])[0] + abs(mat[0, :3]) @ v.half < cap.center[
                    0
                ] - cap.half[0]
    pytest.importorskip("robophysics")
    w = ra.make_world([ra.Place("tap", ra.load(m.name, fidelity="L2"))], dt=0.001)
    for torque in (0, 0.9, -0.9):
        s = w.step({w.key("tap.valve", "effort"): torque}, steps=300)
        flow = s[w.key("tap.flow", "flow")]
        if torque > 0:
            assert flow > 6e-5
        else:
            assert flow == pytest.approx(0, abs=1e-15)
        assert sum(
            s[w.key("tap." + name, "volume")] for name in ("supply", "basin")
        ) == pytest.approx(0.015)
    assert s[w.key("tap.basin", "volume")] > 0


def test_sorrel_access_and_transport():
    m = ra.load("sorrel_nursery_light")
    p = {v.name: v for v in m.parts}
    lift, tray, *keys = m.joints
    for key in keys:
        cap = p[key.name + "_key"]
        assert cap.center[1] + cap.half[1] + key.travel < p["base"].center[1] - p["base"].half[1]
    for v in m.parts:
        if v.link == "tray":
            assert abs(v.center[0]) + v.half[0] < 0.100
            assert v.center[2] + v.half[2] < p["diffuser"].center[2] - p["diffuser"].half[2]
            assert v.center[2] - v.half[2] > p["power_key"].center[2] + p["power_key"].half[2]
        if v.link == "lift":
            for j in range(2):
                rail = p[f"upright_{j}"]
                gap = np.abs(np.array(v.center) - rail.center) - v.half - rail.half
                assert np.any(gap > 0)
            assert v.center[2] - v.half[2] > 0.094
    assert p["column"].center[2] - p["column"].half[2] + lift.travel < rail.center[2] + rail.half[2]
    assert p["cup_0"].center[1] - tray.travel < -0.121


def test_dapple_strip_with_punches_down():
    m = ra.load("dapple_soil_blocker")
    press, mold = m.joints
    p = {part.name: part for part in m.parts}
    # Only vertical translations. Swept axis-aligned boxes cover every pair
    # of independent positions, including die up with the punches lowered.
    sweeps = {"fixed": np.zeros(3), **{j.name: np.array(j.axis) * j.travel for j in m.joints}}
    for a in m.parts:
        for b in m.parts:
            if a.link == b.link or a.name >= b.name:
                continue
            u, v = sweeps[a.link], sweeps[b.link]
            gap = (
                np.abs((a.center + u / 2) - (b.center + v / 2))
                - a.half
                - b.half
                - np.abs(u / 2)
                - np.abs(v / 2)
            )
            assert max(gap) > 0, (a.name, b.name, gap)
    bottom = p["foot_0"].center[2] - p["foot_0"].half[2] - press.travel
    assert p["face_0"].center[2] - p["face_0"].half[2] + mold.travel > bottom
    assert bottom - p["bed"].center[2] - p["bed"].half[2] == pytest.approx(0.038)


def test_nimbus_reverses_cups_and_clears_collector():
    from roboassets.originals.nimbus import shells

    m = ra.load("nimbus_rain_gauge")
    p = {v.name: v for v in m.parts}
    bucket, zero = m.joints
    mesh = shells(m)
    points = np.vstack([v + p[name].center for name, (v, *_) in mesh.items()])
    for t in np.linspace(0, bucket.travel, 81):
        mat = bucket.transform(t)
        tilted = points @ mat[:3, :3].T + mat[:3, 3]
        assert tilted[:, 2].max() < 0.15
        assert tilted[:, 2].min() > 0.026
        assert np.abs(tilted[:, 0]).max() < 0.073
        assert np.abs(tilted[:, 1]).max() < 0.0225
    for x in (0, 1):
        edge = p[f"edge_{x}"]
        mat = bucket.transform(x * bucket.travel)
        assert (mat @ np.r_[edge.center, 1])[2] < bucket.pivot[2]
        assert (mat @ np.r_[p["partition"].center, 1])[0] * (2 * x - 1) > 0.006
    assert p["zero_cap"].center[1] + p["zero_cap"].half[1] + zero.travel < -0.082


def test_loam_screen_and_pan_swept_envelopes():
    m = ra.load("loam_soil_sieve")
    screen, pan = m.joints
    p = {v.name: v for v in m.parts}
    wires = [v for v in m.parts if v.name.startswith(("warp_", "weft_"))]
    assert len(wires) == 52
    for v in wires:
        assert v.collision and v.link == "screen"
        for x in (0, screen.travel):
            assert abs(v.center[0] + x) + v.half[0] < p["flank_1"].center[0] - p["flank_1"].half[0]
    assert p["warp_1"].center[0] - p["warp_0"].center[0] - p["warp_1"].size[0] == pytest.approx(
        0.0082
    )
    assert p["tray"].center[1] - pan.travel + p["tray"].half[1] > -0.144
    sweeps = {"fixed": np.zeros(3), **{j.name: np.array(j.axis) * j.travel for j in m.joints}}
    for a in m.parts:
        for b in m.parts:
            if a.link == b.link or a.name >= b.name:
                continue
            u, v = sweeps[a.link], sweeps[b.link]
            gap = (
                np.abs((a.center + u / 2) - (b.center + v / 2))
                - a.half
                - b.half
                - np.abs(u / 2)
                - np.abs(v / 2)
            )
            assert max(gap) > -1e-10, (a.name, b.name, gap)


def test_ginkgo_card_guide_and_independent_hands():
    m = ra.load("ginkgo_time_recorder")
    p = {v.name: v for v in m.parts}
    card, h, mn, *keys = m.joints
    for v in m.parts:
        if v.link == "ticket":
            assert v.center[2] - v.half[2] - card.travel > p["sill"].center[2] + p["sill"].half[2]
            assert abs(v.center[0]) + v.half[0] < p["channel_1"].center[0] - p["channel_1"].half[0]
            if v.name != "clip":
                assert abs(v.center[1] - 0.006) + v.half[1] < 0.003
            else:
                assert v.center[2] - v.half[2] - card.travel > 0.264
    for key in keys:
        cap = p[key.name + "_key"]
        assert cap.center[1] + cap.half[1] + key.travel < -0.058
    short, long = p["short"], p["long"]
    assert short.center[1] - short.half[1] > long.center[1] + long.half[1]
    for j, v in ((h, short), (mn, long)):
        for q in np.linspace(0, j.travel, 61):
            mat = j.transform(q)
            center = (mat @ np.r_[v.center, 1])[:3]
            far = abs(center - j.pivot) + abs(mat[:3, :3]) @ v.half
            assert np.hypot(far[0], far[2]) < 0.065


def test_whittle_blade_bore_and_drawer():
    m = ra.load("whittle_pencil_sharpener")
    p = {v.name: v for v in m.parts}
    pencil, drawer, cutter = m.joints
    barrel = p["barrel"]
    assert barrel.size[0] < min(r for r, _ in p["chuck"].profile)
    assert np.isclose(p["lead"].center[2] - p["lead"].half[2] - pencil.travel, 0.083)
    for v in m.parts:
        if v.link == "cutter" and v.collision:
            xy = np.abs(np.subtract(v.center[:2], cutter.pivot[:2]))
            assert np.linalg.norm(np.maximum(xy - v.half[:2], 0)) > barrel.size[0]
            assert np.linalg.norm(xy + v.half[:2]) < 0.022
        if v.link == "bin":
            assert abs(v.center[0]) + v.half[0] < 0.046
            assert v.center[1] + v.half[1] < 0.0375
            assert v.center[2] + v.half[2] < 0.073
    assert p["rear"].center[1] - drawer.travel > p["base"].center[1] - p["base"].half[1]


def test_marten_alignment_and_spoke_sweep():
    m = ra.load("marten_rotary_index")
    from roboassets.originals.marten import shells

    p = {v.name: v for v in m.parts}
    index = m.joints[0]
    for i in range(8):
        tab = p[f"folio_{i}_tab"]
        t = index.transform((8 - i) * index.travel / 8)
        assert np.allclose((t @ np.r_[tab.center, 1])[1:3], (0, 0.175))
    for name, (verts, *_) in shells(m).items():
        v = verts + p[name].center
        assert max(abs(v[:, 0])) < 0.071
        radius = np.linalg.norm(v[:, 1:] - index.pivot[1:], axis=1)
        assert radius.max() < 0.080
    for j in range(2):
        tie = p[f"tie_{j}"]
        assert (
            np.linalg.norm(abs(np.subtract(tie.center[1:], index.pivot[1:])) - tie.half[1:]) > 0.080
        )
        assert (
            abs(p[f"wheel_{j}"].center[0]) - p[f"wheel_{j}"].half[0]
            > abs(p[f"boss_{j}"].center[0]) + p[f"boss_{j}"].half[0]
        )


def test_quill_booklet_clamp_and_heater_clearance():
    m = ra.load("quill_spine_binder")
    p = {v.name: v for v in m.parts}
    book, jaw, start, stop = m.joints
    assert start.spring and stop.spring
    # Entire swept volumes including cover lettering and slide shoes.
    for item in m.parts:
        if item.link == "booklet":
            low, high = item.center - item.half, item.center + item.half
            low[2] -= book.travel
            for fixed in m.parts:
                if fixed.link not in ("jaw", "fixed"):
                    continue
                end = fixed.center + fixed.half
                if fixed.link == "jaw":
                    end[1] += jaw.travel
                assert (low > end).any() or (high < fixed.center - fixed.half).any(), (
                    item.name,
                    fixed.name,
                )
    assert np.isclose(
        p["binding"].center[2]
        - p["binding"].half[2]
        - book.travel
        - (p["heater"].center[2] + p["heater"].half[2]),
        0.001,
    )


def test_rosin_separate_pedal_sweeps():
    m = ra.load("rosin_transcription_pedals")
    for joint in m.joints:
        assert joint.spring and joint.spring.rest < 0
        for q in np.linspace(0, joint.travel, 41):
            mat = joint.transform(q)
            for p in m.parts:
                if p.link != joint.name or not p.collision:
                    continue
                center = (mat @ [*p.center, 1])[:3]
                half = np.abs(mat[:3, :3]) @ p.half
                assert center[2] - half[2] > 0.020
                assert center[1] + half[1] < 0.0465
                assert abs(center[0] - joint.pivot[0]) + half[0] < (
                    0.047 if joint.name == "play" else 0.03
                )


def test_basil_every_number_meets_one_stop_and_handset_clears():
    m = ra.load("basil_rotary_phone")
    receiver, dial = m.joints
    p = {v.name: v for v in m.parts}
    assert dial.spring and dial.spring.rest == 0
    for i in range(10):
        eye = p[f"eye_{i}"]
        np.testing.assert_allclose(eye.center[:2], p[f"digit_{i}"].center[:2])
        mat = dial.transform(dial.travel * (i + 1) / 10)
        x, y, z, _ = mat @ [*eye.center, 1]
        assert np.isclose(x, -y - 0.033)
        assert np.isclose(x, 0.0465 / np.sqrt(2))
        assert z + eye.half[2] < p["stop"].center[2] - p["stop"].half[2]
    for item in m.parts:
        if item.link == "receiver":
            for fixed in m.parts:
                if fixed.link != "fixed":
                    continue
                assert (
                    item.center[2] - item.half[2] > fixed.center[2] + fixed.half[2]
                    or (
                        np.abs(np.subtract(item.center[:2], fixed.center[:2]))
                        > item.half[:2] + fixed.half[:2]
                    ).any()
                ), (item.name, fixed.name)
    assert np.isclose(receiver.travel, 0.119)


def test_ember_ring_clearance_and_selector_marks():
    from roboassets.originals.ember import shells

    m = ra.load("ember_clamp_meter")
    gate, dial, hold = m.joints
    assert gate.spring and hold.spring
    p = {v.name: v for v in m.parts}
    arc = shells(m)["moving"][0] + p["moving"].center
    for q in np.linspace(0, gate.travel, 61):
        mat = gate.transform(q)
        pts = arc @ mat[:3, :3].T + mat[:3, 3]
        assert pts[:, 0].max() < 0
        assert pts[:, 1].min() > 0.026
        for v in m.parts:
            if v.link != "gate" or not v.collision:
                continue
            low = (mat @ [*v.center, 1])[:3] - np.abs(mat[:3, :3]) @ v.half
            assert low[1] > 0.026 or low[0] + 2 * (np.abs(mat[:3, :3]) @ v.half)[0] < -0.033
    assert pts[pts[:, 1] > 0.09, 0].max() < -0.025
    for j, q in enumerate((0, 0.5, 1)):
        tip = (dial.transform(q * dial.travel) @ [*p["pointer"].center, 1])[:2] - dial.pivot[:2]
        mark = np.subtract(p[f"setting_{j}"].center[:2], dial.pivot[:2])
        np.testing.assert_allclose(
            tip / np.linalg.norm(tip), mark / np.linalg.norm(mark), atol=1e-9
        )


def test_barlow_zero_stop_and_quarter_millimeter_pointer_alignment():
    m = ra.load("barlow_thickness_gauge")
    probe, needle = m.joints
    assert probe.spring and probe.spring.rest == 0
    p = {v.name: v for v in m.parts}
    stem = p["stem"]
    assert stem.size[0] < min(r for r, z in p["guide"].profile)
    datum = p["seat"].center[2] + p["seat"].half[2]
    for k in range(81):
        q = k / 80
        height = p["tip"].center[2] - p["tip"].half[2] + q * probe.travel
        assert np.isclose(height - datum, k * 0.00025)
        v = needle.transform(q * needle.travel) @ [*p["pointer"].center, 1]
        tick = np.subtract(p[f"dot_{k}"].center, needle.pivot)[[0, 2]]
        pointer = (v[:3] - needle.pivot)[[0, 2]]
        np.testing.assert_allclose(pointer / 0.013, tick / 0.0375, atol=1e-9)
    for v in m.parts:
        if v.link != "probe" or not v.collision:
            continue
        for f in m.parts:
            if f.link != "fixed" or not f.collision:
                continue
            lo = v.center - v.half
            hi = v.center + v.half + [0, 0, probe.travel]
            assert (lo + 1e-9 >= f.center + f.half).any() or (
                hi - 1e-9 <= f.center - f.half
            ).any(), (v.name, f.name)


def test_cobalt_pin_engagement_and_cam_sweep():
    m = ra.load("cobalt_logic_trainer")
    p = {v.name: v for v in m.parts}
    module, cam, left, right = m.joints
    for i in range(2):
        for j in range(4):
            pin, contact = (p[f"{k}_{i}_{j}"] for k in ("pin", "contact"))
            assert pin.center[:2] == contact.center[:2]
            assert np.isclose(
                pin.center[2] - pin.half[2] - module.travel, contact.center[2] + contact.half[2]
            )
            for t in range(5):
                tooth = p[f"tooth_{i}_{t}"]
                assert abs(pin.center[1] - tooth.center[1]) > pin.half[1] + tooth.half[1]
    for q in np.linspace(0, cam.travel, 91):
        mat = cam.transform(q)
        for key in ("arm", "knob", "plug"):
            v = p[key]
            x = (mat @ [*v.center, 1])[:3]
            h = np.abs(mat[:3, :3]) @ v.half
            for f in m.parts:
                if f.link == "cam":
                    continue
                lo = f.center - f.half
                hi = f.center + f.half
                if f.link == "module":
                    lo[2] -= module.travel
                if f.link in ("left", "right"):
                    hi[1] += right.travel
                assert (x + h < lo).any() or (x - h > hi).any(), (q, key, f.name)


def test_elver_filter_and_intake_allow_full_rotation():
    from roboassets.originals.elver import shells

    m = ra.load("elver_bench_extractor")
    cassette, drum, run, rate = m.joints
    assert run.spring and rate.spring
    meshes = shells(m)
    assert len(meshes) == 18
    for v in m.parts:
        if v.link == "drum" and v.name != "arbor":
            assert abs(v.center[0] + 0.038) + v.half[0] < 0.096
            if v.name.startswith("disc_"):
                assert v.half[1] <= 0.05
            elif v.name in meshes:
                axis = (meshes[v.name][0] + v.center - drum.pivot)[:, 1:]
                assert np.linalg.norm(axis, axis=1).max() < 0.050
            else:
                r = np.abs(np.subtract(v.center[1:], drum.pivot[1:])) + v.half[1:]
                assert np.linalg.norm(r) < 0.05
        if v.link == "filter":
            x, y, z = v.center - v.half
            assert x > -0.134 and v.center[0] + v.half[0] < 0.058
            assert y > 0.0505 and z >= 0.0245 - 1e-9
        if v.name.startswith(("bar_", "guard_")):
            assert v.center[1] + v.half[1] < drum.pivot[1] - 0.05
    assert cassette.travel < 0.131


def test_keel_brake_at_the_rim_and_both_board_faces():
    m = ra.load("keel_board_carrier")
    turn, brake = m.joints
    p = {v.name: v for v in m.parts}
    edge = p["rotor"].center[0] + p["rotor"].half[0]
    assert np.isclose(p["heel"].center[0] - p["heel"].half[0] - brake.travel, edge)
    assert np.linalg.norm(np.subtract(p["heel"].center[1:], turn.pivot[1:])) < p["rotor"].half[1]
    # Apart from the shafts in their bearings, every rotating contact is
    # between the posts, or entirely outboard on the left wheel.
    for v in m.parts:
        if v.link == "turn" and v.collision:
            x = v.center[0]
            assert x + v.half[0] < -0.1405 or (
                x - v.half[0] > -0.1175 and x + v.half[0] <= edge + 1e-9
            )
            far = np.abs(np.subtract(v.center[1:], turn.pivot[1:])) + v.half[1:]
            assert turn.pivot[2] - np.linalg.norm(far) > 0.023
    for key, above in (("chip_0", True), ("bead_0_0_0", False)):
        v = p[key]
        assert (v.center[2] > 0.113) == above
        assert ((turn.transform(turn.travel) @ [*v.center, 1])[2] < 0.113) == above


def test_marlin_credit_and_slot_geometry():
    m = ra.load("marlin_parking_meter")
    coin, wind, pointer = m.joints
    p = {v.name: v for v in m.parts}
    assert wind.spring
    token = p["token"]
    for v in m.parts:
        if v.link != "fixed":
            continue
        lo = token.center - token.half
        hi = token.center + token.half + [0, coin.travel, 0]
        assert (lo > v.center + v.half).any() or (hi < v.center - v.half).any(), v.name
    for i in range(31):
        v = pointer.transform(i * pointer.travel / 30) @ [*p["hand"].center, 1]
        tick = np.subtract(p[f"dot_{i}"].center, pointer.pivot)
        np.testing.assert_allclose(
            tick[[0, 2]] / 0.123, (v[:3] - pointer.pivot)[[0, 2]] / 0.047, atol=1e-9
        )
    for q in np.linspace(0, wind.travel, 37):
        mat = wind.transform(q)
        grip = p["grip"]
        x = (mat @ [*grip.center, 1])[:3] - np.abs(mat[:3, :3]) @ grip.half
        assert x[0] > -0.025


def test_koa_probe_limits_clear_the_sheared_wheel():
    from roboassets.originals.koa import shells

    m = ra.load("koa_wheel_stand")
    wheel, near, far = m.joints
    p = {v.name: v for v in m.parts}
    r = shells(m)["rim"][0]
    # Check actual vertices at the two sides, including the lateral runout.
    assert np.isclose(abs(r[:, 1] - 0.01 * r[:, 0]).max(), 0.009)
    gap = min(
        abs(p[k + "_tip"].center[1]) - p[k + "_tip"].half[1] - j.travel
        for k, j in (("near", near), ("far", far))
    )
    assert np.isclose(gap, 0.013)
    assert abs(r[:, 1]).max() < gap
    assert np.isclose(np.linalg.norm(r[:, [0, 2]], axis=1).max(), 0.3)
    assert len([v for v in m.parts if v.name.startswith("spoke_")]) == 28
    for q in np.linspace(0, wheel.travel, 73):
        x, y, z, _ = np.linalg.inv(wheel.transform(q)) @ [-0.174, 0, 0.118, 1]
        assert np.isclose(np.hypot(x, z - 0.35), 0.29)
        assert np.isclose(x, -0.174 * np.cos(q) + 0.232 * np.sin(q))
        assert gap - abs(0.01 * x) - 0.009 > 0.001


def test_cicada_cone_and_arrow_clear_mounted_plate():
    m = ra.load("cicada_crossing_button")
    p = {v.name: v for v in m.parts}
    request, turn = m.joints
    assert request.spring and request.travel == 0.005
    assert (
        p["key"].center[1] + p["key"].half[1] + request.travel
        < p["face"].center[1] - p["face"].half[1]
    )
    for v in m.parts:
        if v.link == "turn" and v.name != "axle":
            assert v.center[2] + v.half[2] < p["bearing"].center[2] - p["bearing"].half[2]
            assert v.center[2] > v.half[2]
            assert (
                turn.pivot[1]
                + np.linalg.norm(np.abs(np.subtract(v.center[:2], turn.pivot[:2])) + v.half[:2])
                < 0.048
            )


def test_pennant_sweeps_separate_and_faces_read_forward():
    m = ra.load("pennant_gate_sign")
    p = {v.name: v for v in m.parts}
    lengths = []
    for j in m.joints:
        core = p[j.name + "_core"]
        radius = np.linalg.norm(core.half[:2])
        lengths.append(radius)
        for i in range(4):
            label = p[f"{j.name}_face_{i}"]
            front = (j.transform(i * j.travel / 4) @ [*label.center, 1])[:3]
            np.testing.assert_allclose(front, p[j.name + "_face_0"].center, atol=1e-9)
            assert (
                np.linalg.norm(np.abs(np.subtract(label.center[:2], j.pivot[:2])) + label.half[:2])
                < radius
            )
        for v in m.parts:
            if v.link != "fixed" or abs(v.center[2] - core.center[2]) > v.half[2] + core.half[2]:
                continue
            closest = np.maximum(0, np.abs(np.subtract(v.center[:2], j.pivot[:2])) - v.half[:2])
            assert np.linalg.norm(closest) > radius, v.name
    assert sum(lengths) < np.linalg.norm(np.subtract(m.joints[0].pivot, m.joints[1].pivot))


def test_fjord_hoop_and_placard_stay_above_ground_and_clear_of_controls():
    m = ra.load("fjord_parking_hoop")
    hoop, drive, halt = m.joints
    assert drive.spring and halt.spring
    # Compare every moving contact with the housing and the fixed bearings,
    # also covering the extended front keys.
    for q in np.linspace(0, hoop.travel, 91):
        mat = hoop.transform(q)
        for v in m.parts:
            if v.link != "hoop" or not v.collision:
                continue
            center = (mat @ [*v.center, 1])[:3]
            half = np.abs(mat[:3, :3]) @ v.half
            if v.name.startswith("boss_"):
                half = v.half
            assert center[2] - half[2] > 0.023
            inner = abs(center[0]) - half[0]
            assert abs(center[0]) + half[0] < 0.205
            assert (
                inner > 0.1425 or abs(center[1]) - half[1] > 0.1265 or center[2] - half[2] > 0.12
            ), v.name


def test_violet_guard_cutter_and_cup_clearance():
    from roboassets.originals.violet import shells

    m = ra.load("violet_fabric_shaver")
    p = {v.name: v for v in m.parts}
    cup, cutter, power = m.joints
    meshes = shells(m)
    foil = meshes["foil"][0] + p["foil"].center
    assert len(foil) == 138 * 192
    for k in range(3):
        name = f"knife_{k}"
        xyz = meshes[name][0] + p[name].center
        assert np.linalg.norm((xyz - cutter.pivot)[:, :2], axis=1).max() < 0.034
        assert xyz[:, 2].max() < foil[:, 2].min()
        assert xyz[:, 2].min() > 0.069
    for v in m.parts:
        if v.link != "cup":
            continue
        lo = v.center - v.half - [0, cup.travel, 0]
        hi = v.center + v.half
        for f in m.parts:
            if f.link == "fixed" and f.collision:
                assert (hi < f.center - f.half).any() or (lo > f.center + f.half).any(), (
                    v.name,
                    f.name,
                )
    assert p["power_key"].center[2] - power.travel - p["power_key"].half[2] > 0.069


def test_calder_open_hatch_and_full_basket_clearance():
    m = ra.load("calder_front_loader")
    door, drum, soap, dial, start = m.joints
    assert start.spring
    # Both panels may be open at once, including during a manual turn.
    for p in m.parts:
        if not p.collision:
            continue
        if p.link == "door":
            for q in np.linspace(0, door.travel, 61):
                mat = door.transform(q)
                c = (mat @ [*p.center, 1])[:3]
                h = np.abs(mat[:3, :3]) @ p.half
                assert c[1] + h[1] < -0.296, p.name
                assert c[2] + h[2] < 0.701
        if p.link == "drum":
            far = np.abs(np.subtract(p.center, drum.pivot)) + p.half
            assert np.hypot(far[0], far[2]) < 0.248, p.name
            assert p.center[1] - p.half[1] > -0.256
            assert p.center[1] + p.half[1] < 0.224
        if p.link == "drawer":
            low = p.center - p.half - [0, soap.travel, 0]
            high = p.center + p.half
            for v in m.parts:
                if v.link == "drawer" or not v.collision:
                    continue
                assert (low > v.center + v.half).any() or (high < v.center - v.half).any(), (
                    p.name,
                    v.name,
                )


def test_balsa_clips_clear_rail_and_open_both_gaps():
    m = ra.load("balsa_trouser_hanger")
    p = {v.name: v for v in m.parts}
    hook, left, right = m.joints
    for v in m.parts:
        if v.link == "hook" and v.collision:
            assert v.center[2] - v.half[2] > 0.0615
    for j in (left, right):
        assert j.spring
        pad = p[j.name + "_grip"]
        last = 0
        for q in np.linspace(0, j.travel, 41):
            mat = j.transform(q)
            y = (mat @ [*pad.center, 1])[1]
            half = np.abs(mat[:3, :3]) @ pad.half
            gap = -y - half[1]
            assert gap > last
            last = gap
            for v in m.parts:
                if v.link == j.name and v.collision:
                    c = (mat @ [*v.center, 1])[:3]
                    h = np.abs(mat[:3, :3]) @ v.half
                    assert c[2] - h[2] >= 0
        # Minimum radial distance is invariant around the clip's X axis.
        # The circumscribed radius includes the corners of the box contact.
        for v in m.parts:
            if v.link == j.name and v.collision:
                nearest = np.maximum(0, np.abs(np.subtract(v.center[1:], j.pivot[1:])) - v.half[1:])
                assert np.linalg.norm(nearest) > np.linalg.norm(p["rail"].half[1:])
        assert last > 0.008


def test_haze_tank_draw_and_outlet_clearance():
    m = ra.load("haze_dehumidifier")
    tank, flap, power, target = m.joints
    assert power.spring and target.spring
    for p in m.parts:
        if p.link == "tank":
            lo = p.center - p.half - [0, tank.travel, 0]
            hi = p.center + p.half
            for f in m.parts:
                if f.link != "fixed" or not f.collision:
                    continue
                assert (hi < f.center - f.half).any() or (lo > f.center + f.half).any(), (
                    p.name,
                    f.name,
                )
        if p.link == "flap" and p.name != "shaft":
            assert abs(p.center[0]) + p.half[0] < 0.1335
            for q in np.linspace(0, flap.travel, 80):
                mat = flap.transform(q)
                z = (mat @ [*p.center, 1])[2]
                assert z - (np.abs(mat[:3, :3]) @ p.half)[2] > 0.5285


def test_lupin_telescoping_rails_and_split_clearance():
    from roboassets.originals.lupin import shells

    m = ra.load("lupin_shoe_tree")
    p = {v.name: v for v in m.parts}
    near, far, heel = m.joints
    assert near.spring and far.spring and heel.spring
    for j in range(2):
        rail = p[f"slider_{j}"]
        assert (
            rail.center[0] - rail.half[0] + heel.travel
            < p["bridge"].center[0] + p["bridge"].half[0] - 0.009
        )
        assert rail.center[1:] == p[f"bush_{j}"].center[1:]
    meshes = shells(m)
    for key, s in (("near", -1), ("far", 1)):
        name = key + "_wood"
        v = meshes[name][0] + p[name].center
        assert (v[:, 1] * s).min() > p["web"].half[1]
        assert v[:, 2].min() > -1e-8
    for v in m.parts:
        if v.link == "heel" and v.collision:
            assert v.center[0] - v.half[0] > 0.0765


def test_calyx_loading_openings_and_axial_clearances():
    asset = ra.load("calyx_food_dehydrator")
    lower, upper, timer, power = asset.joints
    assert timer.spring and power.spring
    centres = []
    for joint, bottom, top in [(lower, 0.077, 0.123), (upper, 0.121, 0.167)]:
        members = [p for p in asset.parts if p.link == joint.name]
        assert min(p.center[2] - p.half[2] for p in members) > bottom
        assert max(p.center[2] + p.half[2] for p in members) < top
        rim = next(p for p in members if p.name.endswith("_rim"))
        for angle in np.linspace(0, joint.travel, 60):
            centre = (joint.transform(angle) @ [*rim.center, 1])[:2]
            assert np.linalg.norm(centre - joint.pivot[:2]) > rim.half[0] + 0.0155
        assert np.linalg.norm(centre) > 0.139 + rim.half[0]
        centres.append(centre)
    assert np.linalg.norm(centres[0] - centres[1]) > 0.274


def test_sorbet_scraper_sweep_and_lid_insert_clearance():
    m = ra.load("sorbet_gelato_freezer")
    lid, dasher, recipe, motor = m.joints
    assert recipe.spring and motor.spring
    radius = 0
    for p in m.parts:
        if p.link == "dasher":
            radius = max(
                radius, np.linalg.norm(abs(np.array(p.center[:2]) - dasher.pivot[:2]) + p.half[:2])
            )
            assert p.center[2] + p.half[2] < 0.21
        if p.name in ("axle_cover", "liner", "inset"):
            for angle in np.linspace(0, lid.travel, 70):
                mat = lid.transform(angle)
                assert (mat @ [*p.center, 1])[2] - abs(mat[2, :3]) @ p.half > 0.21
    assert 0.084 < radius < 0.087
    for p in m.parts:
        if p.name.startswith("wall_"):
            assert (
                np.linalg.norm(
                    np.maximum(abs(np.array(p.center[:2]) - dasher.pivot[:2]) - p.half[:2], 0)
                )
                > radius
            )
    np.testing.assert_allclose(dasher.transform(dasher.travel), np.eye(4), atol=1e-12)


def test_hopfen_press_stop_and_guide_clearance():
    m = ra.load("hopfen_crown_capper")
    sled, handle, ram = m.joints
    p = {part.name: part for part in m.parts}
    assert handle.spring and ram.spring
    assert p["sled"].half[0] < 0.0465
    assert p["sled"].half[1] + sled.travel < 0.143
    for q in np.linspace(0, 1, 80):
        tip = handle.transform(q * handle.travel) @ [*handle.handle, 1]
        assert tip[0] - 0.017 > 0.047
        assert tip[2] >= 0.354 - 1e-9
        top = p["crown"].center[2] + p["crown"].half[2]
        gap = p["bell"].center[2] - p["bell"].half[2] - q * ram.travel - top
        assert gap > 0
        assert p["stop"].center[2] - p["stop"].half[2] - q * ram.travel > 0.392
    np.testing.assert_allclose(gap, 0.0003, atol=1e-9)


def test_sloe_prism_and_hinge_clearance():
    s = ra.load("sloe_fruit_refractometer")
    cover, zero, read = s.joints
    assert read.spring and zero.spring
    p = {v.name: v for v in s.parts}
    hinge = p["hinge_1"]
    shutter = p["shutter"]
    # At the inside edge of either ear, even the nearest rim is outside
    # the farthest upper corner's orbit about the shaft.
    x = hinge.center[0] - hinge.half[0]
    reach = np.sqrt(shutter.half[0] ** 2 - x * x)
    assert cover.pivot[1] - shutter.center[1] - reach > np.hypot(
        hinge.half[1], hinge.center[2] + hinge.half[2] - cover.pivot[2]
    )
    for q in np.linspace(0, cover.travel, 100):
        mat = cover.transform(q)
        for part in (shutter, p["seal"], p["thumb"]):
            assert (mat @ [*part.center, 1])[2] - abs(mat[2, :3]) @ part.half > 0.045


def test_zinnia_bearing_and_fence_clearances():
    m = ra.load("zinnia_reflow_plate")
    left, right, dial, key = m.joints
    assert key.spring
    for j in (left, right):
        for p in m.parts:
            if p.link != j.name:
                continue
            assert abs(p.center[0]) - p.half[0] > j.travel
            assert abs(p.center[0]) + p.half[0] < 0.0665
            if "bearing" in p.name or "spacer" in p.name:
                assert abs(p.center[1]) - p.half[1] > 0.056
            else:
                assert p.center[2] - p.half[2] > 0.0933
    for q in np.linspace(0, dial.travel, 60):
        for p in m.parts:
            if p.link == "dial":
                assert (dial.transform(q) @ [*p.center, 1])[1] + p.half[1] < -0.0865


def test_lode_rod_and_stop_clear_the_guide():
    m = ra.load("lode_desoldering_pump")
    pump, trigger = m.joints
    p = {part.name: part for part in m.parts}
    assert trigger.spring and pump.spring
    for q in np.linspace(0, pump.travel, 30):
        rear = (pump.transform(q) @ [*p["stop"].center, 1])[0] - p["stop"].half[0]
        assert rear > p["gland"].center[0] + p["gland"].half[0]
        shaft = (pump.transform(q) @ [*p["shaft"].center, 1])[0]
        assert shaft - p["shaft"].half[0] > -0.05
        assert shaft + p["shaft"].half[0] > 0.041
    assert p["shaft"].half[1] < 0.005
    assert (
        p["release"].center[2] - p["release"].half[2] - trigger.travel
        > p["shaft"].center[2] + p["shaft"].half[2]
    )


def test_joule_impeller_envelope_under_the_guard():
    from roboassets.originals.joule import shells

    m = ra.load("joule_electronic_load")
    fan, current, key = m.joints
    assert key.spring
    np.testing.assert_allclose(fan.transform(fan.travel), np.eye(4), atol=1e-12)
    mesh = shells(m)
    assert len(mesh) == 7
    for v, f, n, _ in mesh.values():
        assert np.max(np.linalg.norm(v[:, :2], axis=1)) < 0.043
        assert np.max(abs(v[:, 2])) < 0.007
        np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1)
        x, y, z = v[f].transpose(1, 0, 2)
        assert np.sum(x * np.cross(y - x, z - x)) > 0
    for p in m.parts:
        if p.link == "fan":
            assert p.center[2] + p.half[2] < 0.0925
            assert p.center[2] - p.half[2] > 0.067
        if p.name.startswith("lug_"):
            assert np.linalg.norm(abs(p.center[:2] - np.array(fan.pivot[:2])) - p.half[:2]) > 0.041
    assert current.travel > np.pi


def test_spar_bend_roots_and_keeper():
    m = ra.load("spar_lead_former")
    west, east, keeper = m.joints
    p = {v.name: v for v in m.parts}
    tips = []
    for j, s in ((west, -1), (east, 1)):
        wire = p[j.name + "_wire"]
        for q in np.linspace(0, j.travel, 61):
            t = j.transform(q)
            np.testing.assert_allclose(
                (t @ [wire.center[0] - s * wire.half[0], 0, 0.056, 1])[:3], j.pivot, atol=1e-10
            )
            grip = p[j.name + "_grip"]
            v = (t @ [*grip.center, 1])[:3]
            h = abs(t[:3, :3]) @ grip.half
            assert s * v[0] - h[0] > 0.013
            assert s * v[0] - h[0] > 0.018 or v[2] - h[2] > 0.06
        tips.append((t @ [wire.center[0] + s * wire.half[0], 0, 0.056, 1])[:3])
    np.testing.assert_allclose(tips[1] - tips[0], [0.026, 0, 0], atol=1e-10)
    assert p["pivot"].half[0] < p["support_1"].center[0] - p["support_1"].half[0]
    for q in np.linspace(0, keeper.travel, 36):
        t = keeper.transform(q)
        assert (t @ [*p["pad"].center, 1])[2] - (abs(t[:3, :3]) @ p["pad"].half)[2] > 0.0594


def test_iota_strip_reaches_every_pocket_and_clears_the_head():
    m = ra.load("iota_component_counter")
    feed, *keys = m.joints
    assert all(j.spring for j in keys)
    p = {v.name: v for v in m.parts}
    assert sum(name.startswith("package_") for name in p) == 9
    for i in range(12):
        pos = feed.transform((i + 0.5) * feed.travel / 12) @ [*p["nest_" + str(i)].center, 1]
        assert abs(pos[0]) < 1e-10
        assert ("vacant_" + str(i) in p) == (i in (2, 6, 9))
    for v in m.parts:
        if v.link == "feed":
            assert abs(v.center[1] + 0.013) + v.half[1] < 0.016
            assert v.center[2] - v.half[2] > 0.0405
            assert v.center[2] + v.half[2] < 0.057


def test_tide_clamp_range_and_slotted_cylinder():
    from roboassets.originals.tide import shells

    m = ra.load("tide_aquarium_feeder")
    shoe, drum, qty, run = m.joints
    p = {v.name: v for v in m.parts}
    assert qty.spring and run.spring
    pad, sole = p["pad"], p["sole"]
    gap = pad.center[0] - pad.half[0] - sole.center[0] - sole.half[0]
    np.testing.assert_allclose([gap, gap - shoe.travel], [0.013, 0.001])
    v, _, n, _ = shells(m)["bin"]
    np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1)
    assert np.all(abs(v[v[:, 2] > 0.029, 1]) > 0.008)
    for x in m.parts:
        if x.link == "drum":
            assert x.center[0] - x.half[0] > 0.0085
    bottom = drum.transform(drum.travel / 2) @ [*p["marker"].center, 1]
    assert bottom[2] < drum.pivot[2] - 0.018


def test_kelp_cartridge_retention_and_valve_clearance():
    m = ra.load("kelp_canister_filter")
    media, prime, pump, inlet, outlet = m.joints
    assert prime.spring and pump.spring
    p = {v.name: v for v in m.parts}
    slide, runner = p["shoe"], p["runner_0"]
    overlap = slide.center[1] + slide.half[1] - media.travel - (runner.center[1] - runner.half[1])
    assert overlap > 0.037
    for v in m.parts:
        if v.link == "media":
            lo = v.center - v.half - [0, media.travel, 0]
            hi = v.center + v.half
            for fixed in m.parts:
                if fixed.link == "fixed" and fixed.collision:
                    assert (hi < fixed.center - fixed.half).any() or (
                        lo > fixed.center + fixed.half
                    ).any(), (v.name, fixed.name)
    for valve in (inlet, outlet):
        h = p[valve.name + "_handle"]
        for q in np.linspace(0, valve.travel, 50):
            mat = valve.transform(q)
            pos = (mat @ [*h.center, 1])[:3]
            r = abs(mat[:3, :3]) @ h.half
            assert abs(pos[0]) - r[0] > 0.039
            assert pos[2] - r[2] > 0.365


def test_shoal_clearance_and_valve_driven_flow():
    m = ra.load("shoal_float_valve")
    (valve,) = m.joints
    for q in np.linspace(0, valve.travel, 50):
        mat = valve.transform(q)
        for p in m.parts:
            if p.link == "valve":
                assert (mat @ [*p.center, 1])[2] - (abs(mat[:3, :3]) @ p.half)[2] > 0.002
    pytest.importorskip("robophysics")
    w = ra.make_world([ra.Place("shoal", ra.load(m.name, fidelity="L2"))], dt=0.001)
    for torque in (0, 0.55, -0.55):
        data = w.step({w.key("shoal.valve", "effort"): torque}, steps=240)
        flow = data[w.key("shoal.flow", "flow")]
        if torque > 0:
            assert flow > 6e-5
        else:
            assert flow == pytest.approx(0, abs=1e-15)
        assert sum(
            data[w.key("shoal." + k, "volume")] for k in ("supply", "basin")
        ) == pytest.approx(0.015)
    assert data[w.key("shoal.basin", "volume")] > 0


def test_mako_pads_and_cursor_clear_the_glass_and_both_posts():
    m = ra.load("mako_magnetic_scraper")
    for slide in m.joints:
        for pad in m.parts:
            if pad.link != slide.name:
                continue
            assert abs(pad.center[1]) - pad.half[1] > 0.004
            assert pad.center[0] - pad.half[0] > -0.1505
            assert pad.center[0] + pad.half[0] + slide.travel < 0.1505
            assert pad.center[2] - pad.half[2] > 0.0315


def test_reef_shield_clearance_and_tube_tangency():
    from roboassets.originals.reef import shells

    m = ra.load("reef_dosing_pump")
    shield, rotor, volume, dose = m.joints
    p = {v.name: v for v in m.parts}
    assert dose.spring and volume.spring
    points, _, n, _ = shells(m)["tube"]
    assert np.isfinite(n).all()
    arcs = points + p["tube"].center
    bore = np.linalg.norm((arcs - rotor.pivot)[:, [0, 2]], axis=1).min()
    assert bore == pytest.approx(0.041)
    for q in np.linspace(0, rotor.travel, 81):
        mat = rotor.transform(q)
        for i in range(3):
            roll = p[f"roller_{i}"]
            x, _, z, _ = mat @ [*roll.center, 1]
            assert np.hypot(x - rotor.pivot[0], z - rotor.pivot[2]) + roll.half[0] == pytest.approx(
                bore
            )
    for q in np.linspace(0, shield.travel, 72):
        mat = shield.transform(q)
        for k in ("window", "frame", "grip"):
            v = p[k]
            pos = (mat @ [*v.center, 1])[:3]
            half = abs(mat[:3, :3]) @ v.half
            assert pos[1] + half[1] < -0.0755
            assert pos[0] + half[0] < 0.034


def test_solstice_setpoint_scale_and_central_display_clearance():
    m = ra.load("solstice_room_thermostat")
    ring, mode = m.joints
    p = {v.name: v for v in m.parts}
    assert mode.spring
    for i in range(13):
        mat = ring.transform(i * ring.travel / 12)
        position = (mat @ [*p["index"].center, 1])[:3]
        for v, r in ((position, 0.046), (p[f"dot_{i}"].center, 0.036)):
            assert np.linalg.norm((np.array(v) - ring.pivot)[[0, 2]]) == pytest.approx(r)
        np.testing.assert_allclose(
            ((position - ring.pivot) / 0.046)[[0, 2]],
            ((np.array(p[f"dot_{i}"].center) - ring.pivot) / 0.036)[[0, 2]],
            atol=1e-9,
        )
    for pad in m.parts:
        if pad.link == "dial" and pad.collision:
            assert (
                np.linalg.norm((np.array(pad.center) - ring.pivot)[[0, 2]])
                - np.linalg.norm(pad.half[[0, 2]])
                > 0.041
            )


def test_boreal_rocker_recess_and_dial_clearance():
    m = ra.load("boreal_sectional_radiator")
    low, boost, timer = m.joints
    p = {v.name: v for v in m.parts}
    for j in (low, boost):
        for q in np.linspace(0, j.travel, 60):
            t = j.transform(q)
            for v in m.parts:
                if v.link != j.name:
                    continue
                c = (t @ [*v.center, 1])[:3]
                h = abs(t[:3, :3]) @ v.half
                assert c[1] + h[1] < -0.0885
                assert c[0] + h[0] < p[j.name + "_pivot_1"].center[0] - 0.002
                assert c[2] - h[2] > 0.306
    assert timer.pivot[2] + p["dial"].half[2] < p["screen"].center[2] - p["screen"].half[2]


def test_cirrus_damper_travel_and_rod_engagement():
    m = ra.load("cirrus_air_diffuser")
    gap, angle = m.joints
    p = {v.name: v for v in m.parts}
    shaft_end = p["rod"].center[1] + p["rod"].half[1]
    assert shaft_end - gap.travel > p["guide"].center[1] - p["guide"].half[1] + 0.008
    assert p["valve"].half[0] < p["liner_1"].center[0] - p["liner_1"].half[0]
    for q in np.linspace(0, angle.travel, 101):
        t = angle.transform(q)
        h = abs(t[:3, :3]) @ p["valve"].half
        assert shaft_end + 0.010 < angle.pivot[1] - h[1]
        assert angle.pivot[1] + h[1] < p["duct"].center[1] + p["duct"].half[1] - 0.006
        assert p["lever"].center[0] - p["lever"].half[0] > p["duct"].half[0]


def test_mistral_float_stops_and_hood_sweep():
    m = ra.load("mistral_table_humidifier")
    cover, level, mist = m.joints
    p = {v.name: v for v in m.parts}
    assert mist.spring
    assert (
        p["bob"].center[2] + level.travel + p["bob"].half[2]
        < p["stop"].center[2] - p["stop"].half[2]
    )
    assert p["bob"].center[2] - p["bob"].half[2] > p["well"].center[2] + p["well"].half[2]
    for q in np.linspace(0, cover.travel, 81):
        t = cover.transform(q)
        for r, z in p["hood"].profile:
            assert (t @ [0, r, z + p["hood"].center[2], 1])[2] > 0.191
        assert (t @ [*p["tab"].center, 1])[2] > 0.197


def test_tamarack_latch_door_pan_and_draft_clearances():
    m = ra.load("tamarack_wood_stove")
    lock, door, air, ash = m.joints
    p = {v.name: v for v in m.parts}
    for q in np.linspace(0, lock.travel, 91):
        t = lock.transform(q)
        for v in (p["catch"], p["button"]):
            c = (t @ [*v.center, 1])[:3]
            h = abs(t[:3, :3]) @ v.half
            assert c[2] - h[2] > p["knob"].center[2] + p["knob"].half[2]
            assert c[1] + h[1] < p["stile_1"].center[1] - p["stile_1"].half[1]
    for q in np.linspace(0, door.travel, 100):
        t = door.transform(q)
        for v in m.parts:
            if v.link != "door":
                continue
            c = (t @ [*v.center, 1])[:3]
            h = abs(t[:3, :3]) @ v.half
            assert c[0] + h[0] < lock.pivot[0] - 0.016
            assert c[1] + h[1] < -0.1785
            assert c[2] + h[2] < p["shutter"].center[2] - p["shutter"].half[2]
            assert c[2] - h[2] > p["apron"].center[2] + p["apron"].half[2]
    assert (
        p["pan"].center[1] - ash.travel + p["pan"].half[1]
        > p["runner_1"].center[1] - p["runner_1"].half[1] + 0.04
    )
    assert p["shutter"].center[0] + air.travel - p["shutter"].half[0] > p["draft_5"].center[0]


def test_argent_gate_clearance_and_objective_extension():
    m = ra.load("argent_photo_enlarger")
    film, focus, timer, light = m.joints
    p = {v.name: v for v in m.parts}
    assert timer.spring and light.spring
    assert p["carrier"].center[2] - p["carrier"].half[2] > p["table"].center[2] + p["table"].half[2]
    assert p["frame"].center[2] + p["frame"].half[2] < p["gate"].center[2] - p["gate"].half[2]
    assert (
        p["carrier"].center[1] + p["carrier"].half[1]
        < p["guide_1"].center[1] - p["guide_1"].half[1]
    )
    assert p["negative"].half[0] - film.travel < -p["gate"].half[0]
    assert p["carrier"].half[0] - film.travel > -0.04
    assert p["tube"].center[2] + p["tube"].half[2] - focus.travel > 0.378
    assert p["knurl"].center[2] + p["knurl"].half[2] < 0.368


def test_sepia_rocker_shell_stays_clear_of_controls_and_pivots():
    from roboassets.originals.sepia import shells

    m = ra.load("sepia_print_rocker")
    tip, strokes, drive = m.joints
    p = {v.name: v for v in m.parts}
    assert strokes.spring and drive.spring
    v, f, n, _ = shells(m)["tray"]
    assert np.isfinite(n).all()
    assert p["pivot_1"].center[0] - p["pivot_1"].half[0] > 0.155
    assert p["pivot_0"].center[0] + p["pivot_0"].half[0] < -0.155
    assert np.abs(v[:, 0]).max() < p["hub_1"].center[0] - p["hub_1"].half[0]
    for q in np.linspace(0, tip.travel, 81):
        t = tip.transform(q)
        z = (v + p["tray"].center) @ t[2, :3] + t[2, 3]
        assert z.min() > p["control"].center[2] + p["control"].half[2] + 0.010


def test_lucida_split_back_seam_and_parked_clip():
    m = ra.load("lucida_contact_frame")
    p = {v.name: v for v in m.parts}
    for s, k, (clip, leaf) in [(-1, "left", m.joints[:2]), (1, "right", m.joints[2:])]:
        t = clip.transform(clip.travel)
        v = p[k + "_tongue"]
        assert (t @ [*v.center, 1])[1] + (abs(t[:3, :3]) @ v.half)[1] < -p[k + "_leaf"].half[1]
        for q in np.linspace(0, leaf.travel, 101):
            t = leaf.transform(q)
            for v in m.parts:
                if v.link != k:
                    continue
                c = (t @ [*v.center, 1])[:3]
                h = abs(t[:3, :3]) @ v.half
                assert s * c[0] - h[0] > 0.00075
                assert c[2] - h[2] > 0.014


def test_halide_paired_spiral_clearance_and_hood_sweep():
    from roboassets.originals.halide import shells

    m = ra.load("halide_spiral_tank")
    lid, reel = m.joints
    p = {v.name: v for v in m.parts}
    for v, f, n, _ in shells(m).values():
        assert np.isfinite(n).all()
        assert np.linalg.norm(v[:, :2], axis=1).max() < 0.053
        edges = np.stack((f, np.roll(f, -1, axis=1)), axis=2).reshape(-1, 2)
        assert sorted(map(tuple, edges)) == sorted(map(tuple, edges[:, ::-1]))
    assert p["spiral_1"].center[2] - p["spiral_0"].center[2] - 0.005 == pytest.approx(0.035)
    for q in np.linspace(0, reel.travel, 91):
        t = reel.transform(q)
        c = p["entry_1"]
        assert np.linalg.norm((t @ [*(np.array(c.center) + c.half), 1])[:2]) < 0.058
        r = lid.transform(q * lid.travel / reel.travel)
        assert (r @ [0, 0.0695, 0.121, 1])[2] > 0.120


def test_dorian_patch_registration_and_probe_clearance():
    m = ra.load("dorian_densitometer")
    index, head, zero, read = m.joints
    p = {v.name: v for v in m.parts}
    assert read.spring and zero.spring
    probe = p["glass"]
    for i in range(10):
        t = index.transform(i * index.travel / 10)
        swatch = p[f"sample_{i}"]
        np.testing.assert_allclose((t @ [*swatch.center, 1])[:2], probe.center[:2], atol=1e-9)
        gap = probe.center[2] - head.travel - probe.half[2] - swatch.center[2] - swatch.half[2]
        assert gap == pytest.approx(0.0002)
        gray = swatch.finish.rgb[0] / 255
        density = -np.log10(((gray + 0.055) / 1.055) ** 2.4)
        assert density == pytest.approx(i / 5, abs=0.012)
    for v in (p["bed"], p["arm"]):
        assert v.center[1] - v.half[1] > p["guide_0"].center[1] + p["guide_0"].half[1]
        assert v.center[1] + v.half[1] < p["guide_1"].center[1] - p["guide_1"].half[1]


def test_pace_chuck_throw_and_valve_clearance():
    m = ra.load("pace_cycle_inflator")
    cam, *keys = m.joints
    p = {v.name: v for v in m.parts}
    assert all(key.spring for key in keys)
    assert cam.pivot[0] + p["cam"].half[0] < p["chuck"].center[0] - p["chuck"].half[0]
    assert cam.pivot[2] - p["cam"].half[2] > p["port"].center[2] + p["port"].half[2]
    for q in np.linspace(0, cam.travel, 61):
        t = cam.transform(q)
        for v in [p["lever"], p["thumb"]]:
            c = (t @ [*v.center, 1])[:3]
            h = abs(t[:3, :3]) @ v.half
            assert c[2] - h[2] > p["port"].center[2] + p["port"].half[2]
            assert c[0] + h[0] < p["chuck"].center[0] - p["chuck"].half[0]


def test_lark_strike_tangent_bar_fit_and_spring_return():
    m = ra.load("lark_cycle_bell")
    clamp, hammer = m.joints
    p = {v.name: v for v in m.parts}
    for q in np.linspace(0, clamp.travel, 31):
        gap = p["liner"].center[2] - p["liner"].half[2] - p["pad"].center[2] - p["pad"].half[2] - q
        assert gap == pytest.approx(0.032 - q)
        assert p["post_1"].center[0] - p["post_1"].half[0] > gap / 2
        assert (
            p["slider_1"].center[2] + q + p["slider_1"].half[2]
            < p["post_1"].center[2] - p["post_1"].half[2]
        )
    for q in np.linspace(0, hammer.travel, 101):
        t = hammer.transform(q)
        c = (t @ [*p["knock"].center, 1])[:3]
        assert 0.061 < c[2] < 0.067
        gap = c[0] - p["knock"].half[0] - p["dome"].size[0]
        assert gap >= -1e-12
    assert gap == pytest.approx(0)
    pytest.importorskip("robophysics")
    w = ra.make_world([ra.Place("bell", m)], dt=0.002)
    torque = w.key("bell.hammer", "effort")
    position = w.key("bell.hammer", "q")
    assert w.step({torque: 0.12}, steps=90)[position] == pytest.approx(hammer.travel)
    assert w.step({torque: 0}, steps=100)[position] < 0.001


def test_spica_lever_clearance_and_offset_scale():
    m = ra.load("spica_spoke_gauge")
    (j,) = m.joints
    p = {v.name: v for v in m.parts}
    assert j.spring
    for q in np.linspace(0, j.travel, 101):
        t = j.transform(q)
        c = (t @ [*p["roller"].center, 1])[:3]
        gap = c[1] - p["roller"].half[1] - (p["anchor_1"].center[1] + p["anchor_1"].half[1])
        assert gap * 1000 == pytest.approx(-4 + 40 * np.sin(q) + 37 * (1 - np.cos(q)))
        v = p["handle"]
        assert (t @ [*v.center, 1])[1] + (abs(t[:3, :3]) @ v.half)[1] < 0.0606
    for i in range(6):
        tip = (j.transform(i * j.travel / 5) @ [*p["tip"].center, 1])[:2] - j.pivot[:2]
        tick = np.subtract(p[f"tick_{i}"].center, j.pivot)[:2]
        np.testing.assert_allclose(tip / 0.072, tick / 0.075, atol=1e-8)


def test_altair_fresnel_lens_sweep_and_roller_clearance():
    from roboassets.originals.altair import shells

    m = ra.load("altair_dynamo_light")
    power, spin, aim = m.joints
    p = {v.name: v for v in m.parts}
    assert (
        p["switch"].center[2] + power.travel + p["switch"].half[2]
        < p["badge"].center[2] - p["badge"].half[2]
    )
    assert p["roller"].center[2] - p["roller"].half[2] > p["neck"].center[2] + p["neck"].half[2]
    assert spin.travel == pytest.approx(2 * np.pi)
    for k, (v, f, n, _) in shells(m).items():
        assert len(f) > len(v)
        pts = v + p[k].center
        assert np.isfinite(n).all()
        assert pts[:, 0].min() > p["bearing"].center[0] + p["bearing"].half[0]
        for q in np.linspace(0, aim.travel, 61):
            t = aim.transform(q)
            assert (pts @ t[2, :3] + t[2, 3]).min() > 0.013


def test_orion_crank_clearance_and_drag_limits():
    m = ra.load("orion_hand_cycle")
    crank, drag, mode, brake = m.joints
    p = {v.name: v for v in m.parts}
    assert mode.spring and brake.spring
    assert (
        p["slider"].center[1] + drag.travel + p["slider"].half[1]
        < p["track"].center[1] + p["track"].half[1]
    )
    for q in np.linspace(0, crank.travel, 201):
        t = crank.transform(q)
        a, b = [(t @ [*p[f"grip_{i}"].center, 1])[:3] for i in (0, 1)]
        np.testing.assert_allclose((a + b) / 2, crank.pivot, atol=1e-9)
        for i in (0, 1):
            arm = p[f"arm_{i}"]
            assert (
                abs(arm.center[0]) - arm.half[0]
                > abs(p[f"cap_{i}"].center[0]) + p[f"cap_{i}"].half[0]
            )
            guard = p[f"guard_{i}_0"]
            c = (t @ [*guard.center, 1])[:3]
            assert c[2] - guard.half[2] > 0.042
