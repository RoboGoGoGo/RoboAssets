"""Handheld pizza wheels. Part coordinates are in mm, +Y from handle to wheel.

A free tool and its bench rig use the same surfaces. The wheel rotates on
a captive axle. Only the annular blade turns, not the peened heads.
"""

from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from ..flatware import _curve
from ..model import Asset, Joint, Part, Site
from . import wheel_grips as grips
from .forms import _join, _strip
from .parts import Model

UPPFYLLD = "ikea_20578260"
HAVSTULPAN = "pbr_havstulpan_pizza_cutter"
OXO = "pizza_wheel"


@dataclass(frozen=True)
class Wheel:
    pivot: tuple
    radius: float
    gauge: float
    bore: float
    mass: float
    description: str
    materials: tuple

    @property
    def blade_mass(self):
        """Stainless blank less the material ground off the bevel, in grams."""
        return np.pi * ((self.radius - 0.8) ** 2 - self.bore**2) * self.gauge * 0.0079


WHEELS = {
    OXO: Wheel(
        (-22.5, 188.7, 4.0),
        50.8,
        1.14,
        3.07,
        207,
        "Offset four-inch wheel with a ribbed grip and a canted thumb shield",
        ("elastomer", "die-cast zinc", "stainless steel"),
    ),
    HAVSTULPAN: Wheel(
        (0, 174, 0),
        48,
        0.96,
        2.44,
        130,
        "Curved beech grip with a twin-pinned tang and rolled steel guard",
        ("beech", "stainless steel"),
    ),
    UPPFYLLD: Wheel(
        (0, 142, 0),
        36,
        0.64,
        2.18,
        48,
        "Tapered molded handle with a curved stop and a split fork",
        ("polypropylene", "stainless steel"),
    ),
}


def _pairs(rows):
    for i in range(len(rows) - 1):
        yield rows[i : i + 2]


def _turn(profile, xy, count):
    """Circular sections about a Z axle, profile in (height, radius) pairs."""
    z, r = np.asarray(profile).T[:, :, None]
    t = np.arange(count) * (2 * np.pi / count)
    x, y = xy
    return np.stack(
        (x + r * np.cos(t), y + r * np.sin(t), np.broadcast_to(z, (len(z), count))), axis=2
    )


def _blade(w):
    x, y, z = w.pivot
    h, r, b = w.gauge / 2, w.radius, w.bore
    # Hone both faces, including a narrow land at the edge. The short runs
    # either side of the flat prevent the edge normals bleeding into the face.
    profile = [
        (0, r),
        (0.047, r - 0.024),
        (h - 0.016, r - 1.64),
        (h, r - 1.78),
        (h, r - 1.97),
        (h, b + 0.26),
        (h, b + 0.07),
        (h - 0.062, b),
        (0, b),
    ]
    loops = profile + [(-a, radius) for a, radius in profile[-2::-1]]
    mesh = _join([_strip(_turn(loops, (x, y), 192) + [0, 0, z])])
    # A free cutter has a captured axle filling the bore. Resolve the bevel
    # on each side without tessellating the contact surface into radial slivers.
    shell = _turn([(-h, r - 1.7), (0, r), (h, r - 1.7)], (x, y), 96) + [0, 0, z]
    return "honed_steel", mesh, tuple(_pairs(shell))


def _axle(w, bottom, top, *, cup=False):
    """Pinched shoulders keep the blade away from the stationary fork."""
    x, y, z = w.pivot
    h = w.gauge / 2 + 0.16
    r = w.bore - 0.18
    profile = [(z - h, r + 1.0), (z - h, r), (z + h, r), (z + h, r + 1.0)]
    pin = bottom + profile + top
    rings = _turn(pin, (x, y), 64)
    # Pad contact uses the outside envelope of the shallow recess in the pin.
    shell = _turn([bottom[0], bottom[-1], top[0], top[-5] if cup else top[-1]], (x, y), 12)
    return "chrome", _strip(rings, ends=True), tuple(_pairs(shell))


def _loft(rows, axis, p, count, *, smooth):
    """Rounded cross sections of a molding or pressed strip, along X or Y."""
    a = np.asarray(rows)
    if smooth:
        u = np.linspace(0, len(a) - 1, (len(a) - 1) * 4 + 1)
        a = np.stack([_curve(u, np.c_[np.arange(len(a)), k]) for k in a.T], axis=1)
    x, y, z, w, h = a.T[:, :, None]
    t = np.arange(count) * 2 * np.pi / count
    u = w * grips._power(np.sin(t), p)
    v = h * grips._power(np.cos(t), p)
    if axis == "x":
        return np.stack((x + 0 * u, y - u, z + v), axis=2)
    return np.stack((x + u, y + 0 * u, z + v), axis=2)


def _mold(coat, rows, axis, p):
    mesh = _strip(_loft(rows, axis, p, 48, smooth=True), ends=True)
    contact = _loft(rows, axis, p, 16, smooth=False)
    return coat, mesh, tuple(_pairs(contact))


def _uppfylld(w):
    coat = "uppfylld_white"
    handle = grips.UPPFYLLD
    rolled = (
        (3.55, 0),
        (2.18, 0.12),
        (1.26, 0.48),
        (0.57, 1.11),
        (0.14, 1.94),
        (0.0, 2.92),
        (0.0, 3.44),
    )
    yield coat, handle.surface(10.85, rolled, stamp=36.8), tuple(handle.blocks())
    # A domed finger stop bridges both halves of the fork behind the wheel.
    half = [
        (0, 100.25, 0, 3.72, 6.35),
        (7, 100.52, 0, 3.72, 6.35),
        (12.4, 101.19, 0, 3.69, 6.35),
        (15.8, 102.06, 0, 3.55, 6.16),
        (17.54, 102.46, 0, 2.98, 5.29),
        (18.83, 102.59, 0, 1.77, 3.61),
        (19.16, 102.61, 0, 0.93, 2.04),
        (19.25, 102.62, 0, 0.23, 0.67),
    ]
    yield _mold(coat, np.vstack((np.asarray(half[:0:-1]) * [-1, 1, 1, 1, 1], half)), "x", 0.88)
    for side in (1, -1):
        stations = [
            (101.4, 11.24, 6.23),
            (104.44, 10.56, 6.16),
            (106.4, 10.01, 6.03),
            (117.0, 9.54, 5.86),
            (142, 8.26, 5.58),
            (144.81, 7.75, 5.55),
            (147.65, 5.98, 5.34),
            (149.42, 3.65, 4.76),
            (150.06, 1.94, 3.83),
            (150.29, 0.97, 2.355),
            (150.34, 0.24, 1.245),
        ]
        rows = [
            (0, y, side * (height + 0.88) / 2, width, (height - 0.88) / 2)
            for y, width, height in stations
        ]
        yield _mold(coat, rows, "y", 0.53)
    yield _axle(
        w,
        [(-5.97, 1.86), (-5.88, 2.47), (-5.66, 2.83), (-5.27, 2.91)],
        [
            (5.25, 2.99),
            (5.69, 2.98),
            (5.94, 2.77),
            (6.01, 2.48),
            (5.97, 2.09),
            (5.88, 1.89),
            (5.76, 1.51),
            (5.6, 0.69),
        ],
        cup=True,
    )


def _steel_guard(coarse):
    # Roll a one-millimetre blank around the blade and soften both ends.
    ends = [
        (0, 0.22, 3.28),
        (0.23, 0.48, 5.03),
        (1.42, 0.54, 7.46),
        (3.56, 0.54, 9.14),
        (6.95, 0.54, 10.0),
    ]
    width = 84.8
    rows = (
        ends
        + [(x, 0.54, 10) for x in np.linspace(10, width - 10, 11)]
        + [(width - x, r, h) for x, r, h in ends[::-1]]
    )
    blank = _loft(
        [(x, 0, 0, r, h) for x, r, h in rows], "x", 0.35, 12 if coarse else 36, smooth=not coarse
    )
    x, y, z = np.moveaxis(blank, 2, 0)
    angle = (x - 24.55) / 53.22
    return np.stack(((53.22 - y) * np.sin(angle), 174 - (53.22 - y) * np.cos(angle), z), axis=2)


def _havstulpan_tang(coarse):
    # Curved steel blank drawn down toward the bearing. The step at the
    # narrow end offsets the flat crown of the rivet from the pressing.
    rows = [
        (-0.74, -53.26, 8.36, 14.6, 0.96),
        (-0.29, -52.51, 7.59, 14.33, 1),
        (-0.02, -51.74, 6.33, 13.83, 0.99),
        (0.03, -50.69, 5.92, 13.27, 0.9),
        (0.21, -48, 5.78, 12.22, 0.84),
        (1.1, -41, 5.23, 10.33, 0.81),
        (2.28, -31, 4.35, 8.87, 0.81),
        (2.58, -22, 3.52, 7.94, 0.81),
        (2.27, -13, 3.1, 7.49, 0.82),
        (2.11, -10.48, 3, 7.41, 0.82),
        (1.95, -9.38, 2.6, 7.31, 0.86),
        (1.79, -8.27, 1.88, 7.26, 0.87),
        (1.58, -7.21, 1.74, 7.22, 0.83),
        (0.01, 0, 1.73, 7.1, 0.82),
        (-0.56, 2.83, 1.73, 6.49, 0.82),
        (-0.71, 5.34, 1.73, 4.66, 0.82),
        (-0.59, 6.7, 1.73, 2.51, 0.77),
        (-0.51, 7.07, 1.73, 1.3, 0.63),
        (-0.49, 7.19, 1.73, 0.52, 0.39),
    ]
    a = np.deg2rad(22.12)
    u, s, z = np.moveaxis(_loft(rows, "y", 0.35, 12 if coarse else 48, smooth=not coarse), 2, 0)
    if not coarse:
        s += np.clip((-s - 15) / 27, 0, 1) * (53.22 - np.sqrt(53.22**2 - u * u))
    return np.stack((u * np.cos(a) - s * np.sin(a), 174 + u * np.sin(a) + s * np.cos(a), z), axis=2)


# The curved back of the steel tang stands just proud of the two wood scales.
TANG_REVEAL = 0.10


def _havstulpan(w):
    yield "cutter_beech", grips.beech(), tuple(grips.beech_blocks())
    # Only the edge of the buried tang is visible along the curved back.
    strip = []
    for y in (65, 65.6, 71, 78, 85, 90, 96, 101, 106, 111, 116, 119.9):
        x = grips.HAVSTULPAN.section(y)[1]
        strip.append((x + TANG_REVEAL - 0.58, y, 0, 0.58, 0.6 if y == 65 else 0.88))

    def edge(coarse):
        band = _loft(strip, "y", 0.46, 8 if coarse else 24, smooth=not coarse)
        edge = np.array([grips.beech_tip(row) for row in band])
        if coarse:
            edge[:, :, 1] = edge[:, :, 1].mean(axis=1, keepdims=True)
        return edge

    yield "steel", _strip(edge(False), ends=True), tuple(_pairs(edge(True)))
    for pin in ((20.9, 90.47), (22.66, 112.12)):
        profile = [
            (-10.07, 2.97),
            (-10.03, 3.12),
            (-9.97, 3.21),
            (-9.82, 3.24),
            (9.82, 3.24),
            (9.97, 3.21),
            (10.03, 3.12),
            (10.07, 2.97),
        ]
        yield (
            "steel",
            _strip(_turn(profile, pin, 48), ends=True),
            (_turn([(-10.07, 3.21), (10.07, 3.21)], pin, 12),),
        )
    for form in (_steel_guard, _havstulpan_tang):
        yield "chrome", _strip(form(False), ends=True), tuple(_pairs(form(True)))
    yield _axle(
        w,
        [(-2.64, 2.56), (-2.52, 3.12), (-2.29, 3.54), (-1.95, 3.7), (-0.94, 3.7)],
        [(2.29, 2.46), (2.7, 2.45), (2.87, 2.39), (2.94, 2.14)],
    )


def _thumb_guard(coarse):
    # The die casting flares outward from the narrow collar, then curls
    # back to a sloping lip. The back rim reaches past the blade on one side.
    sections = [
        (0, 121.44, 0, 18.46, 15.43),
        (0.23, 122.82, 0, 19.03, 15.67),
        (0.94, 124.91, 0, 20.7, 15.86),
        (2.14, 127.31, 0, 24.32, 16.23),
        (4.74, 129.07, 0, 31.04, 16.83),
        (5.69, 129.78, 0, 32.74, 17.0),
        (5.96, 130.56, 0, 33.04, 17.0),
        (5.94, 131.87, 0, 32.97, 16.87),
        (5.83, 132.43, 0, 32.48, 16.57),
        (5.23, 132.83, 0, 30.29, 15.71),
        (4.32, 133.67, 0, 22.64, 12.23),
        (3.12, 134.1, -0.39, 15.4, 9.75),
        (2.14, 135.07, -1.73, 11.25, 7.11),
    ]
    a = _loft(sections, "y", 0.85, 16 if coarse else 56, smooth=not coarse)
    tilt = np.clip((a[:, :, 1] - 121.44) / 7.63, 0, 1)
    a[:, :, 1] += 0.17 * tilt * (a[:, :, 0] - 5.96)
    return a


def _oxo(w):
    yield from grips.oxo_grip()
    yield "chrome", _strip(_thumb_guard(False), ends=True), tuple(_pairs(_thumb_guard(True)))
    # The wheel is offset from both grip axes. Only the back has a support arm.
    arm = [
        (2.32, 131.1, -1.39, 10.56, 7.01),
        (2.37, 134.99, -2.07, 10.89, 6.61),
        (2.09, 137.16, -2.71, 10.26, 5.7),
        (1.54, 141.71, -2.86, 9.56, 5.58),
        (0.09, 149.67, -2.89, 8.98, 5.45),
        (-2.47, 158.17, -2.8, 8.6, 5.31),
        (-6.31, 166.74, -2.68, 8.35, 5.27),
        (-11.13, 174.89, -2.51, 8.37, 5.18),
        (-17.78, 182.97, -2.34, 8.62, 5.12),
        (-22.19, 188.59, -2.32, 8.42, 5.12),
        (-23.49, 192.74, -2.2, 7.05, 4.62),
        (-23.27, 195.48, -2.02, 4.73, 3.69),
        (-22.78, 196.64, -1.99, 2.36, 2.33),
        (-22.45, 197.04, -1.92, 0.63, 0.69),
    ]
    yield _mold("chrome", arm, "y", 0.83)
    yield _axle(
        w,
        [(-7.95, 1.57), (-7.84, 2.18), (-7.59, 2.66), (-7.05, 2.78)],
        [
            (4.97, 6.11),
            (5.16, 6.63),
            (5.44, 6.93),
            (6.53, 6.94),
            (6.91, 6.78),
            (7.38, 6.21),
            (7.69, 4.45),
            (7.82, 2.28),
        ],
    )


@lru_cache
def _pieces(name):
    w = WHEELS[name]
    frame = {UPPFYLLD: _uppfylld, HAVSTULPAN: _havstulpan, OXO: _oxo}[name]
    return (*frame(w), _blade(w))


def _mesh(name, i):
    return _pieces(name)[i][1]


def _grip(name):
    if name == OXO:
        r = _curve(60, grips.OXO.width)
        return -r, r, 60, grips.OXO.bore
    handle = {UPPFYLLD: grips.UPPFYLLD, HAVSTULPAN: grips.HAVSTULPAN}[name]
    low_x, r, _ = handle.section(handle.land)
    if name == HAVSTULPAN:
        r += TANG_REVEAL
    return low_x, r, handle.land, handle.radius


class Cutter(Model):
    def __init__(self, name):
        super().__init__()
        self.mass = WHEELS[name].mass
        for i, (coat, _, _) in enumerate(_pieces(name)):
            self.sculpt(coat, _mesh, name, i)
        self.grasp(0)
        centers = np.array([s.center for s in self.shapes])
        half = np.array([s.size for s in self.shapes]) * 0.5
        lo = (centers - half).min(0)
        hi = (centers + half).max(0)
        self.root = np.r_[(lo[:2] + hi[:2]) / 2, lo[2]]

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        w = WHEELS[name]
        low_x, r, land, _ = _grip(name)
        pin = np.asarray(w.pivot)
        sites = []
        left, right = ("grasp_left", "grasp_right") if name == OXO else ("left_side", "right_side")
        for i, key, action, pt in (
            (1, left, "grasp", [low_x, land, 0]),
            (2 if name == HAVSTULPAN else 1, right, "grasp", [r, land, 0]),
            (-1, "rim", "roll", pin + [0, w.radius, 0]),
        ):
            p = a.parts[i]
            relative = ((pt - self.root) * 0.001 - p.center) / p.half
            sites.append(Site(key, p.name, (action,), np.clip(relative, -1, 1)))
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe(name):
    return Cutter(name)


def blocks(name):
    root = recipe(name).root
    for i, (_, _, hulls) in enumerate(_pieces(name)):
        for hull in hulls:
            yield np.reshape(hull, (-1, 3)) - root, i


def _frame_box(name, points, index):
    """Fit a box without letting its inner corner occlude the hanging hole."""
    lo, hi = points.min(0), points.max(0)
    if index == 0:
        if name == OXO:
            x, y, r = -3.1, grips.OXO.eye, grips.OXO.bore
        else:
            handle = grips.UPPFYLLD if name == UPPFYLLD else grips.HAVSTULPAN
            x, y, r = 0, handle.eye, handle.radius
        x, y = np.array([x, y]) - recipe(name).root[:2]
        dy = max(0, lo[1] - y, y - hi[1])
        if dy < r - 1e-9:
            width = np.sqrt(r**2 - dy**2)
            if lo[0] >= x - 1e-9:
                lo[0] = max(lo[0], x + width)
            elif hi[0] <= x + 1e-9:
                hi[0] = min(hi[0], x - width)
            else:
                raise ValueError("Handle block crosses the hanging hole")
    return lo, hi


@lru_cache
def rolling_rig(name):
    """Hold the handle stationary with two turns of passive travel at the axle."""
    w = WHEELS[name]
    tool = recipe(name)
    free = tool.asset(name)
    if name == OXO:
        free = design(tool.mass, np.array(free.parts[0].size) * 1000).build(name)
    parts = [replace(p, link="fixed") for p in free.parts[1:-1]]
    blade = replace(free.parts[-1], link="wheel")
    parts.append(blade)
    parts_for_frame = free.parts[1:-2]
    for i, (points, index) in enumerate(blocks(name)):
        # The pin sits inside the bore, which the native cylinder fills.
        if index >= len(parts_for_frame):
            break
        lo, hi = _frame_box(name, points, index)
        p = parts_for_frame[index]
        parts.append(
            Part(
                f"frame_{i}",
                (hi + lo) * 0.0005,
                (hi - lo) * 0.001,
                p.finish,
                friction=p.friction,
                visible=False,
            )
        )
    center = (w.pivot - tool.root) * 0.001
    parts.append(
        Part(
            "rolling_edge",
            center,
            [w.radius / 1000, w.gauge / 1000],
            blade.finish,
            "wheel",
            w.blade_mass / 1000,
            friction=0.48,
            visible=False,
        )
    )
    joint = Joint(
        "wheel",
        (0, 0, 1),
        4 * np.pi,
        center + [0, w.radius / 1000, 0],
        center,
        damping=0.000008,
        resistance=0.000012,
    )
    return Asset(name, parts, [joint], behavior="rolling_wheel", sites=free.sites)


def metadata(name, factor):
    w = WHEELS[name]

    def mm(v):
        return round(float(v) * factor, 3)

    data = {
        "shape": w.description,
        "materials": list(w.materials),
        "eye_mm": mm(_grip(name)[3] * 2),
        "blade": {
            "diameter_mm": mm(w.radius * 2),
            "thickness_mm": mm(w.gauge),
            "center_mm": [mm(x) for x in w.pivot - recipe(name).root],
        },
    }
    if factor == 1:
        joint = rolling_rig(name).joints[0]
        data["mechanism"] = {
            "joint": joint.name,
            "fidelity": "L2",
            "axis": list(joint.axis),
            "pivot_mm": [mm(x * 1000) for x in joint.pivot],
            "travel_rad": joint.travel,
            "spring_return": False,
        }
    return data


def design(grams, dimensions):
    """Use the contoured wheel in the consumer pack with its existing grip names."""
    from ..construction import Block, Design, Stock

    tool = recipe(OXO)
    a = tool.asset(OXO)
    if grams != tool.mass or not np.allclose(np.asarray(a.parts[0].size) * 1000, dimensions):
        raise ValueError("OXO wheel dimensions differ from the consumer catalog")
    members = []
    for i, p in enumerate(a.parts[1:]):
        kind, mu = ("rubber", 0.89) if i < 6 else ("zinc", 0.41) if i < 8 else ("steel", 0.39)
        x, y, z = tool.shapes[i].center
        w, d, h = tool.shapes[i].size
        members.append(Block(Stock(kind, p.finish, mu), w, d, h, x, y, z - h / 2, name=p.name))
    return Design(
        "prep_utensils",
        "kitchen",
        ("grasp", "place", "roll"),
        grams,
        tuple(members),
        (),
        None,
        sites=a.sites,
    )


def rim_contacts(part, center, rotation, name):
    """Native fixtures take boxes and spheres. Inscribe a 72-sided wheel.

    Tangent boxes share outer corners and overlap the square core. Split
    the blade mass to give the assembly the axial inertia of a solid disk.
    """
    from robophysics.scene import Fixed

    radius, gauge = part.size
    count = 72
    inner = radius / 2
    outer = radius * np.cos(np.pi / count)
    tangent = radius * np.sin(np.pi / count)
    length = (outer - inner) / 2
    offset = (outer + inner) / 2
    hub_inertia = 2 * inner**2 / 3
    rim_inertia = offset**2 + (length**2 + tangent**2) / 3
    share = (radius**2 / 2 - hub_inertia) / (rim_inertia - hub_inertia)
    hub = Fixed(
        center,
        name=name + ".hub",
        rotation=rotation,
        friction=part.friction,
        half_extents=(inner, inner, gauge / 2),
    )
    yield hub, part.mass * (1 - share)
    for i in range(count):
        a = 2 * np.pi * i / count
        c, s = np.cos(a), np.sin(a)
        axes = rotation @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        patch = Fixed(
            center + axes[:, 0] * offset,
            name=f"{name}.rim_{i}",
            rotation=axes,
            friction=part.friction,
            half_extents=(length, tangent, gauge / 2),
        )
        yield patch, part.mass * share / count
