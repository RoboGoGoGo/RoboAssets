"""Single Panda on a differential-drive base with a vertical mounting column.

All kinematics are expressed in the RoboAssets chassis frame, facing -Y.
The chassis, drive ratings and lift mass are simulation approximations.
"""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from .. import construction as c
from ..construction import Block as B
from .hardware import chassis, cyan, drive_wheel, indigo, pin, shell, slate, stop, visor
from .kinematics import robot
from .panda import panda

MOUNT = (0.0, -0.145, 0.700)


def _deck(stock, width, depth, height, z):
    # Run the moving tube through a continuous 208 mm bore. A solid
    # decorative deck here would intersect the lift in the URDF.
    yield from c.row(2, (width + 208) / 2, B(stock, (width - 208) / 2, depth, height, z=z))
    yield B(stock, 208, depth / 2 - 199, height, 0, -(depth / 2 + 199) / 2, z)
    yield B(stock, 208, depth / 2 - 9, height, 0, (depth / 2 + 9) / 2, z)


@lru_cache(maxsize=1)
def platform():
    arm = panda()
    wheels = []
    for side, sign in (("left", 1), ("right", -1)):
        wheels.append(
            (
                side + "_wheel",
                "base",
                "x",
                (sign * 198, 0, 86),
                (-3600, 3600),
                1.9,
                18,
                12,
                # Keep the rotation stripe entirely on the 46.44 mm hub cap.
                (*drive_wheel(side, sign, 396, 172, 40), B(cyan, 3, 20, 7, sign * 234.5, 11, 82.5)),
            )
        )
    base = (
        *chassis(indigo, 500, 700, wheel=172, include_drive=False),
        *_deck(shell, 482, 670, 92, 244),
        *_deck(slate, 486, 676, 22, 336),
        *_deck(c.steel, 470, 652, 22, 358),
        B(visor, 290, 9, 48, 0, -335, 268),
        B(cyan, 140, 4, 6, 0, -340, 288),
        *stop(161, 215, 380),
        *c.row(8, 34, B(visor, 12, 7, 40, 0, 335, 270)),
        *c.rim(c.iron, 260, 260, 24, 26, y=-95, z=380),
        *c.rim(slate, 236, 236, 230, 14, y=-95, z=404),
        *c.rim(indigo, 242, 242, 13, 17, y=-95, z=634),
        # Leave 0.25 mm per side for the 194 mm moving tube to slide
        # inside the guide. The column below retains its 208 mm bore.
        *c.rim(cyan, 240, 240, 4, 22.75, y=-95, z=647),
    )
    column = (
        c.rod(c.steel, "z", 385, 194, 0, -95, 275),
        c.rod(c.iron, "z", 15, 240, 0, -95, 660),
        B(slate, 264, 310, 25, 0, -119, 675, "mount_plate"),
    )
    lift = (
        "torso",
        "base",
        "slide_z",
        (0, -95, 380),
        (0, 340),
        9.4 + arm.base_mass,
        1250,
        0.16,
        column,
    )
    truck = robot(
        "mobile_manipulators",
        "kitchen",
        56,
        base,
        (*wheels, lift),
        (
            pin("left_axle", "left_tire", "drive", (0, 0, 0)),
            pin("right_axle", "right_tire", "drive", (0, 0, 0)),
            pin("stop", "mushroom", "stop press"),
            pin("front", "rangefinder", "sense", (0, -1, 0)),
        ),
        {},
        mobile=True,
    )
    mounted = tuple(
        replace(b, x=b.x + 1000 * MOUNT[0], y=b.y + 1000 * MOUNT[1], z=b.z + 1000 * MOUNT[2])
        for b in arm.design.members
    )
    # Free designs recenter their neutral envelope. Translate the arm and
    # axle frames by the same offset as the native parts.
    members = (
        tuple(
            replace(b, name="chassis_" + b.name) if b.name.startswith("base_") else b
            for b in truck.design.members
        )
        + mounted
    )
    lo = min(b.center[1] - b.size[1] / 2 for b in members)
    hi = max(b.center[1] + b.size[1] / 2 for b in members)
    delta = np.array((0.0, -(lo + hi) / 2, 0.0))

    def shifted(j, offset):
        inertia = j.inertial
        if inertia:
            inertia = replace(inertia, center=tuple((inertia.center + offset).tolist()))
        return replace(j, origin=tuple((j.origin + offset).tolist()), inertial=inertia)

    # Keep joint references, limits, efforts and inertial tensors intact.
    arm_links = {name for axis in arm.axes for name in axis.members}
    pedestal = tuple(b.name for b in mounted if b.name not in arm_links)
    axes = (
        *(shifted(j, delta) for j in truck.axes[:-1]),
        replace(shifted(truck.axes[-1], delta), members=truck.axes[-1].members + pedestal),
        *(
            replace(
                shifted(axis, delta + MOUNT),
                parent="torso" if axis.parent == "base" else axis.parent,
            )
            for axis in arm.axes
        ),
    )
    design = replace(
        truck.design,
        members=members,
        grams=1000 * (truck.base_mass + sum(j.mass for j in axes)),
        sites=truck.design.sites + arm.design.sites,
        actions=truck.design.actions + ("attach", "grasp"),
    )
    poses = tuple((k, (("torso", 0.188), *v)) for k, v in arm.poses)
    return replace(truck, design=design, axes=axes, poses=poses)
