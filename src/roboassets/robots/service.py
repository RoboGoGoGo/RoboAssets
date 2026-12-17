"""Indoor service robots. Decks, rails and optical heads are individual members."""

from .. import construction as c
from ..construction import Block as B
from ..construction import rim, rod, row
from ..model import Marking
from .hardware import (
    chassis,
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


def _waiter():
    parts = [
        *chassis(turquoise, 488, 550),
        B(shell, 398, 416, 60, z=216),
        *row(2, 366, B(slate, 32, 85, 800, y=113, z=276)),
        *row(2, 402, B(turquoise, 4, 49, 735, y=113, z=301)),
        B(shell, 398, 122, 52, y=113, z=1076),
        B(turquoise, 214, 85, 72, y=113, z=1128),
        B(shell, 248, 114, 32, y=113, z=1200),
        B(visor, 204, 12, 67, y=65, z=1131, name="order"),
        *stop(156, 113, 1128),
        *lidar(0, 113, 1232),
    ]
    levels = []
    for name, z in (("lower", 295), ("middle", 568), ("upper", 841)):
        parts.extend(
            (
                B(shell, 326, 422, 20, y=-40, z=z),
                B(slate, 302, 398, 4, y=-40, z=z + 20, name=name),
                *rim(turquoise, 326, 422, 16, 12, y=-40, z=z + 20),
                *row(2, 330, B(c.steel, 4, 64, 20, y=113, z=z)),
            )
        )
        levels.append(pin(name + "_tray", name, "load serve unload"))
    return service(
        "restaurant",
        46,
        parts,
        *levels,
        pin("ticket", "order", "read", (0, -1, 0)),
        pin("range_scan", "scanner", "scan"),
        markings=(Marking("table", "order", "TABLE  08", style="display"),),
    )


def _telepresence():
    return service(
        "office",
        24,
        (
            *chassis(indigo, 424, 454, 120),
            rod(shell, "z", 68, 328, z=192),
            rod(slate, "z", 18, 241, z=260),
            rod(indigo, "z", 74, 142, y=33, z=278),
            B(shell, 88, 82, 498, y=33, z=352),
            B(indigo, 94, 88, 28, y=33, z=850),
            B(c.steel, 62, 56, 355, y=33, z=878),
            B(slate, 110, 86, 48, y=33, z=1233),
            B(shell, 370, 66, 262, y=33, z=1281),
            B(visor, 338, 9, 207, y=-4.5, z=1310, name="screen"),
            *row(9, 11, rod(slate, "y", 3, 6, y=-1.5, z=1292)),
            *row(2, 374, rod(indigo, "x", 12, 96, y=33, z=1364)),
            B(indigo, 202, 52, 56, y=33, z=1543),
            *stereo("webcam", 0, 7, 1571, 110),
            *stop(-82, -45, 278),
        ),
        pin("camera", "webcam", "video", (0, -1, 0)),
        pin("call", "screen", "read call", (0, -1, 0)),
        markings=(Marking("status", "screen", "IN CALL\n09 : 41", style="display"),),
    )


def _concierge():
    return service(
        "lobby",
        37,
        (
            *chassis(shell, 450, 468),
            rod(slate, "z", 60, 348, z=216),
            rod(turquoise, "z", 20, 344, z=276),
            rod(shell, "z", 222, 308, z=296),
            rod(shell, "z", 138, 244, z=518),
            B(turquoise, 188, 178, 124, z=656),
            B(shell, 334, 218, 246, z=780),
            B(visor, 292, 14, 158, y=-116, z=824, name="map"),
            *row(2, 346, rod(turquoise, "x", 12, 125, z=848)),
            *row(2, 360, rod(slate, "x", 4, 88, z=866.5)),
            *row(7, 11, rod(slate, "y", 3, 5, y=-110.5, z=799)),
            rod(slate, "z", 40, 118, z=1026),
            rod(cyan, "z", 10, 119, z=1066),
            rod(shell, "z", 23, 136, z=1076),
            B(shell, 316, 222, 190, z=1099),
            B(visor, 294, 50, 152, y=-122, z=1118, name="face"),
            *row(2, 128, B(cyan, 27, 5, 55, y=-149.5, z=1178)),
            B(cyan, 47, 5, 6, y=-149.5, z=1152),
            *row(2, 332, rod(turquoise, "x", 16, 114, z=1137)),
            *row(2, 351, rod(slate, "x", 5, 73, z=1157.5)),
            *lidar(0, 0, 1289),
            *stop(115, 61, 1026),
        ),
        pin("directions", "map", "read select", (0, -1, 0)),
        pin("greeting", "face", "signal", (0, -1, 0)),
        pin("range_scan", "scanner", "scan"),
        markings=(Marking("welcome", "map", "INFORMATION\nLevel  1", style="display"),),
    )


SERVICE = {
    "tray_service_robot": _waiter(),
    "telepresence_robot": _telepresence(),
    "concierge_robot": _concierge(),
}
