"""The Studio preview and physics builder consume the same authored kitchens."""

import json
from itertools import combinations, pairwise
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest
from test_environments import _boxes, _intersects
from test_home_kitchen import _fixture_sweeps, _hits, _obstacles

import roboassets as ra
from roboassets.kitchen_design import (
    _ROLES,
    FINISHES,
    ORDER,
    ROOM_ROBOTS,
    SIZES,
    STOCK,
    TEMPLATES,
    VARIATIONS,
    _arrange,
    _layout,
    contents,
    mug_route,
    park_robot,
    plan_seed,
    slots,
)
from roboassets.kitchen_plans import PLANS as SCHEDULES

ROOT = Path(__file__).resolve().parents[1]
PLANS = len(SIZES) * len(TEMPLATES)


def test_recipe_space():
    # Every geometry gets every palette exactly once, without counting seed labels.
    assert len(TEMPLATES) == 30 and PLANS == 150 and len(set(ORDER)) == PLANS
    assert VARIATIONS == 1728000
    assert ra.kitchen_recipe(18279)["template"] == "peninsula"
    seeds = bytearray(VARIATIONS)
    for i, (template, index) in enumerate(ORDER):
        palettes = set()
        for cycle in range(VARIATIONS // PLANS):
            seed = plan_seed(i, cycle)
            r = ra.kitchen_recipe(seed)
            assert (r["template"], r["size"]) == (template, SIZES[index])
            palettes.add(tuple(r["finishes"].values()))
            seeds[seed] = 1
        assert len(palettes) == VARIATIONS // PLANS
    assert all(seeds)


@pytest.mark.parametrize("template,index", ORDER)
def test_espresso_tank_clearance(template, index):
    """Even a household that replaces the stock appliance can refill the tank."""
    station = SCHEDULES[template].appliance
    inventory = {s.choices[0].name: s.choices for s in slots(template, index)}
    choice = next(
        i for i, p in enumerate(inventory[station]) if p.asset.name == "espresso_machine"
    )
    machine = inventory[station][choice]
    places = [
        options[choice if name in (station, "station_tool_0", "station_tool_1") else 0]
        for name, options in inventory.items()
    ]
    obstacles = _obstacles(places, machine.name)
    tank = next(j for j in machine.asset.joints if j.name == "water_tank")
    # A linear slide on one axis. Test the entire swept box, including both stops.
    travel = np.array(tank.axis) * tank.travel
    rotation = machine.root[:3, :3]
    for part in machine.asset.parts:
        if part.link == tank.name:
            center = machine.center + rotation @ (part.center + travel / 2)
            assert not _hits(obstacles, rotation, center, part.half + abs(travel) / 2)


@pytest.fixture(scope="module")
def manifest():
    with ZipFile(ROOT / "studio/public/kitchens.zip") as archive:
        return json.loads(archive.read("index.json"))


@pytest.mark.parametrize("number", range(PLANS))
def test_design(number, manifest):
    seed = plan_seed(number)
    room = ra.kitchen(seed)
    assert room.aisle >= 1.2192
    _check_handing(room)
    assert room.recipe() == ra.kitchen_recipe(seed)
    by_name = {p.name: p for p in room.places}
    assert len(by_name) == len(room.places)
    assert not by_name.keys() & set(ROOM_ROBOTS)
    assert {
        "ceiling",
        "kitchen_enclosure",
        "oven",
        "sink",
        "dishwasher",
        "vent_hood",
        "wall_cabinet",
        "pbr_cucumber",
        "pbr_carrot",
        "hot_sauce",
        "pasta_box",
        "coffee_tin",
        "lemon_zester",
        "sponge",
        "dishcloth",
    } <= by_name.keys()
    assert sum(p.asset.name.startswith("refrigerator_") for p in room.places) == 1
    appliance = SCHEDULES[room.template].appliance
    assert len(by_name[appliance].asset.joints) >= 2
    assert by_name[appliance].bounds[0, 2] == pytest.approx(0.9144)
    boxes = {name: _boxes(p) for name, p in by_name.items()}
    stools = [p for p in room.places if p.asset.name == "counter_stool"]
    bars = [p for p in room.places if p.asset.name == "bar_top"]
    assert len(stools) == (2 if bars else 0)
    for stool in stools:
        # Project forward from the seat, away from the highest backrest rail.
        # The point halfway across the overhang must land on the counter.
        rail = max((b for b in stool.asset.parts if b.visible), key=lambda b: b.center[2])
        rear = stool.root[:2, :2] @ rail.center[:2]
        target = stool.center[:2] - 0.48 * rear / np.linalg.norm(rear)
        assert any(
            (abs(c[:2] - target) < h[:2]).all()
            for bar in bars
            for c, h in zip(*boxes[bar.name], strict=True)
            if c[2] > 0.85
        ), (seed, stool.name)
    for seat in (p for p in room.places if p.asset.name == "spindle_chair"):
        # A chair faces local -Y. Its left hand is local +X.
        for item, side in (("dinner_fork", 1), ("butter_spreader", -1), ("tea_cup", -1)):
            assert any(
                side * x > 0 and abs(x) < 0.30 and -0.62 < y < -0.50
                for p in room.places
                if p.asset.name == item
                for x, y, _ in [seat.root[:3, :3].T @ np.subtract(p.center, seat.center)]
            ), (seed, seat.name, item)
    # A collision-free shelf placement can still be floating. Check that
    # each movable object's origin projects onto a surface at its base.
    centers, halves = map(np.concatenate, zip(*boxes.values(), strict=True))
    tops = centers[:, 2] + halves[:, 2]
    for p in room.places:
        if p.asset.movable and p.bounds[0, 2] > 0:
            level = np.abs(tops - p.bounds[0, 2]) < 1e-5
            inside = np.abs(centers[level, :2] - p.center[:2]) < halves[level, :2]
            assert inside.all(axis=1).any(), (seed, p.name)
    for a, b in combinations(boxes, 2):
        assert not _intersects(boxes[a], boxes[b]), (seed, a, b)
    carriers = {s.choices[0].name: s.carrier for s in slots(*ORDER[number]) if s.carrier}
    _fixture_sweeps(room.places, doors_only=False, carriers=carriers)
    assert by_name["oven"].asset.bounds[1, 0] - by_name["oven"].asset.bounds[0, 0] == pytest.approx(
        0.762
    )
    assert by_name["cabinet"].bounds[1, 2] == pytest.approx(0.9144)
    plan = manifest["plans"][number]
    assert plan["seed"] == seed
    for robot in ROOM_ROBOTS:
        active = ra.kitchen(seed, robot=robot)
        assert active.recipe()["robot"] == robot
        assert active.places[:-1] == room.places
        added = active.places[-1]
        assert added.name == robot
        assert list(added.center) == plan["robots"][robot]["center"]
        assert all(not _intersects(_boxes(added), box) for box in boxes.values())
        if robot == "mobile_panda":
            assert plan["route"] == [list(v) for v in mug_route(active.places)]
    with pytest.raises(ValueError, match="mobile_panda"):
        mug_route(room.places)
    assert plan["template"] == room.template and plan["size"] == room.size
    base = contents(*ORDER[number], 0, "everyday")
    base = _arrange(base, room.stock, room.placement)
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
        {"robot": "invalid"},
        {"seed": VARIATIONS},
        {"template": "bogus"},
        {"size": "xs"},
        {"stock": "bad"},
        {"household": 256},
        {"household": True},
        {"density": "bad"},
        {"placement": 25},
        {"placement": True},
        {"finishes": {"counter": "bad"}},
        {"finishes": {"missing": "cream"}},
    ],
)
def test_reject_invalid_recipes(options):
    with pytest.raises(ValueError):
        ra.kitchen(**options)


@pytest.mark.parametrize("number", range(PLANS))
def test_object_arrangements(number, manifest):
    base = contents(*ORDER[number], 0, "cluttered")
    plan = manifest["plans"][number]
    # Only three supply models, the mug and the produce change. The mug and
    # produce have disjoint support surfaces, so exercise each independent set.
    fixed = {
        p.name: _boxes(p) for p in base if p.asset.name not in ("cortado_mug", "tomato", "lemon")
    }
    seen = set()
    for stock in STOCK:
        for n in range(25):
            places = _arrange(base, stock, n)
            changed = [p for p in places if p.name not in fixed]
            seen.add(tuple((p.asset.name, p.center) for p in changed))
            for p in changed:
                if p.name in plan["stocks"][stock]:
                    key = plan["stocks"][stock][p.name]
                    assert manifest["models"][key]["name"] == p.asset.name
                elif p.name.startswith("wash_"):
                    assert any(row["name"] == p.name for row in plan["wash"][stock])
                else:
                    assert plan["positions"][n][p.name] == list(p.center)
            if n >= 5 and (stock != "everyday" or n % 5):
                continue
            groups = {p.name: _boxes(p) for p in changed}
            for a, b in combinations(groups, 2):
                assert not _intersects(groups[a], groups[b]), (stock, n, a, b)
            for a, group in groups.items():
                for b, blocks in fixed.items():
                    assert not _intersects(group, blocks), (stock, n, a, b)
    assert len(seen) == len(STOCK) * 25


@pytest.fixture(scope="module")
def mug_motion():
    """Cache the moving arm in its dock frame for all rooms."""
    robot = ra.robots.load_robot("mobile_panda")
    root = ra.Place("mobile_panda", robot.asset, yaw=np.pi).root
    raised = {"torso": 0.2024}
    grasp = {**robot.poses["grasp"], **raised}
    lift = robot.poses["lift"]

    def opened(pose):
        return {**pose, "finger_joint1": 0.0, "finger_joint2": 0.0}

    above = opened({**lift, "torso": lift["torso"] + 0.0144})
    steps = [{}, raised, above, opened(grasp), grasp]
    # Group by part to reject obstacles outside that part's entire swept box.
    paths = {b: [] for b in robot.asset.parts if b.visible}
    for a, b in pairwise(steps):
        for u in np.linspace(0, 1, 16):
            q = {k: (1 - u) * a.get(k, 0) + u * b.get(k, 0) for k in a.keys() | b.keys()}
            poses = robot.part_poses(q)
            for part, frames in paths.items():
                m = root @ poses[part.name]
                if not frames or not np.array_equal(m, frames[-1]):
                    frames.append(m)
    sweeps = []
    for part, frames in paths.items():
        poses = np.stack(frames)
        centers = poses[:, :3, 3]
        half = abs(poses[:, :3, :3]) @ part.half
        sweeps.append((part, frames, (centers - half).min(0), (centers + half).max(0)))
    return robot, grasp, sweeps


@pytest.mark.parametrize("number", range(PLANS))
def test_robot_access(number, mug_motion):
    robot, q, sweeps = mug_motion
    base = contents(*ORDER[number], 0, "cluttered")
    base += (park_robot("mobile_panda", _layout(*ORDER[number])[2]),)
    # An enclosing circle for the stowed robot also covers in-place turns.
    assert np.linalg.norm(np.abs(robot.asset.bounds[:, :2]).max(0)) < 0.495
    for n in range(5):
        places = _arrange(base, "everyday", n)
        mug = next(p for p in places if p.name == "cortado_mug")
        path = np.array(mug_route(places))
        obs = _obstacles(places, "mobile_panda")
        c, h, names = obs
        for a, b in zip(path[:2], path[1:3], strict=True):
            near = (
                (c[:, 2] - h[:, 2] < 1.46)
                & (c[:, 2] + h[:, 2] > 0)
                & np.all(abs(c[:, :2] - (a + b) / 2) < h[:, :2] + 0.495 + abs(a - b) / 2, axis=1)
            )
            assert not near.any(), set(names[near])
        dock = ra.Place("mobile_panda", robot.asset, (*path[-1], 0), np.pi)
        # At docking the robot no longer turns. Sweep each stowed part along +Y.
        centers, halves = _boxes(dock)
        travel = (path[-1, 1] - path[-2, 1]) / 2
        delta = np.array([0, travel, 0])
        assert not _intersects((centers - delta, halves + delta), (c, h))
        for side in ("left", "right"):
            target = dock.root @ np.r_[robot.interaction_points(q)[side + "_contact"], 1]
            np.testing.assert_allclose(
                target[:3], mug.interaction_points()[side + "_side"], atol=1e-9
            )
        for part, frames, lo, hi in sweeps:
            nearby = ((c + h > lo + dock.center) & (c - h < hi + dock.center)).all(axis=1)
            if not nearby.any():
                continue
            obstacles = c[nearby], h[nearby], names[nearby]
            for m in frames:
                hits = _hits(obstacles, m[:3, :3], m[:3, 3] + dock.center, part.half)
                if hits:
                    assert hits == {"cortado_mug"} and part.name in ("left_pad", "right_pad"), (
                        n,
                        part.name,
                        hits,
                    )


@pytest.mark.parametrize("household", [0, 1, 17, 249, 255])
def test_inventory(household, manifest):
    plan = manifest["plans"][37]
    template, index = ORDER[37]
    counts = []
    for level, density in enumerate(("sparse", "tidy", "everyday", "busy", "cluttered")):
        expected = []
        for slot in plan["inventory"]:
            if slot.get("minimum", 0) > level:
                continue
            choices = slot.get("options", [slot["base"]])
            # The exported menu appends opt-in variants after the household
            # cycle. Sampling the entire menu would change saved kitchens.
            count = slot.get("householdCount", len(choices))
            assert 1 <= count <= len(choices)
            assert all(
                not manifest["models"][row["model"]]["name"].startswith("scan_")
                for row in choices[:count]
            )
            selected = (household + slot.get("offset", 0)) % count if household else 0
            expected.append(choices[selected])
        places = _arrange(contents(template, index, household, density), "everyday", 0)
        counts.append(len(places))
        for row, place in zip(expected, places, strict=True):
            assert row["name"] == place.name
            assert manifest["models"][row["model"]]["name"] == place.asset.name
            assert tuple(row["center"]) == place.center
            assert row["yaw"] == place.yaw
    assert all(a < b for a, b in pairwise(counts))


def _check_handing(room):
    # Work in each cabinet's local coordinates, including rotated peninsulas.
    for kind in ("wall_cabinet", "cabinet"):
        doors = [p for p in room.places if p.asset.name == kind]
        paired = None
        for left, right in pairwise(doors):
            if left is paired:
                continue
            if left.yaw != right.yaw:
                continue
            x, y, _ = left.root[:3, :3].T @ np.subtract(right.center, left.center)
            widths = sum(p.asset.bounds[1, 0] for p in (left, right))
            if abs(y) > 0.001 or abs(x - widths - 0.019) > 0.001:
                continue
            a, b = left.asset.joints[0], right.asset.joints[0]
            paired = right
            assert a.pivot[0] < 0 < a.handle[0]
            assert b.handle[0] < 0 < b.pivot[0]
            assert 0 < x + b.handle[0] - a.handle[0] < 0.16
    plan = SCHEDULES[room.template]
    run = next(s for s in (plan.back, plan.left, plan.right, plan.opposite) if "F" in s)
    fridge = next(p.asset for p in room.places if p.asset.name.startswith("refrigerator_"))
    if any(j.name == "door_right" for j in fridge.joints):
        left, right = fridge.joints[:2]
        assert left.pivot[0] < left.handle[0] < 0 < right.handle[0] < right.pivot[0]
        return
    for j in fridge.joints:
        if j.name not in ("door", "freezer") or j.pivot is None:
            continue
        side = 1 if run.endswith("F") else -1
        assert j.pivot[0] * side > 0 > j.handle[0] * side
        opened = j.transform(j.travel) @ [*j.handle, 1]
        assert opened[1] < j.handle[1] - 0.45 and opened[0] * side > 0


def test_townhouse_landing_and_paired_pulls():
    room = ra.kitchen(
        706812,
        template="townhouse_bar",
        size="standard",
        stock="breakfast",
        density="tidy",
        household=87,
        placement=19,
        finishes={
            "fronts": "white_oak",
            "uppers": "white_oak",
            "counter": "quartz",
            "floor": "limestone",
            "tile": "mist",
            "hardware": "black",
            "appliances": "graphite",
        },
    )
    _check_handing(room)
    doors = [
        p.asset.joints[0] for p in room.places if p.asset.name == "wall_cabinet" and p.yaw == 0
    ]
    assert [j.handle[0] > 0 for j in doors] == [True, False, True, False]

    fridge = next(p.asset for p in room.places if p.asset.name == "refrigerator_panel_ready")
    for b in fridge.parts:
        if b.name.endswith("_pull"):
            assert b.finish == FINISHES["hardware"]["black"]
        if b.name.endswith("_panel"):
            assert b.finish == FINISHES["fronts"]["white_oak"]
