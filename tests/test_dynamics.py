from dataclasses import replace

import pytest

import roboassets as ra
from roboassets.powered import POWERED


def test_drive_and_spring_are_owned_by_model(monkeypatch):
    pytest.importorskip("robophysics")
    press = ra.simulation_asset("bench_screw_press")
    assert press.drive.parameters[1] == 10
    shaft = next(j for j in press.joints if j.name == "shaft")
    assert shaft.spring == ra.Spring(0.002, -4)
    data = ra.ggg.dumps(press, inline=True)
    monkeypatch.delitem(POWERED, press.name)
    restored = ra.ggg.loads(data)
    assert restored == press
    world = ra.make_world([ra.Place("press", restored)], dt=0.002)
    state = world.step({world.key("press.control", "effort"): 4}, steps=50)
    assert state[world.key("press.ram", "q")] > 0


def test_spring_survives_nested_assembly():
    pytest.importorskip("robophysics")
    drawer = ra.elements.drawer()
    (joint,) = drawer.joints
    spring = ra.Spring(100, damping=6)
    drawer = replace(drawer, joints=(replace(joint, spring=spring),))
    model = ra.assemble("desk", [ra.Place("drawer", drawer)])
    assert ra.Asset.loads(model.dumps()) == model
    world = ra.make_world([ra.Place("desk", model)], dt=0.002)
    key = world.key("desk.drawer", "effort")
    q = world.key("desk.drawer", "q")
    extended = world.step({key: 20}, steps=125)[q]
    assert extended > 0
    assert world.step({key: 0}, steps=500)[q] < extended / 2


def test_catalog_behavior_follows_environment():
    unit = next(p for p in ra.place_environment("robot_cafe") if p.name == "espresso_machine")
    assert unit.asset == ra.simulation_asset("espresso_machine")
    assert unit.asset.drive.kind == "pump"
    for entry in ra.search():
        if entry.behavior:
            model = ra.simulation_asset(entry.name)
            assert model.behavior == entry.behavior
            assert ra.Asset.loads(model.dumps()) == model


def test_invalid_physics_rejected():
    with pytest.raises(ValueError):
        ra.Spring(float("nan"))
    with pytest.raises(ValueError):
        ra.Drive("motor", 12, 0)
    with pytest.raises(ValueError):
        replace(ra.load("cup"), drive=ra.Drive("motor", 12, 2, (0.5,)))


def test_both_jaws_can_have_their_own_spring():
    pytest.importorskip("robophysics")
    model = ra.simulation_asset("parallel_gripper")
    joints = tuple(
        replace(j, spring=ra.Spring(k)) for j, k in zip(model.joints, (15, 30), strict=True)
    )
    model = replace(model, joints=joints)
    assert ra.bind_dynamics(model) is model
    world = ra.make_world([ra.Place("grip", model)], dt=0.002)
    state = world.step({world.key("grip." + joints[0].name, "effort"): 2}, steps=10)
    assert all(state[world.key("grip." + j.name, "q")] > 0 for j in joints)


def test_save_layout_rejects_invalid_placements(tmp_path):
    unit = ra.Place("unit", ra.load("cup"))
    path = tmp_path / "layout.zip"
    for places in (
        [],
        [unit, unit],
        [unit.asset],
        [ra.Place("soft", ra.load("sponge", fidelity="L3"))],
    ):
        with pytest.raises(ValueError):
            ra.save_layout(path, "demo", places)
        assert not path.exists()
    ra.save_layout(path, "demo", [unit])
    with pytest.raises(FileExistsError):
        ra.save_layout(path, "demo", [unit])
