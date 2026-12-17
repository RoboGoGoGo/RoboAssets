"""Check the actual tool faces against the stock dimensions, in metres."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.automation import AUTOMATION_PARTS
from roboassets.robots import load_robot


@pytest.mark.parametrize("name", AUTOMATION_PARTS)
def test_standalone_part(name):
    asset = ra.load(name)
    assert asset.bounds[0, 2] == pytest.approx(0)
    assert asset.movable
    assert ra.ggg.loads(ra.ggg.dumps(asset, inline=True)) == asset


@pytest.mark.parametrize(
    "arm,pose,part,xy",
    [
        ("scara_pick_robot", "pick", "limit_switch_module", (0.110, -0.166)),
        ("six_axis_robot", "grasp", "flanged_drive_spindle", (0.16217967, -0.14393807)),
        ("seven_axis_cobot", "center", "brass_valve_insert", (0.19009185, -0.005)),
    ],
)
def test_jaws_meet_stock(arm, pose, part, xy):
    robot = load_robot(arm)
    tool = robot.interaction_points(robot.poses[pose])
    points = np.stack([p for key, p in tool.items() if "contact" in key])
    assert len(points) == (3 if arm == "seven_axis_cobot" else 2)
    body = next(p for p in ra.load(part).parts if p.name == "grip")
    np.testing.assert_allclose(points[:, :2].mean(0), xy, atol=1e-8)
    if body.round_axis:
        distance = np.linalg.norm(points[:, :2] - xy, axis=1)
    else:
        np.testing.assert_allclose(points[:, 1], xy[1])
        distance = abs(points[:, 0] - xy[0])
    np.testing.assert_allclose(distance, body.half[0], atol=1e-8)
    pad = next(p for p in robot.asset.parts if "pad" in p.name)
    assert (abs(points[:, 2] - body.center[2]) + pad.half[2] < body.half[2]).all()


def test_gantry_seal():
    arm = load_robot("cartesian_gantry_robot")
    lid = next(p for p in ra.load("sealed_drive_case").parts if p.name == "grip")
    cup = next(p for p in arm.asset.parts if p.name == "cup")
    bed = next(p for p in arm.asset.parts if p.name == "top")
    assert min(lid.half[:2]) - lid.bevel > max(cup.half[:2])
    for pose in ("pickup", "release"):
        contact = arm.interaction_points(arm.poses[pose])["suction"]
        assert contact[2] == pytest.approx(
            bed.center[2] + bed.half[2] + lid.center[2] + lid.half[2]
        )


@pytest.mark.parametrize(
    "robot", ["cartesian_gantry_robot", "delta_picker_robot", "bimanual_assembly_robot"]
)
def test_stand_supports_machine_base(robot):
    from roboassets.cell_equipment import DECK_HEIGHT

    stand = ra.Place("stand", ra.load("robot_cell_plinth"))
    top = next(p for p in stand.asset.parts if p.name == "top")
    tool = stand.on("top", "arm", ra.load(robot))
    assert tool.bounds[0, 2] == pytest.approx(DECK_HEIGHT / 1000)
    assert stand.interaction_points()["mount"][2] == pytest.approx(tool.bounds[0, 2])
    assert np.all(abs(tool.bounds[:, :2]) < top.half[:2] - top.bevel)


def test_operator_targets():
    control = ra.Place("console", ra.load("operator_pedestal"))
    sites = control.interaction_points()
    assert sites["display"][1] < 0
    assert sites["display"][2] > sites["stop"][2] > 1
