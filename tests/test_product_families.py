"""Functional checks for the dimensioned products and mechanisms."""

import csv
import io
from collections import defaultdict
from importlib.metadata import version
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets import workbench
from roboassets.robots.bodywork import casings, skin
from roboassets.series import MODULES, RECIPES
from roboassets.solids import body_frame
from roboassets.stock import _design
from roboassets.surfaces import loft


def test_repeated_layouts_match_the_published_review():
    # Use the release definition of a layout. Captures compare the measured
    # surface occupancy, since they all have a simple box for dynamics.
    from examples.audit_catalog import geometry

    audit = Path(__file__).parents[1] / "docs" / f"quality-{version('roboassets')}.zip"
    with ZipFile(audit) as archive:
        pairs = csv.DictReader(io.StringIO(archive.read("similar.csv").decode()))
        reviewed = {
            tuple(sorted((row["first"], row["second"])))
            for row in pairs
            if float(row["max_normalized_delta"]) == 0
        }
    layouts = defaultdict(list)
    for template in ra.designs():
        model = ra.load(template.default_id)
        _, _, shape, coordinates = geometry(model)
        layouts[shape, tuple(coordinates)].append(model.name)
    repeated = {pair for group in layouts.values() for pair in combinations(sorted(group), 2)}
    assert repeated == reviewed


def test_single_surfaces_use_the_authored_shape():
    from examples.audit_catalog import geometry, neighbors

    # A slab, spring and fruit all have one visible record. Two KALAS
    # finishes should match, unlike their unrelated neighbours.
    groups = defaultdict(list)
    for name in (
        "cutting_board",
        "pbr_compression_spring",
        "pbr_banana",
        "pbr_potato",
        "pbr_sweet_potato",
        "ikea_00461379",
        "ikea_50620093",
    ):
        _, _, layout, coordinates = geometry(ra.load(name))
        groups[layout].append((name, coordinates))
    assert list(neighbors(groups)) == [("ikea_00461379", "ikea_50620093", 0.0)]
    review = Path(__file__).parents[1] / "docs" / "reviews" / "single-surfaces.csv"
    with review.open(encoding="utf8") as stream:
        checked = {r["id"]: r for r in csv.DictReader(stream)}
    audit = review.parents[1] / f"quality-{version('roboassets')}.zip"
    found = defaultdict(dict)
    with ZipFile(audit) as archive:
        for pair in csv.DictReader(io.StringIO(archive.read("similar.csv").decode())):
            a, b = pair["first"], pair["second"]
            if a in checked or b in checked:
                found[a][b] = found[b][a] = float(pair["max_normalized_delta"])
    assert (len(checked), len(found)) == (62, 34)
    for key, row in checked.items():
        assert row["current_peers"] == "|".join(sorted(found[key]))
        assert row["finding"]
        if found[key]:
            assert float(row["max_normalized_delta"]) == max(found[key].values())


def test_distinct_designs_and_action_tags():
    count = 0
    originals = set()
    for series in (RECIPES, MODULES):
        for family in series.facets:
            entries = ra.search(family=family)
            designs = ra.designs(family=family)
            assert len(entries) == sum(5 if t.widths_mm else 1 for t in designs)
            for entry in entries:
                if entry.name != ra.design_for(entry.name).default_id:
                    continue
                model = ra.load(entry.name)
                # An original can share a catalog family with a series without
                # being a width preset of one of its recipes.
                if entry.name in series:
                    count += 1
                    if family not in series.vessels:
                        assert set(_design(series[entry.name]).materials) == set(entry.materials)
                else:
                    design = workbench.INDEX[entry.name]
                    assert design.family == family and design.materials == entry.materials
                    originals.add(entry.name)
                assert model.sites
                assert {action for site in model.sites for action in site.actions} <= set(
                    entry.interactions
                ), entry.name
                if entry.motion == "free":
                    assert {"grasp_left", "grasp_right"} <= {s.name for s in model.sites}
                assert set(entry.mechanisms) == {
                    "hinge" if j.pivot else "slide" for j in model.joints
                }
    assert count == 940
    assert originals == {
        d.name
        for d in workbench.ORIGINALS
        if d.family in RECIPES.facets or d.family in MODULES.facets
    }


def test_castle_arch_clearance():
    """Every playset has an unobstructed 18 × 16 mm path through its L1 gate."""
    for design in ra.designs(family="toy_castles"):
        for width in (*design.widths_mm, 191):
            model = ra.create(design.key, width_mm=width, fidelity="L1")
            assert model.compound
            height = model.bounds[1, 2]
            floor = height * 0.1
            for part in model.parts:
                if not part.visible or abs(part.center[0]) >= part.half[0] + 0.009:
                    continue
                bottom = part.center[2] - part.half[2]
                top = part.center[2] + part.half[2]
                assert top <= floor or bottom >= floor + 0.016, (model.name, part.name)


@pytest.mark.parametrize("steps", [2, 5])
def test_closed_loft_at_intermediate_width(steps):
    trimesh = pytest.importorskip("trimesh")
    model = ra.create("classroom_projector", width_mm=163)
    surfaces = casings(model.name)
    part = next(p for p in model.parts if p.name == "grip")
    shape = skin(part, surfaces["grip"])
    assert shape.sections
    vertices, faces, normals = loft(shape.sections, steps)
    np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1.0)
    mesh = trimesh.Trimesh(vertices, faces)
    assert mesh.is_volume
    np.testing.assert_allclose(mesh.extents, part.size)
    larger = ra.customize(model, scale=1.25)
    part = next(p for p in larger.parts if p.name == "grip")
    scaled = skin(part, casings(larger.name)["grip"])
    np.testing.assert_allclose(scaled.sections, np.asarray(shape.sections) * 1.25)


def test_loft_rejects_folded_sections():
    ring = (0, 1, 1, 0.15, 0, 0)
    with pytest.raises(ValueError, match="section"):
        loft((ring, ring))


def test_calculator_keys_match_their_printed_legends():
    for entry in ra.search(family="desktop_calculators"):
        model = ra.load(entry.name)
        printed = {m.part: m.text for m in model.markings if m.part.startswith("key_")}
        keys = {s.name: s.part for s in model.sites if "press" in s.actions}
        assert len(keys) == len(printed) == RECIPES[entry.name].feature * 4
        assert set(keys.values()) == printed.keys()
        assert printed[keys["press_decimal"]] == "."
        assert printed[keys["press_equals"]] == "="
        if entry.name.startswith("accounting_"):
            assert printed[keys["press_tax_in"]] == "TAX+"
            assert "sin" not in printed.values()


def test_keypad_sites_match_their_legends():
    for entry in ra.search(family="keypads"):
        model = ra.load(entry.name)
        targets = {s.part for s in model.sites if "press" in s.actions}
        labels = {m.part: m.text for m in model.markings if m.part != "readout"}
        assert targets == labels.keys()
        assert len(targets) == len(set(labels.values()))
        assert len(targets) >= 12
        if entry.name.startswith("pin_pad"):
            assert set("0123456789") | {"OK", "CLR", "DEL"} <= set(labels.values())


def test_intermediate_press_has_return_spring():
    press = ra.create("date_imprinter", width_mm=157, fidelity="L2")
    assert press.behavior == "spring_press"
    assert ra.ggg.loads(ra.ggg.dumps(press, inline=True)) == press


def test_mechanisms_hold_at_rest():
    pytest.importorskip("robophysics")
    for name, (line, _) in MODULES.aliases.items():
        if line.family not in MODULES.facets or line.motion != "articulated":
            continue
        model = ra.load(name)
        world = ra.make_world([ra.Place("unit", model)])
        state = world.step(steps=45)
        for joint in model.joints:
            assert state[world.key(f"unit.{joint.name}", "q")] == pytest.approx(0, abs=1e-7), name


@pytest.mark.parametrize("width", [0, 0.04], ids=["empty", "40mm_billet"])
def test_vise_closes_at_contact(width):
    pytest.importorskip("robophysics")
    for entry in ra.search(family="bench_vises"):
        model = ra.load(entry.name)
        _, depth, height = np.ptp(model.bounds, axis=0)
        vise = ra.Place("vise", model)
        points = vise.interaction_points()
        fixed = points["fixed_face"]
        assert points["moving_face"][0] - fixed[0] == pytest.approx(model.joints[0].travel)
        assembly = [vise]
        if width:
            # Start a millimetre away from the fixed pad. The movable jaw must
            # push the workpiece home and stop before reaching its travel limit.
            part = ra.Part(
                "billet",
                (0, 0, 0.33 * height),
                (width, 0.46 * depth, 0.66 * height),
                ra.Finish((69, 91, 106)),
                "body",
                0.19,
            )
            x = fixed[0] + width / 2
            assembly.append(
                ra.Place("blank", ra.Asset("blank", [part]), (x + 0.001, 0, points["bed"][2]))
            )
        world = ra.make_world(assembly, dt=0.002)
        state = world.step({world.key("vise.clamp", "effort"): 3.2}, steps=250)
        closed = vise.interaction_points(world)
        np.testing.assert_allclose(closed["fixed_face"], fixed, atol=1e-8)
        np.testing.assert_allclose(
            closed["moving_face"] - fixed, [width, 0, 0], atol=0.0001, err_msg=entry.name
        )
        if width:
            assert state[world.key("blank.body", "position")][0] == pytest.approx(x, abs=0.0001)


def _overlap(a, b, shift, reverse=False):
    def boxes(model):
        parts = [p for p in model.parts if p.visible]
        return np.array([p.center for p in parts]), np.array([p.half for p in parts])

    loc, extent = boxes(a)
    base, half = boxes(b)
    if reverse:
        loc[:, :2] *= -1
    depth = extent[:, None] + half - np.abs(loc[:, None] + shift - base)
    return np.min(depth, axis=2).max()


def _matching_pairs(pins, sockets):
    def lines(family):
        return {line.detail: line for line in RECIPES.lines.values() if line.family == family}

    male, female = lines(pins), lines(sockets)
    assert male.keys() == female.keys() == set(range(2, 8))
    for count, insert in male.items():
        receiver = female[count]
        assert insert.widths == receiver.widths
        yield insert, receiver


def _seated_height(key, base):
    shoulder = next(p for p in key.parts if p.name == "grip")
    return base.bounds[1, 2] - (shoulder.center[2] - shoulder.half[2])


PAIRS = [("dowel_arrays", "dowel_sockets"), ("keyway_plugs", "keyway_beds")]


@pytest.mark.parametrize(("pins", "sockets"), PAIRS)
def test_matching_pairs(pins, sockets):
    """Sweep every supported width, including intermediate, nonstock sizes."""
    for insert, receiver in _matching_pairs(pins, sockets):
        for width in range(insert.widths[0], insert.widths[-1] + 1):
            key = ra.create(insert.name, width_mm=width, fidelity="L1")
            base = ra.create(receiver.name, width_mm=width, fidelity="L1")
            assert key.compound and base.compound
            shift = _seated_height(key, base)
            pose = (0, 0, shift)
            assert 0 < shift < base.bounds[1, 2]
            assert _overlap(key, base, pose) == pytest.approx(0, abs=1e-10)
            if pins == "keyway_plugs":
                assert _overlap(key, base, pose, reverse=True) > 0.0005
            else:
                assert _overlap(key, base, (0.001, 0, shift)) > 0.00049


@pytest.mark.parametrize(("pins", "sockets"), PAIRS)
def test_gravity_insertion_and_rejection(pins, sockets):
    """Drop each insert onto its unrestrained partner from 3 mm above the rim."""
    pytest.importorskip("robophysics")
    for insert, receiver in _matching_pairs(pins, sockets):
        key = ra.create(insert.name, width_mm=insert.middle, fidelity="L1")
        base = ra.create(receiver.name, width_mm=receiver.middle, fidelity="L1")
        seated = _seated_height(key, base)
        local, _ = body_frame(key)
        offset, yaw = (0.001, 0) if pins == "dowel_arrays" else (0, np.pi)
        for dx, angle in [(0, 0), (offset, yaw)]:
            start = (dx, 0, base.bounds[1, 2] + 0.003)
            pair = [ra.Place("base", base), ra.Place("key", key, start, angle)]
            world = ra.make_world(pair, dt=0.002)
            state = world.step(steps=150)
            height = state[world.key("key.body", "position")][2] - local[2, 3]
            if dx or angle:
                # A reversed plug can tilt into the bed, but never fully seat.
                assert height > seated + 0.002, key.name
            else:
                assert height == pytest.approx(seated, abs=0.0002), key.name
