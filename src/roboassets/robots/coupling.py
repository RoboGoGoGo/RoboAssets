"""Common wrist connection for standalone end effectors."""

from math import cos, pi, sin

from .. import construction as c
from ..construction import rod
from ..model import Finish
from .bodywork import panel
from .hardware import amber, cylinder, pin
from .kinematics import robot

ceramic = c.Stock("polymer", Finish((237, 231, 215), 0.31), 0.46)
carbon = c.Stock("polymer", Finish((42, 48, 54), 0.58), 0.55)
pad = c.Stock("rubber", Finish((74, 83, 87), 0.84), 0.96)
copper = c.Stock("steel", Finish((211, 126, 65), 0.34, 0.62), 0.44)


def _flange():
    # 82 mm coupling, internal key and six captive heads on a 62 mm circle.
    yield cylinder("mount", carbon, "z", 5, 82)
    yield rod(c.steel, "z", 8, 81, z=5)
    yield rod(carbon, "z", 8, 55, z=13)
    yield rod(copper, "z", 3, 58, z=19)
    for i in range(6):
        a = pi * i / 3
        x, y = 31 * cos(a), 31 * sin(a)
        yield rod(c.iron, "z", 3, 6, x, y, 13)
        yield rod(c.steel, "z", 1, 3, x, y, 16)
    yield panel(amber, 10, 5, 4, 0, -39, 8, 1.5, "key")


def end_effector(mass, body, links, sites, poses):
    return robot(
        "robot_hands",
        "manipulation",
        mass,
        (*_flange(), *body),
        tuple(links),
        (pin("mount", "mount", "attach", (0, 0, -1)), *sites),
        poses,
        mobile=True,
    )
