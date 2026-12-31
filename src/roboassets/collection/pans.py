"""Open skillet, frying pan and wok. Profiles and handle sections are in millimetres."""

from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from ..model import Radial
from .forms import _join, _strip


@dataclass(frozen=True)
class Pan:
    length: float
    helper: float  # distance from burner centre to the outer end of the short handle
    foot: float
    wall: tuple  # (height above support, outside radius, inside radius)
    grams: int
    sku: str

    def hull(self):
        """Convex contacts in metres around an open, 24-sided cooking vessel."""
        sections = tuple(tuple(v / 1000 for v in row) for row in self.wall)
        return Radial(self.foot / 1000, sections, sides=24)

    def metadata(self):
        """Local fit measurements for a level pan, independent of handle shape."""
        floor, radius = self.wall[0][0], self.wall[0][2]
        return {
            "sku": self.sku,
            "burner_x_m": -self.offset / 1000,
            "diameter_mm": self.radius * 2,
            "opening_mm": self.wall[-1][2] * 2,
            "rim_height_mm": self.height,
            "floor_height_mm": floor,
            "flat_diameter_mm": radius * 2,
            "depth_mm": round(self.height - floor, 2),
            "interior_ml": round(self.hull().capacity * 1e6),
        }

    @property
    def offset(self):
        """Burner to centre of the complete assembly, along the long handle."""
        return round(self.length / 2 - self.helper, 6)

    @property
    def height(self):
        return self.wall[-1][0]

    @property
    def radius(self):
        return self.wall[-1][1]


# Keep the cooking floor and the outside wall in the same coordinate frame for
# the PBR surfaces, native contacts, burner placement and kitchen measurements.
SKILLET = Pan(
    409.4,
    162,
    99,
    (
        (5.2, 106, 96),
        (7, 108, 102),
        (11, 111, 106),
        (19, 115, 110.5),
        (39, 124.5, 120),
        (48, 129, 124.7),
        (50.8, 130, 125.4),
    ),
    2427,
    "L8SK3",
)
FRYING_PAN = Pan(
    560,
    200,
    117,
    (
        (5, 122, 111),
        (6.5, 124, 118),
        (10, 127, 123),
        (17, 132, 128.5),
        (33, 142, 138.6),
        (55, 155, 151.7),
        (58, 157, 154),
        (60, 160, 156),
    ),
    1320,
    "605.807.08",
)
WOK = Pan(
    580,
    202,
    69,
    (
        (5, 76, 66),
        (7, 83, 74),
        (11, 94, 86),
        (19, 109, 103.5),
        (32, 126, 122),
        (48, 140, 136.7),
        (66, 149, 145.9),
        (85, 154, 151.2),
        (106, 157, 154.3),
        (110, 160, 156),
    ),
    1140,
    "705.807.17",
)
PANS = {"pbr_cast_iron_skillet": SKILLET, "pbr_frying_pan": FRYING_PAN, "pbr_steel_wok": WOK}


def _spouts():
    """Continue both faces of the casting through two opposed pouring lips."""
    a = np.arange(160) * np.pi / 80
    flare = np.exp(-((np.cos(a) / 0.145) ** 2))
    rings = []
    for z, r, bend in (
        (39, 124.5, 0),
        (41, 125.5, 0.1),
        (44, 127, 0.42),
        (48, 129, 0.9),
        (49.8, 130, 1),
        (50.5, 129.6, 1),
        (50.8, 128.6, 1),
        (50.8, 126.8, 1),
        (50.5, 125.8, 1),
        (49.8, 125.4, 1),
        (48, 124.7, 0.9),
        (44, 122.6, 0.42),
        (41, 121, 0.1),
        (39, 120, 0),
    ):
        radius = r + 5.65 * bend * flare
        rings.append(np.c_[radius * np.cos(a), radius * np.sin(a), z - 2 * bend * flare])
    return _join([_strip([*rings, rings[0]])])


def _bowl(m, pan):
    if pan is SKILLET:
        m.turn(
            "seasoned_iron",
            0,
            0,
            0,
            [
                (0, 0),
                (99, 0),
                (102, 0.7),
                (104, 2),
                (106, 5.2),
                (108, 7),
                (111, 11),
                (115, 19),
                (124.5, 39),
                (120, 39),
                (110.5, 19),
                (106, 11),
                (102, 7),
                (99, 5.7),
                (96, 5.2),
                (0, 5.2),
            ],
            sides=160,
        )
        m.sculpt("seasoned_iron", _spouts)
        return
    h = pan.height
    # The drawn steel shell and graphite-coloured cooking surface meet under
    # a rounded bright edge. The thick induction foot remains flat underneath.
    outside = [(r, z) for z, r, _ in pan.wall[:-1]]
    inside = [(r, z) for z, _, r in pan.wall[:-1]]
    bond = [(r + 0.55, z - 0.45) for r, z in inside]
    m.turn(
        "pan_steel",
        0,
        0,
        0,
        [
            (0, 0),
            (pan.foot - 2, 0),
            (pan.foot, 0.5),
            (pan.foot + 1, 2),
            (pan.foot + 1, 3),
            *outside,
            (159.5, h - 1.25),
            (160, h - 0.7),
            (159.6, h - 0.2),
            (158.9, h),
            (156.6, h),
            (155.8, h - 0.3),
            *reversed(bond),
            (0, 4.55),
        ],
        sides=112,
    )
    m.turn(
        "sol_gel",
        0,
        0,
        0,
        [(0, 4.55), *bond, (155.8, h - 0.3), (155.4, h - 0.12), *reversed(inside), (0, 5)],
        sides=112,
    )


def _rail(stations):
    """Loft a rounded, flattened section normal to the handle in plan view."""
    x, y, z, half_width, half_depth = np.asarray(stations).T
    dx, dy = np.gradient(x), np.gradient(y)
    length = np.hypot(dx, dy)
    a = np.arange(32) * np.pi / 16
    c, s = (np.sign(v) * np.abs(v) ** 0.72 for v in (np.cos(a), np.sin(a)))
    rings = []
    for i in range(len(x)):
        scale = half_width[i] * c / length[i]
        rings.append(np.c_[x[i] - dy[i] * scale, y[i] + dx[i] * scale, z[i] + half_depth[i] * s])
    return _strip(rings, ends=True)


def _seat(pan, stations):
    """Form the inner end of the lug against the curved outside of the vessel."""
    vertices, faces = _rail(stations)
    x, y, z = vertices.T
    zs, outer, _ = np.asarray(pan.wall).T
    radius = np.interp(z, zs, outer) - 0.45
    x[:] = np.sign(x) * np.maximum(abs(x), np.sqrt(radius**2 - y**2))
    return vertices, faces


def _rivet(pan, side, y, z):
    """A peened round head follows the coating. The outer end bears on the lug."""
    zs, outside, inside = np.asarray(pan.wall).T
    azimuth = np.arcsin(y / np.interp(z, zs, inside))
    if side < 0:
        azimuth = np.pi - azimuth
    theta = np.arange(28) * np.pi / 14
    rings = []
    for r, surface, offset in (
        (1.4, inside, -2.4),
        (3.6, inside, -1.9),
        (4.9, inside, -1.2),
        (5.3, inside, -0.5),
        (5.3, inside, 0.4),
        (4.4, outside, -0.4),
        (6.6, outside, 0.1),
        (6.7, outside, 1.6),
        (5.9, outside, 2.8),
        (2.8, outside, 3.4),
    ):
        height = z + r * np.sin(theta)
        radius = np.interp(height, zs, surface) + offset
        a = azimuth + r * np.cos(theta) / radius
        rings.append(np.c_[radius * np.cos(a), radius * np.sin(a), height])
    return _strip(rings, ends=True)


def _eye(tip, height, cast):
    """The hanging eye passes through the handle, with a softened inner edge."""
    reach, width, depth = (53, 17, 4.1) if cast else (38, 14, 4.2)
    center = tip - (24 if cast else 17)

    # Opposing surfaces are joined at the opening, including its rounded lip.
    def outline(inset):
        r = width - inset
        a = np.linspace(-np.pi / 2, np.pi / 2, 33)
        arc = np.c_[tip - width + r * np.cos(a), r * np.sin(a)]
        side = np.linspace(tip - reach + inset, tip - width, 14, endpoint=False)
        edge = np.c_[side, np.full_like(side, -r)]
        end = np.c_[np.full(13, side[0]), np.linspace(r, -r, 15)[1:-1]]
        return np.vstack([edge, arc, edge[::-1] * [1, -1], end])

    def face(points, z):
        return np.c_[points, np.full(len(points), height + z)]

    def hole(inset):
        d = outline(1.5) - [center, 0]
        a = np.arctan2(d[:, 1], d[:, 0])
        x = np.cos(a) * (17.5 if cast else 7)
        y = np.sin(a) * (7.5 + 1.7 * np.cos(a) if cast else 7)
        return np.c_[center + x + inset * np.cos(a), y + inset * np.sin(a)]

    section = [
        (outline(2), -depth),
        (outline(0.6), -depth + 0.75),
        (outline(0), -depth + 2),
        (outline(0), depth - 2),
        (outline(0.6), depth - 0.75),
        (outline(2), depth),
        (hole(1), depth),
        (hole(0.25), depth - 0.35),
        (hole(0), depth - 1),
        (hole(0), -depth + 1),
        (hole(0.25), -depth + 0.35),
        (hole(1), -depth),
    ]
    return _join([_strip([face(p, z) for p, z in [*section, section[0]]])])


def _cast_handles(m):
    mat = "seasoned_iron"
    # This handle is part of the casting. Its flared heel joins the outside
    # rim without projecting through the cooking surface.
    m.sculpt(mat, _seat, SKILLET, ((125.6, 0, 43.2, 28, 5.8), (130, 0, 44, 24, 6.3)))
    m.sculpt(
        mat,
        _rail,
        (
            (130, 0, 44, 24, 6.3),
            (134, 0, 44.4, 20, 5.9),
            (142, 0, 44.8, 16, 5.4),
            (150, 0, 45.1, 14, 4.8),
        ),
    )
    grip = ((150, 0, 45.1, 14, 4.8), (165, 0, 45.2, 14, 4.7), (180, 0, 45.5, 14, 4.6))
    m.grasp(m.sculpt(mat, _rail, grip), "y")
    m.sculpt(
        mat,
        _rail,
        (
            grip[-1],
            (191, 0, 46, 16.6, 4.3),
            (196.4, 0, 46, 17, 4.1),
        ),
    )
    m.sculpt(mat, _eye, SKILLET.length - SKILLET.helper, 46, True)
    for side in (-1, 1):
        m.sculpt(
            mat,
            _seat,
            SKILLET,
            (
                (-117, side * 46, 43.9, 9.5, 5.2),
                (-123, side * 45, 44.5, 8, 4.85),
                (-133, side * 41, 44.7, 6.8, 4.8),
            ),
        )
        m.sculpt(
            mat,
            _rail,
            (
                (-133, side * 41, 44.7, 6.8, 4.8),
                (-143, side * 37, 45, 6, 4.65),
                (-154, side * 33, 45, 5.9, 4.6),
            ),
        )
    m.sculpt(
        mat,
        _rail,
        (
            (-152, -35, 45, 5.5, 4.6),
            (-155, -31, 45, 6.3, 4.6),
            (-155, -21, 45, 6.55, 4.6),
            (-155.5, 0, 45, 6.5, 4.6),
            (-155, 21, 45, 6.55, 4.6),
            (-155, 31, 45, 6.3, 4.6),
            (-152, 35, 45, 5.5, 4.6),
        ),
    )


def _stainless_handles(m, pan):
    mat = "pan_steel"
    h = pan.height
    zs, outside, _ = np.asarray(pan.wall).T
    for side, anchors in [
        (1, [(15, h - 13), (-15, h - 13), (0, h - 32)]),
        (-1, [(44, h - 20), (-44, h - 20)]),
    ]:
        for y, z in anchors:
            m.sculpt(mat, _rivet, pan, side, y, z)
    r = pan.radius
    lip = pan.helper - 7
    for side in (-1, 1):
        # The two cheeks follow the slope below each short handle attachment.
        m.sculpt(
            mat,
            _seat,
            pan,
            (
                (
                    -np.sqrt(np.interp(h - 21, zs, outside) ** 2 - 44**2) + 1,
                    side * 44,
                    h - 20,
                    7,
                    6,
                ),
                (-r + 3, side * 45, h - 12, 7, 5.8),
                (-r, side * 45, h - 11, 7, 5.5),
            ),
        )
        m.sculpt(
            mat,
            _rail,
            (
                (-r, side * 45, h - 11, 7, 5.5),
                (-lip + 18, side * 45, h - 7, 7, 5.5),
                (-lip + 10, side * 43, h - 5, 7, 5.5),
                (-lip + 5, side * 39, h - 4, 7, 5.5),
                (-lip + 1.5, side * 33, h - 3, 7, 5.5),
                (-lip, side * 26, h - 3, 7, 5.5),
            ),
        )
    m.sculpt(mat, _rail, ((-lip, -26, h - 3, 7, 5.5), (-lip, 26, h - 3, 7, 5.5)))
    root = np.interp(h - 22, zs, outside)
    m.sculpt(
        mat,
        _seat,
        pan,
        (
            (root - 1, 0, h - 21, 20, 8),
            (root + 5, 0, h - 19, 22, 10),
            (r + 6, 0, h - 14, 18, 8),
            (r + 16, 0, h - 10, 15, 7.4),
        ),
    )
    tip = pan.length - pan.helper
    end = tip - 36
    rise = h + (3 if pan is WOK else 12)

    def section(x):
        z = np.interp(x, [r + 16, end], [h - 10, rise])
        return (x, 0, z, 15, 7.4)

    # Short lengths make the contact envelopes follow the rise of the grip.
    for a, b in [(r + 16, r + 57), (r + 57, end - 52), (end - 52, end - 9)]:
        i = m.sculpt(mat, _rail, (section(a), section(b)))
        if a == r + 57:
            m.grasp(i, "y")
    m.sculpt(
        mat, _rail, (section(end - 9), (end - 4, 0, rise - 1, 14.5, 5.6), (end, 0, rise, 14, 4.2))
    )
    m.sculpt(mat, _eye, tip, rise, False)


def build(m, key):
    pan = PANS["pbr_" + key]
    m.mass = pan.grams
    _bowl(m, pan)
    if pan is SKILLET:
        _cast_handles(m)
    else:
        _stainless_handles(m, pan)


def detailed(asset):
    """Use an open vessel and independent outboard contacts on the same rigid body."""
    pan = PANS[asset.name]
    raw, *parts = asset.parts
    radius = pan.radius / 1000
    height = pan.height / 1000
    center = parts[0].center[0]
    shell = replace(raw, size=(radius, height), center=(center, 0, height / 2))
    external = tuple(
        p.name for p in parts if abs(p.center[0] - center) - p.half[0] >= radius - 1e-10
    )
    return replace(asset, parts=(shell, *parts), radial=pan.hull(), attachments=external)


@lru_cache(maxsize=3)
def recorded_pan(name):
    """Restore the camera primitives used in kitchen/1 recordings through fa371fc.

    A trajectory stores its native parts and per-frame transforms. Reproducing
    their mesh order requires the original curves. These never enter the
    catalog, the replacement menu or the collision model.
    """
    from .parts import Model

    key = name.removeprefix("pbr_")
    m = Model()
    s, k = "steel", "black"
    r, h, foot, mat, m.mass = {
        "cast_iron_skillet": (130, 52, 104, "iron", 2450),
        "steel_wok": (155, 94, 64, s, 1380),
        "frying_pan": (142, 47, 107, "blackmetal", 860),
    }[key]
    m.turn(
        mat,
        0,
        0,
        0,
        [
            (0, 0),
            (foot, 0),
            (foot + 7, 4),
            (0.83 * r, 0.42 * h),
            (r, h - 5),
            (r, h),
            (r - 4, h),
            (r - 6, h - 6),
            (0.83 * r - 4, 0.42 * h),
            (foot, 6),
            (0, 6),
        ],
    )
    m.loop(mat, 0, 0, h, 2 * r, 2 * r, 2)
    for a in (-1, 1):
        m.oval(mat, r - 6, 13 * a, h * 0.66, 18, 24, 22)
        if mat != "iron":
            m.cylinder(s, r - 7, 13 * a, h * 0.66, 4.6, 23, "x")
            m.oval(s, r - 18, 13 * a, h * 0.66, 4, 10, 10)
    m.tube(mat, 11, (r - 14, 0, h * 0.64), (r + 36, 0, h + 6))
    i = m.tube(
        k if mat != "iron" else mat,
        [13, 15, 13],
        (r + 21, 0, h + 3),
        (r + 84, 0, h + 17),
        (r + 141, 0, h + 25),
    )
    m.grasp(i, "y")
    m.loop(mat, r + 155, 0, h + 25, 32, 20, 5)
    if mat == "iron":
        m.plate(mat, [(r - 8, -24), (r + 44, -13), (r + 44, 13), (r - 8, 24)], h + 2, 9, edge=2)
    else:
        m.cylinder(s, r + 32, 0, h + 6, 14, 11, "x")
        if mat == "blackmetal":
            for rr in (43, 64, 84, 99):
                m.ring(s, 0, 0, -0.65, rr, 1, rr - 2)
    if mat != "blackmetal":
        m.loop(mat, -r, 0, h - 5, 58, 90, 7)
    else:
        m.cylinder(s, 0, 0, 1, foot, 3)
    return m.asset(name).parts, tuple(m.shapes)
