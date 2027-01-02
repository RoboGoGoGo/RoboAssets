"""Reproducible mesh screen for the isolated level grasp used by Studio."""

import csv
import json
from collections import Counter
from itertools import product

import numpy as np
import pytest

import roboassets as ra
from examples import screen_pad_clearance as pads


def plane(x, base=0, top=60):
    return [(x, y, z) for y, z in product((-15, 15), (base, top))]


def slab(*surfaces):
    vertices = np.array(surfaces, dtype=float).reshape(-1, 3)
    faces = np.array([[0, 1, 2], [1, 2, 3]]) + np.arange(len(surfaces))[:, None, None] * 4
    return vertices, faces.reshape(-1, 3)


def sites(r=32, height=29.5):
    return np.array([[-r, 0, height], [r, 0, height]])


def test_both_pads_and_table_in_any_horizontal_direction():
    vertices, faces = slab(plane(-32), plane(32))
    expected = {
        "result": "aligned",
        "floor_gap_mm": 23.5,
        "approach_mm": 85,
        "left_offset_mm": 0,
        "right_offset_mm": 0,
    }
    assert pads.measure(vertices, faces, sites()) == expected
    yaw = np.array([[0.6, 0.8, 0], [-0.8, 0.6, 0], [0, 0, 1]])
    shift = [12, 17, -70]
    assert pads.measure(vertices @ yaw + shift, faces, sites()[::-1] @ yaw + shift) == expected
    bad = pads.measure(vertices, faces, sites(height=5))
    assert bad["result"] == "below_support" and bad["floor_gap_mm"] == -1
    assert bad["approach_mm"] is None
    assert pads.measure(vertices, faces, sites(height=6))["result"] == "aligned"
    assert pads.measure(vertices, faces, sites(r=30))["result"] == "early"
    assert pads.measure(vertices, faces, sites(r=34))["result"] == "late"
    assert pads.measure(vertices, faces, sites(r=42.5))["result"] == "no_margin"
    assert pads.measure(vertices, faces, sites(height=80))["result"] == "no_face"
    for pair in [sites(43), sites(0), [[0, 0, 0], [42, 0, 2]], sites(np.nan)]:
        with pytest.raises(ValueError):
            pads.measure(vertices, faces, pair)


@pytest.mark.parametrize("sign", [-1, 1])
def test_handle_above_contacts_and_backing_block(sign):
    # A lip crosses the descent even though no vertex is in the pad footprint.
    lip = [(sign * x, y, 65) for x, y in product((30, 51), (-15, 15))]
    sides = [plane(-32), plane(32)]
    assert pads.measure(*slab(*sides, lip), sites())["result"] == "blocked"
    # 44 - 10 (pad and support) - 0.5 (free margin) on each side.
    row = pads.measure(*slab(*sides, plane(44 * sign, 45)), sites())
    assert row["result"] == "aligned" and row["approach_mm"] == 67
    assert pads.measure(*slab(*sides, plane(43 * sign, 45)), sites())["approach_mm"] == 65
    assert pads.measure(*slab(*sides, plane(42.99 * sign, 45)), sites())["result"] == "blocked"


def test_hit_while_closing_retries_inside_the_handle():
    # Open descent clears x=39, but then the closing finger hits it before x=20.
    row = pads.measure(*slab(plane(-20), plane(20), plane(39)), sites(r=20))
    assert row["result"] == "aligned" and row["approach_mm"] == 57
    assert row["left_offset_mm"] == row["right_offset_mm"] == 0
    # A second jaw touching nothing cannot be replaced with the opposite jaw's face.
    assert pads.measure(*slab(plane(-20)), sites(r=20))["result"] == "no_face"


def test_interval_skipping_agrees_with_exhaustive_search():
    rng = np.random.default_rng(81)
    for _ in range(200):
        start = rng.uniform(-50, 55, size=27)
        forbidden = np.column_stack((start, start + rng.uniform(0, 25, len(start))))
        minimum = rng.uniform(1, 85)
        maximum = rng.uniform(minimum, 85)
        grid = np.arange(851) / 10
        grid = grid[(grid >= minimum + 1) & (grid <= maximum)]
        for left, right in forbidden:
            grid = grid[(grid / 2 <= left) | (grid / 2 >= right)]
        assert pads._widest(forbidden, minimum, maximum) == (max(grid) if len(grid) else None)


def test_real_camping_mug_clears_the_handle_only_after_rotating():
    pytest.importorskip("trimesh")
    from roboassets.exchange import _glb

    name = "pbr_camping_mug"
    data = _glb(ra.simulation_asset(name))
    stock = ra.ParallelGrip().bind(ra.load(name))
    info = ra.model_info(name)
    result = pads.screen_glb(data, info)
    assert result["result"] == "aligned" and result["approach_mm"] == 85
    info["grip_points_mm"] = np.array([stock.left, stock.right]) * 1000
    assert pads.screen_glb(data, info)["result"] == "blocked"


def test_report_and_lookup_cover_the_whole_measured_pool():
    names = pads.candidates()
    with pads.REPORT.open() as stream:
        rows = list(csv.DictReader(stream))
    index = json.loads(pads.INDEX.read_text())
    assert set(index) == {"stock", "specimens"}
    assert len(names) == len(rows) == sum(map(len, index.values()))
    assert Counter(r["scope"] for r in rows) == {
        "active": 3682,
        "review": 153,
        "grid": 336,
        "preview": 45,
        "specimen": 93,
    }
    for row in rows:
        name = row["model"]
        specimen = row["scope"] == "specimen"
        key = "specimen/" + name if specimen else name
        food = names.pop(key)
        assert row["type"] == (food or ra.object_type(name))
        assert row["scope"] == ("specimen" if specimen else ra.catalog_status(name))
        value = index["specimens" if specimen else "stock"][name]
        if row["result"] == "aligned":
            assert value == float(row["approach_mm"])
            assert float(row["span_mm"]) + 0.999 <= value <= 85
            assert float(row["floor_gap_mm"]) >= -0.001
            assert abs(float(row["left_offset_mm"])) <= 1
            assert abs(float(row["right_offset_mm"])) <= 1
        else:
            assert value == row["result"]
        assert len(bytes.fromhex(row["glb_sha256"])) == 32
    assert not names


def test_search_variants_and_approach_lookup_are_consistent():
    stock = json.loads(pads.INDEX.read_text())["stock"]
    measured = {k for k, value in stock.items() if isinstance(value, (int, float))}
    assert len(measured) == 2798
    assert {e.name for e in ra.search(clear_pad_path=True)} == measured
    assert sum(ra.pad_opening_mm(k) < 85 for k in measured) == 93
    limits = {"scope": "active", "max_size_mm": (300,) * 3, "max_mass_g": 500, "grasp_mm": (0, 85)}
    filtered = ra.search(**limits, clear_pad_path=True)
    assert len(filtered) == 1959
    assert filtered == tuple(e for e in ra.search(**limits) if e.name in measured)
    assert len(ra.list_object_types(**limits, clear_pad_path=True)) == 384
    assert ra.pad_opening_mm("berry_strainer_165mm") == 8.8
    assert ra.pad_opening_mm("pbr_camping_mug") == 85
    assert ra.pad_opening_mm("pbr_havstulpan_pizza_cutter") is None
    assert ra.pad_opening_mm("unknown") is None
    assert ra.variants_for("pizza_wheel", clear_pad_path=True) == ("pizza_wheel", "ikea_20578260")
    assert len(ra.variants_for("tomato", clear_pad_path=True)) == 11
    assert ra.pad_opening_mm("cherry", specimen=True) == 85
    assert not ra.variants_for("broccoli", clear_pad_path=True)
    assert len(ra.variants_for("broccoli", grasp_mm=(0, 85))) == 3
    assert not ra.alternatives("broccoli", clear_pad_path=True)
    with pytest.raises(ValueError, match="boolean"):
        ra.search(clear_pad_path="yes")
    with pytest.raises(ValueError, match="boolean"):
        ra.pad_opening_mm("cherry", specimen=1)


def test_kitchen_sampler_keeps_existing_pins_and_uses_the_correct_mesh():
    kitchen = ra.kitchen_recipe(seed=706812)
    plain = ra.kitchen_variants(kitchen)
    filtered = ra.kitchen_variants(kitchen, clear_pad_path=True)
    assert len(filtered) < len(plain)
    assert filtered["cortado_mug"] == ra.variants_for("mug", clear_pad_path=True)
    options = ra.kitchen_options(**kitchen)
    for slot, choices in plain.items():
        fruit = bool(options[slot]["specimens"])
        assert filtered.get(slot, ()) == tuple(
            k for k in choices if ra.pad_opening_mm(k, specimen=fruit)
        )
    blocked = next(slot for slot in plain if slot not in filtered)
    with pytest.raises(ValueError, match="No compatible"):
        ra.sample_variants(kitchen, seed=9, slots=[blocked], clear_pad_path=True)
    fixed = ra.sample_variants(kitchen, seed=9, slots=[blocked])
    choice = ra.sample_variants(fixed, seed=27, clear_pad_path=True)
    for field in ("produce", "swaps"):
        for slot, key in choice.get(field, {}).items():
            if slot in fixed.get(field, {}):
                assert key == fixed[field][slot]
            else:
                assert key in filtered[slot]
    assert choice == ra.sample_variants(fixed, seed=27, clear_pad_path=True)


def test_cli_list_clear_pad_path(capsys, monkeypatch):
    import sys

    from roboassets.__main__ import main

    monkeypatch.setattr(
        sys, "argv", ["roboassets", "list", "--object-type", "pizza_wheel", "--clear-pad-path"]
    )
    main()
    assert {line.split("\t")[0] for line in capsys.readouterr().out.splitlines()} == {
        "pizza_wheel",
        "ikea_20578260",
    }
