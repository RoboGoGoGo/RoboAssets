from math import pi

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize(
    ("build", "effort"), [(ra.oven, 23), (ra.dishwasher, 24), (ra.microwave, 1.5), (ra.sink, 0.22)]
)
def test_joint_motion(build, effort):
    pytest.importorskip("robophysics")
    asset = build()
    joint = asset.joints[0]
    unit = ra.Place("unit", asset, (0.25, -0.49, 0), 0.7)
    world = ra.make_world([unit])
    name = "unit." + joint.name
    q = world.key(name, "q")
    action = world.key(name, "effort")
    assert world.step(steps=40)[q] == pytest.approx(0)
    state = world.step({action: effort}, steps=260)
    assert state[q] == pytest.approx(joint.travel)
    assert np.linalg.norm(unit.handle(joint.name, state[q]) - unit.handle(joint.name)) > 0.15
    if build in (ra.oven, ra.dishwasher):
        assert state[q] == pytest.approx(pi / 2)
        assert unit.handle(joint.name, state[q])[2] == pytest.approx(0.046)
    assert world.step({action: -effort}, steps=300)[q] == pytest.approx(0, abs=1e-8)
    world.reset()
    assert world.observe()[q] == 0


@pytest.mark.parametrize("build", [ra.oven, ra.microwave, ra.sink, ra.dishwasher])
def test_render_pose(build):
    pytest.importorskip("robographics")
    unit = ra.Place("unit", build(), (1, 0, 0), 0.68)
    visual = ra.Visuals([unit])
    joint = unit.asset.joints[0]
    link = f"unit.{joint.name}"
    pytest.importorskip("robophysics")
    world = ra.make_world([unit])
    state = world.step({world.key(link, "effort"): 2.0}, steps=35)
    visual.update(world, state)
    q = state[world.key(link, "q")]
    assert q > 0
    local = joint.transform(q)
    for live, part in visual._groups[link]:
        np.testing.assert_allclose(live, unit.root @ local @ part, atol=1e-6)


@pytest.mark.parametrize(
    ("build", "support"),
    [
        (ra.microwave, "floor"),
        (ra.oven, "tray_0"),
        (ra.oven, "cooktop"),
        (ra.dishwasher, "basket_0"),
        (ra.dishwasher, "basket_1"),
        (ra.sink, "basin"),
    ],
)
def test_supports(build, support):
    unit = ra.Place("unit", build(), yaw=-0.35)
    assert ra.Asset.loads(unit.asset.dumps()) == unit.asset
    assert unit.bounds[0, 2] == 0
    item = unit.on(support, "fruit", ra.item("fruit"), gap=0.045)
    pytest.importorskip("robophysics")
    world = ra.make_world([unit, item])
    key = world.key("fruit.body", "position")
    start = world.observe()[key].copy()
    np.testing.assert_allclose(world.step(steps=100)[key], start - [0, 0, 0.045], atol=1e-4)


def test_reject_obstructions():
    unit = ra.Place("unit", ra.microwave())
    with pytest.raises(ValueError, match="top"):
        unit.on("floor", "drink", ra.item("bottle"))
    with pytest.raises(ValueError, match="controls"):
        unit.on("floor", "fruit", ra.item("fruit"), offset=(0.18, 0))


@pytest.mark.parametrize(("name", "count"), [("microwave", 14), ("dishwasher", 5)])
def test_physical_controls_and_reset(name, count):
    pytest.importorskip("robophysics")
    model = ra.load(name)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    keys = [j for j in model.joints if j.name.startswith("press_")]
    assert len(keys) == count
    unit = ra.Place("unit", model)
    world = ra.make_world([unit], dt=0.002)
    for j in keys:
        effort = world.key("unit." + j.name, "effort")
        state = world.step({effort: 2.0}, steps=20)
        for other in keys:
            q = state[world.key("unit." + other.name, "q")]
            assert q == pytest.approx(0.0018 if other == j else 0)
        state = world.step({effort: 0}, steps=25)
        assert state[world.key("unit." + j.name, "q")] == pytest.approx(0, abs=1e-6)
    for j in model.joints:
        if j in keys:
            continue
        effort = world.key("unit." + j.name, "effort")
        state = world.step({effort: 30}, steps=400)
        assert state[world.key("unit." + j.name, "q")] == pytest.approx(j.travel)
        world.step({effort: 0})
    world.reset()
    assert all(world.observe()[world.key("unit." + j.name, "q")] == 0 for j in model.joints)


def test_dishwasher_and_microwave_interlocks():
    pytest.importorskip("robophysics")
    unit = ra.Device("dishwasher")
    for key, seconds in (("Quick", 30), ("Heavy", 90), ("Normal", 60)):
        unit.press(key)
        assert unit.screen == key
        assert unit.press("Start")["load.current"] > 0
        assert unit.running and unit.screen == "Wash"
        assert seconds - 0.1 < unit.remaining < seconds
        assert unit.press("Stop")["load.current"] == 0
    unit.press("Start")
    assert unit.step({"door": 30}, steps=120)["load.current"] == 0
    assert not unit.running and unit.screen == "Paused"
    unit.press("Start")
    assert not unit.running
    unit.reset()
    assert unit.screen == "Normal"
    m = ra.Device("microwave")
    m.press("+30")
    assert m.screen == "00:30"
    m.press("GO")
    assert m.running
    m.press("STOP")
    assert not m.running and m.remaining > 29
    m.press("C")
    assert m.screen == "00:00"


def test_dishwasher_basket_sweep():
    from roboassets.trim import shells

    asset = ra.dishwasher()
    shapes = shells(asset)
    parts = {p.name: p for p in asset.parts}
    joints = {j.name: j for j in asset.joints}
    for i, link in enumerate(("lower_rack", "upper_rack")):
        name = f"basket_{i}"
        assert len(shapes[name][1]) > 1000
        assert parts[name].link == link and parts[name].collision
        for part in asset.parts:
            if part.link != link:
                continue
            for q in np.linspace(0, joints[link].travel, 21):
                x, y, z = (joints[link].transform(q) @ [*part.center, 1])[:3]
                assert abs(x) + part.half[0] < 0.275
                assert y + part.half[1] < 0.244
                assert z - part.half[2] > 0.202
                assert z + part.half[2] < (0.528 if i == 0 else 0.786)
    assert parts["sprayer"].center[2] + parts["sprayer"].half[2] < 0.202


@pytest.mark.parametrize(
    ("record", "count"),
    [
        (
            "4747470144010a0064697368776173686572af139fd407bafbea3511a0ab689a2dea9f71feadcffc2eadafd911317bb5ef9ded87690d",
            1,
        ),
        (
            "47474701440109006d6963726f77617665cd1102758d9c341d7e0dcb6642cc90273c862bad14a3ebcc0efea08990fd3043973d0e24",
            1,
        ),
        (
            "47474701520109006d6963726f77617665fa8325ea6548324980f9d7b3b1dc871be18556bb23691550803ffa422912abfa331cdb50",
            13,
        ),
    ],
)
def test_pinned_pre_upgrade_assemblies(record, count):
    legacy = ra.ggg.loads(bytes.fromhex(record))
    assert len(legacy.joints) == count
    assert len(ra.load(legacy.name).joints) > count


@pytest.mark.parametrize("name", ["microwave", "dishwasher"])
def test_door_clears_body_and_stowed_racks(name):
    asset = ra.load(name)
    door = next(j for j in asset.joints if j.name == "door")
    body = [p for p in asset.parts if p.link != "door"]
    moving = [p for p in asset.parts if p.link == "door"]
    centers = np.array([p.center for p in body])
    halves = np.array([p.half for p in body])
    for angle in np.linspace(0, door.travel, 101):
        matrix = door.transform(angle)
        rot = matrix[:3, :3]
        for part in moving:
            # A hinge about a coordinate axis only needs the body and
            # door axes to separate the two sets of oriented boxes.
            delta = centers - (rot @ part.center + matrix[:3, 3])
            hits = np.all(abs(delta) < halves + abs(rot) @ part.half - 1e-6, axis=1)
            hits &= np.all(abs(delta @ rot) < halves @ abs(rot) + part.half - 1e-6, axis=1)
            for i in np.flatnonzero(hits):
                # The flexible seal meets the tub lip over the final 2 degrees.
                assert (part.name, body[i].name) == ("gasket", "floor") and angle < 0.035
                assert not part.collision


def test_guided_dishes_follow_racks_and_receive_only_powered_stages():
    unit = ra.Device("dishwasher", dt=0.005)
    unit.step({"spray_arm": 0.03})
    assert unit.step()["spray_arm.effort"] == pytest.approx(0.03)
    unit.reset()
    wash = unit.wash

    def pose(**q):
        world = unit.world
        state = world.state_dict()
        for name, value in q.items():
            state["state"][world.key("device." + name, "q")] = value
        world.restore(state)
        unit.step()

    with pytest.raises(ValueError, match="lower_rack"):
        wash.load("plate")
    pose(door=pi / 2, lower_rack=0.364, upper_rack=0.32)
    for dish in ("plate", "cup"):
        wash.load(dish)
    for k in np.linspace(1, 0, 6):
        pose(lower_rack=0.364 * k, upper_rack=0.32 * k)
        plate, cup = wash.placements()
        np.testing.assert_allclose(
            plate.bounds[0], [-0.237, 0.104 - 0.364 * k - 0.106, 0.242], atol=1e-8
        )
        np.testing.assert_allclose(
            cup.bounds[0], [0.064, 0.065 - 0.32 * k - 0.042, 0.542], atol=1e-8
        )
    pose(door=0)
    unit.press("Quick")
    unit.press("Start")
    state = unit.step(steps=80)
    assert state["spray_arm.q"] > 0.2
    assert len(wash.jets()) == 8
    jets = [p for p in unit.snapshot().asset.parts if p.name.startswith("spray_")]
    assert len(jets) == 8 and not any(p.collision for p in jets)
    for a, b in wash.jets():
        assert a[2] == pytest.approx(0.201)
        assert a[2] < b[2] <= 0.765
    pose(door=pi / 2, upper_rack=0.32)
    assert unit.screen == "Paused" and not wash.jets()
    partial = wash.unload("cup")
    assert 0 < partial.washed < 1 and partial.wet == 1 and not partial.rinsed
    before = unit.remaining
    unit.step(steps=15)
    assert before == unit.remaining
    pose(door=0, upper_rack=0)
    unit.press("Start")
    unit.step(steps=2600)
    assert unit.screen == "Rinse" and wash.jets()
    assert wash.dishes["cup"] == partial
    unit.step(steps=2000)
    assert unit.screen == "Dry" and not wash.jets()
    assert wash.dishes["plate"].clean and 0 < wash.dishes["plate"].wet < 1
    unit.step(steps=1500)
    assert unit.screen == "Clean" and not unit.running
    assert unit.remaining == 0
    assert wash.dishes["plate"].wet == pytest.approx(0, abs=1e-8)
    pose(door=pi / 2, lower_rack=0.364)
    assert wash.unload("plate").clean
    assert wash.placements()[0].bounds[0, 2] == pytest.approx(0.9)
    unit.press("Start")
    assert not unit.running and not wash.jets()
    unit.reset()
    assert not any(d.loaded or d.clean for d in unit.wash.dishes.values())


def test_dishwasher_power_loss_interrupts_spray():
    unit = ra.Device("dishwasher")
    unit.press("Start")
    assert unit.wash.spraying
    state = unit.world.state_dict()
    state["state"][unit.world.key("device.supply", "charge")] = 0
    unit.world.restore(state)
    before = unit.remaining
    unit.step(steps=3)
    assert unit.screen == "Paused" and unit.remaining == before
    assert not unit.wash.jets()
