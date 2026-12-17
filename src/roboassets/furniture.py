"""Structural presets. Width, depth and height in millimetres."""

from dataclasses import dataclass

from . import catalog, elements, workspace
from .assembly import assemble
from .finishes import INK, IVORY, OAK, RAIL, STEEL
from .model import Asset, Finish, Part
from .presets import records
from .scene import Place


@dataclass(frozen=True)
class Fixture:
    family: str
    motion: str
    size: tuple
    finish: Finish
    count: int


FIXTURES = {
    name: Fixture(group["family"], group["motion"], size, finish, count)
    for name, group, size, finish, count in records("fixtures")
}


def _pallet(w, d, h, finish, count):
    # Use one load-bearing surface over the boards to prevent seam contacts.
    t = 0.021
    parts = [Part("top", (0, 0, h - t / 2), (w, d, t), finish, visible=False)]
    for i in range(count):
        y = (i - (count - 1) / 2) * d / count
        parts.append(
            Part(
                f"deck_{i}",
                (0, y, h - t / 2),
                (w, d / count - 0.014, t),
                finish,
                collision=False,
                bevel=0.002,
            )
        )
    for i, x in enumerate((-0.411 * w, 0, 0.411 * w)):
        parts.append(Part(f"runner_{i}", (x, 0, t / 2), (w * 0.144, d, t), finish, bevel=0.002))
        for j, y in enumerate((-0.406 * d, 0, 0.406 * d)):
            parts.append(
                Part(
                    f"block_{i}_{j}",
                    (x, y, (h - t) / 2),
                    (w * 0.12, d * 0.134, h - 3 * t),
                    OAK,
                    bevel=0.003,
                )
            )
    for j, y in enumerate((-0.406 * d, 0, 0.406 * d)):
        parts.append(Part(f"rail_{j}", (0, y, h - t * 1.5), (w, 0.15 * d, t), finish, bevel=0.002))
    return Asset("pallet", parts)


def _cubbies(w, d, h, finish, count):
    rows = max(1, round(h / 0.375))
    t = 0.018
    pitch = (h - t) / rows
    parts = [Part("back", (0, d / 2 - t / 2, h / 2), (w, t, h), finish)]
    for i in range(rows + 1):
        parts.append(
            Part(f"shelf_{i}", (0, -t / 2, i * pitch + t / 2), (w, d - t, t), finish, bevel=0.002)
        )
    for i in range(count + 1):
        x = (i / count - 0.5) * (w - t)
        for j in range(rows):
            parts.append(
                Part(
                    f"divider_{i}_{j}",
                    (x, -t / 2, (j + 0.5) * pitch + t / 2),
                    (t, d - t, pitch - t),
                    finish,
                    bevel=0.002,
                )
            )
    return Asset("cubbies", parts)


def _table(w, d, h, finish, count):
    parts = [Part("top", (0, 0, h - 0.022), (w, d, 0.044), finish, bevel=0.006)]
    for i in range(4):
        x = (1 if i % 2 else -1) * (w / 2 - 0.059)
        y = (1 if i > 1 else -1) * (d / 2 - 0.059)
        parts.extend(
            [
                Part(
                    f"post_{i}",
                    (x, y, (h - 0.044) / 2),
                    (0.058, 0.058, h - 0.044),
                    INK,
                    bevel=0.005,
                ),
                Part(
                    f"foot_{i}",
                    (x, y, 0.024),
                    (0.062, 0.062, 0.048),
                    STEEL,
                    collision=False,
                    bevel=0.002,
                ),
            ]
        )
    for i in range(count):
        z = h * (0.215 + i * 0.369)
        parts.append(
            Part(f"lower_{i}", (0, 0, z), (w - 0.18, d - 0.052, 0.024), finish, bevel=0.003)
        )
        for j, sign in enumerate((-1, 1)):
            parts.append(
                Part(
                    f"brace_{i}_{j}",
                    (sign * (w / 2 - 0.098), 0, z - 0.024),
                    (0.038, d - 0.095, 0.024),
                    STEEL,
                    bevel=0.002,
                )
            )
    return Asset("table", parts)


def _cabinet(w, d, h, finish, count, locker):
    levels = count if locker else 1
    shelves = count - 1 if locker else abs(count)
    parts = [elements.cabinet_frame(width=w, depth=d, height=h, finish=finish, shelves=shelves)]
    pitch = (h - 0.134) / levels
    for i in range(levels):
        side = "left" if count > 0 else "right"
        door = elements.door(width=w, height=pitch - 0.006, finish=finish, side=side)
        if locker:
            extras = []
            for k in range(3):
                extras.append(
                    Part(
                        f"slot_{k}",
                        (0, 0.007, pitch - 0.056 - 0.014 * k),
                        (w * 0.44, 0.004, 0.006),
                        INK,
                        "hinge",
                        collision=False,
                        bevel=0.001,
                    )
                )
            extras.append(
                Part(
                    "label",
                    (-w * 0.22, 0.007, pitch * 0.52),
                    (0.061, 0.004, 0.035),
                    IVORY,
                    "hinge",
                    collision=False,
                )
            )
            door = Asset("vented", door.parts + tuple(extras), door.joints)
        key = f"door_{i}" if locker else "door"
        parts.append(Place(key, door, (0, -d / 2, 0.101 + pitch * i)))
    return assemble("cabinet", parts)


def _bench(w, d, h, finish, count):
    base = workspace.desk(width=w, depth=d, height=h, finish=finish)
    parts = []
    for i, sign in enumerate((-1, 1)):
        parts.append(
            Part(
                f"upright_{i}",
                (sign * (w / 2 - 0.056), d / 2 - 0.043, 0.224),
                (0.044, 0.052, 0.448),
                INK,
                bevel=0.004,
            )
        )
    parts.append(
        Part("bridge", (0, d / 2 - 0.131, 0.465), (w - 0.04, 0.252, 0.034), RAIL, bevel=0.003)
    )
    bridge = Place("riser", Asset("bridge", parts), (0, 0, h))
    tray = bridge.on(
        "bridge",
        "sorter",
        catalog.organizer(
            width=min(w - 0.16, 1.14), depth=0.211, height=0.103, cells=count, finish=finish
        ),
    )
    return assemble("bench", [base, bridge, tray])


def build_fixture(name):
    spec = FIXTURES[name]
    w, d, h = (x / 1000 for x in spec.size)
    finish, n = spec.finish, spec.count
    family = spec.family
    if family == "sorting":
        return catalog.organizer(width=w, depth=d, height=h, finish=finish, cells=n)
    if family == "racks":
        return catalog.rack(width=w, depth=d, height=h, finish=finish, levels=n)
    if family == "drawer_banks":
        return catalog.storage(width=w, depth=d, height=h, finish=finish, drawers=n)
    if family in ("lockers", "cupboards"):
        return _cabinet(w, d, h, finish, n, family == "lockers")
    if family == "desks":
        table = _table(w, d, h, finish, 0)
        # The pedestal fits inside both right posts and clears the work surface.
        bank = catalog.storage(
            width=0.398, depth=d - 0.224, height=h - 0.052, drawers=n, finish=finish
        )
        return assemble("desk", [table, Place("pedestal", bank, (w / 2 - 0.31, -0.016, 0))])
    builder = {"pallets": _pallet, "tables": _table, "workbenches": _bench, "cubbies": _cubbies}
    return builder[family](w, d, h, finish, n)
