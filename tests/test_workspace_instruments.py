import numpy as np
import pytest

from roboassets.robots.door import door_operator
from roboassets.robots.inspection import inspection_head
from roboassets.robots.kinematics import Robot


@pytest.mark.parametrize(
    "factory,pose", [(door_operator, {"sweep": 1.1}), (inspection_head, {"pan": 0.3, "tilt": 0.6})]
)
def test_instrument_tree(factory, pose):
    robot = factory()
    rebuilt = Robot.from_description(robot.asset, robot.description())
    camera = robot.asset.sensors[0]
    for rig in (robot, rebuilt):
        frame = camera.site_frame(rig.asset, robot=rig, positions=pose)
        assert not np.allclose(frame, camera.site_frame(rig.asset, robot=rig))
        np.testing.assert_allclose(frame[:3, :3], robot.transforms(pose)[camera.site][:3, :3])
        assert b"<joint" in rig.urdf()
