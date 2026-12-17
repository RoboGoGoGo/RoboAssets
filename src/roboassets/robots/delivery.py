"""Mobile inventory and delivery equipment with fitting cargo interfaces."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rim, rod, row
from ..model import Marking
from .hardware import (
    amber,
    chassis,
    coral,
    cyan,
    indigo,
    lidar,
    pin,
    service,
    shell,
    slate,
    stereo,
    stop,
    turquoise,
    visor,
)


def _parcel():
    # Clear well 476 x 412 x 302. A separate lid seats over four locating ribs.
    return service(
        "delivery",
        78,
        (
            *chassis(indigo, 608, 804, 194),
            B(slate, 546, 716, 75, z=266),
            B(shell, 542, 478, 40, y=19, z=341, name="cargo_floor"),
            *rim(shell, 542, 478, 269, 33, y=19, z=381),
            *rim(indigo, 542, 478, 33, 33, y=19, z=650),
            *rim(slate, 502, 438, 12, 11, y=19, z=683),
            B(shell, 392, 123, 93, y=-287, z=341),
            *stereo("camera", 0, -348.5, 385, 243),
            *row(2, 462, B(amber, 50, 16, 30, y=-329, z=341)),
            *row(2, 554, B(indigo, 12, 246, 67, y=19, z=522)),
            *row(2, 572, rod(visor, "x", 6, 38, y=19, z=537)),
            B(slate, 252, 92, 415, y=304, z=341),
            *lidar(0, 304, 756, 79),
            *stop(189, 310, 341),
            B(visor, 225, 8, 71, y=-224, z=522, name="display"),
        ),
        pin("parcel", "cargo_floor", "load deliver unload"),
        pin("scan", "scanner", "scan"),
        pin("receiver", "display", "read", (0, -1, 0)),
        markings=(Marking("address", "display", "LOCKER  04", style="display"),),
        family="delivery_robots",
    )


def _clinic():
    # Two independent, front-access instrument bays on the clean side.
    return service(
        "clinic",
        64,
        (
            *chassis(shell, 496, 566),
            B(turquoise, 438, 464, 89, z=216),
            *row(2, 406, B(shell, 32, 460, 656, z=305)),
            B(shell, 374, 26, 656, y=217, z=305),
            B(slate, 374, 413, 18, y=-9, z=305, name="return_floor"),
            B(slate, 374, 413, 18, y=-9, z=542, name="supply_floor"),
            *row(2, 237, B(turquoise, 374, 12, 16, y=-221.5, z=314), "z"),
            B(turquoise, 374, 434, 178, y=-13, z=783),
            B(visor, 250, 12, 99, y=-236, z=825, name="display"),
            B(shell, 436, 474, 34, z=961),
            *row(2, 430, B(slate, 12, 454, 55, z=995)),
            *row(2, 430, rod(c.steel, "y", 466, 20, z=1050)),
            B(slate, 242, 122, 76, y=114, z=995),
            *stereo("reader", 0, 53, 1031, 115),
            *lidar(0, 114, 1071),
            *stop(-114, -138, 995),
            *row(2, 428, B(turquoise, 6, 26, 139, y=21, z=695)),
            *row(2, 440, B(turquoise, 8, 143, 27, y=21, z=751)),
        ),
        pin("outgoing", "supply_floor", "load deliver"),
        pin("return", "return_floor", "collect unload"),
        pin("ward", "display", "read", (0, -1, 0)),
        pin("code_reader", "reader", "scan", (0, -1, 0)),
        markings=(Marking("ward_id", "display", "WARD  B\nSUPPLIES", style="display"),),
        family="delivery_robots",
    )


def _inventory():
    parts = [
        *chassis(turquoise, 520, 582),
        B(slate, 452, 492, 109, z=216),
        B(shell, 362, 384, 262, z=325),
        B(visor, 217, 10, 74, y=-197, z=442, name="display"),
        B(turquoise, 370, 391, 29, z=587),
        *stop(117, -119, 616),
        B(slate, 106, 188, 1436, y=55, z=616),
        *row(2, 116, B(shell, 10, 149, 1427, y=55, z=616)),
        B(shell, 216, 236, 56, y=55, z=2052),
        *lidar(0, 55, 2108, 124),
    ]
    points = []
    for level in range(4):
        z = 688 + level * 380
        parts.extend(
            (
                B(turquoise, 192, 216, 102, y=55, z=z),
                B(slate, 194, 221, 15, y=55, z=z + 102),
                *row(2, 202, B(visor, 10, 176, 76, y=55, z=z + 13)),
                *row(2, 216, B(cyan, 4, 66, 6, y=55, z=z + 21)),
            )
        )
        for side, sign in (("left", 1), ("right", -1)):
            key = f"{side}_lens_{level}"
            parts.append(B(c.glass, 9, 40, 40, sign * 110.5, 55, z + 36, key, "x"))
            points.append(pin(key, key, "inspect scan", (sign, 0, 0)))
    return service(
        "supermarket",
        69,
        parts,
        *points,
        pin("range_scan", "scanner", "scan"),
        pin("aisle", "display", "read", (0, -1, 0)),
        markings=(Marking("shelf", "display", "AISLE  06", style="display"),),
        family="delivery_robots",
    )


DELIVERY = {
    "parcel_delivery_robot": _parcel(),
    "clinic_courier_robot": _clinic(),
    "inventory_scan_robot": _inventory(),
}


def _lid():
    members = (
        B(indigo, 542, 478, 18, z=14, name="cover"),
        *rim(slate, 542, 478, 14, 16),
        *row(2, 214, B(slate, 24, 48, 39, z=32)),
        B(coral, 238, 40, 18, z=71, name="handle"),
    )
    return c.Design(
        "robot_accessories",
        "delivery",
        ("grasp", "cover"),
        2400,
        members,
        (),
        None,
        (pin("lift", "handle", "grasp"), pin("seat", "cover", "cover", (0, 0, -1))),
    )


ACCESSORIES = {"parcel_robot_lid": _lid()}
