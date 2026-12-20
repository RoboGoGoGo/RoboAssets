"""Dimensioned parts for individual task objects. Author in mm and grams."""

from dataclasses import dataclass, replace
from math import prod

from .finishes import BRASS, CITRUS, INK, IVORY, OAK, RED, STEEL, TEAL
from .materials import Material, Reading
from .model import Asset, Finish, Joint, Part
from .presets import BLUE, GOLD, LEAF, MINT, PLUM


@dataclass(frozen=True)
class Stock:
    material: str
    finish: Finish
    friction: float


steel = Stock("steel", STEEL, 0.39)
brass = Stock("brass", BRASS, 0.4)
wood = Stock("wood", OAK, 0.54)
rubber = Stock("rubber", Finish((35, 39, 41), 0.82), 0.89)
iron = Stock("steel", INK, 0.42)
white = Stock("polymer", IVORY, 0.46)
red = Stock("polymer", RED, 0.51)
blue = Stock("polymer", BLUE, 0.49)
green = Stock("polymer", LEAF, 0.48)
orange = Stock("polymer", CITRUS, 0.52)
yellow = Stock("polymer", GOLD, 0.48)
teal = Stock("polymer", TEAL, 0.5)
mint = Stock("polymer", MINT, 0.47)
fabric = Stock("textile", Finish((83, 108, 136), 0.9), 0.69)
linen = Stock("textile", Finish((215, 200, 169), 0.94), 0.66)
leather = Stock("leather", Finish((120, 65, 39), 0.64), 0.61)
purple = Stock("polymer", PLUM, 0.47)
porcelain = Stock("ceramic", Finish((241, 243, 237), 0.15), 0.41)
glass = Stock("glass", Finish((63, 114, 128), 0.13, 0.32), 0.31)


@dataclass(frozen=True)
class Block:
    stock: Stock
    width: float
    depth: float
    height: float
    x: float = 0
    y: float = 0
    z: float = 0  # bottom
    name: str = ""
    round_axis: str | None = None

    @property
    def center(self):
        return (self.x / 1000, self.y / 1000, (self.z + self.height / 2) / 1000)

    @property
    def size(self):
        return (self.width / 1000, self.depth / 1000, self.height / 1000)


def rod(stock, axis, length, diameter, x=0, y=0, z=0):
    """Circular visual with a conservative box contact envelope."""
    dims = [diameter] * 3
    dims["xyz".index(axis)] = length
    return Block(stock, *dims, x, y, z, round_axis=axis)


def row(count, pitch, part, axis="x"):
    """Repeat a member symmetrically about its center."""
    return tuple(
        replace(part, **{axis: getattr(part, axis) + pitch * (i - (count - 1) / 2)})
        for i in range(count)
    )


def rim(stock, w, d, h, t, *, x=0, y=0, z=0):
    """Four rails with clear center, outer dimensions w by d."""
    return (
        *row(2, w - t, Block(stock, t, d, h, x, y, z)),
        *row(2, d - t, Block(stock, w - 2 * t, t, h, x, y, z), "y"),
    )


def feet(stock, w, d, h, t, z=0):
    return tuple(
        Block(stock, t, t, h, i * (w - t) / 2, j * (d - t) / 2, z) for i in (-1, 1) for j in (-1, 1)
    )


@dataclass(frozen=True)
class Motion:
    name: str
    axis: tuple
    travel: float  # mm or radians
    grams: float
    members: tuple
    resistance: float
    pivot: tuple | None = None  # in mm
    handle_member: int = 0  # Use an off-axis grip for a rotating assembly.


@dataclass(frozen=True)
class Design:
    family: str
    environment: str
    actions: tuple
    grams: float
    members: tuple
    drives: tuple
    behavior: str | None
    sites: tuple = ()
    markings: tuple = ()
    sensors: tuple = ()

    @property
    def motion(self):
        return "free" if self.grams else ("articulated" if self.drives else "fixed")

    @property
    def materials(self):
        return tuple(
            sorted(
                {b.stock.material for b in self.members}
                | {b.stock.material for m in self.drives for b in m.members}
            )
        )

    def build(self, name, finish=None):
        free = self.grams > 0
        parts = []
        joints = []

        def add(b, link, mass=0):
            color = (
                finish
                if finish is not None and b.stock == self.members[0].stock
                else b.stock.finish
            )
            mat = Material(b.stock.material, Reading(b.stock.friction))
            parts.append(
                Part(
                    b.name or f"{link}_{len(parts)}",
                    b.center,
                    b.size,
                    color,
                    link,
                    mass,
                    b.stock.friction,
                    bevel=min(
                        0.035 if b.stock in (leather, linen, fabric) else 0.006, min(b.size) * 0.19
                    ),
                    collision=not free,
                    round_axis=b.round_axis,
                    material=None if free else mat,
                )
            )

        for b in self.members:
            add(b, "body" if free else "fixed")
        if not free and not self.drives and not any(p.name == "top" for p in parts):
            # Prefer the highest unobstructed flat surface for placement.
            choices = sorted(
                (
                    i
                    for i, p in enumerate(parts)
                    if min(p.size[:2]) >= 0.04 + 2 * p.bevel - 1e-9 and min(p.size[:2]) >= 0.051
                ),
                key=lambda i: parts[i].center[2] + parts[i].half[2],
                reverse=True,
            )
            for i in choices:
                x, y, z = parts[i].center
                top = z + parts[i].half[2]
                if all(
                    p.center[2] + p.half[2] <= top + 1e-9
                    or abs(p.center[0] - x) >= p.half[0] + 0.02
                    or abs(p.center[1] - y) >= p.half[1] + 0.02
                    for p in parts
                ):
                    parts[i] = replace(parts[i], name="top")
                    break
        if free:
            lo = [min(p.center[i] - p.half[i] for p in parts) for i in range(3)]
            hi = [max(p.center[i] + p.half[i] for p in parts) for i in range(3)]
            offset = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
            parts = [
                replace(p, center=tuple(v - u for v, u in zip(p.center, offset, strict=True)))
                for p in parts
            ]
            size = tuple(v - u for v, u in zip(hi, lo, strict=True))
            main = max(self.members, key=lambda b: prod(b.size)).stock
            parts.insert(
                0,
                Part(
                    "proxy",
                    (0, 0, size[2] / 2),
                    size,
                    main.finish,
                    "body",
                    self.grams / 1000,
                    main.friction,
                    visible=False,
                    material=Material(main.material, Reading(main.friction)),
                ),
            )
        for drive in self.drives:
            volume = sum(prod(b.size) for b in drive.members)
            for b in drive.members:
                add(b, drive.name, drive.grams / 1000 * prod(b.size) / volume)
            pivot = None if drive.pivot is None else tuple(x / 1000 for x in drive.pivot)
            travel = drive.travel / 1000 if pivot is None else drive.travel
            joints.append(
                Joint(
                    drive.name,
                    drive.axis,
                    travel,
                    drive.members[drive.handle_member].center,
                    pivot,
                    damping=3 if pivot is None else 0.26,
                    resistance=drive.resistance,
                )
            )
        return Asset(
            name, parts, joints, sites=self.sites, markings=self.markings, sensors=self.sensors
        )


def register(index, environment, family):
    def define(name, grams, actions, *members, behavior=None):
        if name in index:
            raise ValueError(f"Duplicate design {name}")
        drives = tuple(m for m in members if isinstance(m, Motion))
        blocks = tuple(m for m in members if isinstance(m, Block))
        if len(blocks) + len(drives) != len(members) or not blocks or (drives and grams):
            raise ValueError(f"Invalid assembly {name}")
        index[name] = Design(
            family, environment, tuple(actions.split()), grams, blocks, drives, behavior
        )

    return define
