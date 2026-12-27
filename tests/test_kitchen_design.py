"""The Studio preview and physics builder consume the same authored kitchens."""

import json
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import pytest
from test_environments import _boxes, _intersects
from test_home_kitchen import _fixture_sweeps

import roboassets as ra
from roboassets.kitchen_design import _ROLES, FINISHES, SIZES, TEMPLATES, VARIATIONS, _layout

ROOT = Path(__file__).resolve().parents[1]
PLANS = len(SIZES) * len(TEMPLATES)


def test_recipe_space():
    # Every geometry gets every palette exactly once, without counting seed labels.
    assert VARIATIONS == 276480
    for i in range(PLANS):
        palettes = set()
        for seed in range(i, VARIATIONS, PLANS):
            r = ra.kitchen_recipe(seed)
            assert (r["template"], r["size"]) == (
                TEMPLATES[i % len(TEMPLATES)],
                SIZES[i // len(TEMPLATES)],
            )
            palettes.add(tuple(r["finishes"].values()))
        assert len(palettes) == VARIATIONS // PLANS


@pytest.mark.parametrize("seed", range(PLANS))
def test_design(seed):
    room = ra.kitchen(seed)
    assert room.aisle >= 1.2192
    assert room.recipe() == ra.kitchen_recipe(seed)
    by_name = {p.name: p for p in room.places}
    assert len(by_name) == len(room.places)
    assert {
        "mobile_panda",
        "oven",
        "sink",
        "dishwasher",
        "vent_hood",
        "wall_cabinet",
    } <= by_name.keys()
    assert sum(name.startswith("refrigerator_") for name in by_name) == 1
    boxes = {name: _boxes(p) for name, p in by_name.items()}
    for a, b in combinations(boxes, 2):
        assert not _intersects(boxes[a], boxes[b]), (seed, a, b)
    _fixture_sweeps(room.places, doors_only=False)
    assert by_name["oven"].asset.bounds[1, 0] - by_name["oven"].asset.bounds[0, 0] == pytest.approx(
        0.762
    )
    assert by_name["cabinet"].bounds[1, 2] == pytest.approx(0.9144)
    with ZipFile(ROOT / "studio/public/kitchens.zip") as archive:
        manifest = json.loads(archive.read("index.json"))
    plan = manifest["plans"][seed]
    assert plan["template"] == room.template and plan["size"] == room.size
    base, _ = _layout(room.template, SIZES.index(room.size))
    for row, p, source in zip(plan["rows"], room.places, base, strict=True):
        model = manifest["models"][row["model"]]
        assert (row["name"], tuple(row["center"]), row["yaw"]) == (p.name, p.center, p.yaw)
        assert model["name"] == p.asset.name
        assert model["slots"] == {
            b.name: _ROLES[b.finish] for b in source.asset.parts if b.finish in _ROLES
        }
        for part in p.asset.parts:
            if part.name in model["slots"]:
                role = model["slots"][part.name]
                assert part.finish == FINISHES[role][room.finishes[role]]


def test_pinned_recipe_and_native_layout(tmp_path):
    k = ra.kitchen(
        121,
        template="wet_island",
        size="generous",
        finishes={"fronts": "navy", "hardware": "black"},
    )
    assert ra.kitchen(**json.loads(json.dumps(k.recipe()))) == k
    assert k.finishes["fronts"] == "navy"
    assert k.finishes["hardware"] == "black"
    assert ra.kitchen(121).finishes != k.finishes
    path = tmp_path / "kitchen.zip"
    ra.save_layout(path, "kitchen", k.places)
    with ZipFile(path) as z:
        rows = json.loads(z.read("index.json"))["sets"]["kitchen"]
        for p, row in zip(k.places, rows, strict=True):
            stem = "objects/" + row["asset"]
            src = (
                stem + ".ggg"
                if stem + ".ggg" in z.namelist()
                else stem + "/" + row["sha256"] + ".ggg"
            )
            assert ra.ggg.loads(z.read(src)) == ra.bind_dynamics(p.asset)


@pytest.mark.parametrize(
    "options",
    [
        {"seed": -1},
        {"seed": VARIATIONS},
        {"template": "bogus"},
        {"size": "xs"},
        {"finishes": {"counter": "bad"}},
        {"finishes": {"missing": "cream"}},
    ],
)
def test_reject_invalid_recipes(options):
    with pytest.raises(ValueError):
        ra.kitchen(**options)
