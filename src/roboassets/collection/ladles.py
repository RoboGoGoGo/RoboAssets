"""Hand ladles laid on the back of the bowl and the end of the grip, in mm."""

from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from ..flatware import _curve
from .forms import _join, _strip
from .parts import Model


@dataclass(frozen=True)
class Ladle:
    name: str
    length: float
    radius: float
    depth: float
    height: float
    lips: float
    slope: float
    wall: float
    grip_start: float
    incline: float
    grip_half: tuple
    bore: float
    eye: float
    mass: float

    @property
    def upright(self):
        """Rotate from the resting pose to a level rim, with the grip raised."""
        angle = np.deg2rad(self.slope)
        c, s = np.cos(angle), np.sin(angle)
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

    @property
    def rim(self):
        """Centre of the level rim in the resting asset frame, in metres."""
        return (_lay(self, np.array([0.0, 0.0, self.height])) - [0, self.length / 2, 0]) * 0.001

    def metadata(self, factor):
        shape, handle = {
            HJALTE: (
                "Oval bowl with two pouring lips and a tapered grip",
                ["reinforced polyamide", "silicone rubber"],
            ),
            OXO: ("Deep bowl with two pouring lips and a ribbed grip", ["soft grip"]),
            VARDAGEN: ("Round bowl with a turned, riveted grip", ["beech"]),
        }[self.name]
        return {
            "shape": shape,
            "materials": ["stainless steel", *handle],
            "interior_ml": round(_capacity(self) * factor**3, 1),
            **({"nominal_ml": 177.44} if self.name == OXO and factor == 1 else {}),
            "rim_center_mm": (self.rim * 1000 * factor).round(3).tolist(),
            "rim_normal": self.upright[2].round(8).tolist(),
            "eye_mm": round((self.bore - (1 if self.name == HJALTE else 0)) * 2 * factor, 2),
        }


HJALTE = "pbr_ikea_365_hjalte_soup_ladle"
VARDAGEN = "ikea_40581474"
OXO = "pbr_soup_ladle"
LADLES = {
    HJALTE: Ladle(
        HJALTE,
        340,
        43,
        45.2,
        37.5,
        4.4,
        47.8,
        1.0,
        194.8,
        0.024,
        (
            (0, 7.55),
            (3, 7.75),
            (17, 7.75),
            (48, 9.85),
            (61, 9.85),
            (86, 11.38),
            (124, 12.8),
            (135, 12.7),
        ),
        7.25,
        14.0,
        155,
    ),
    OXO: Ladle(
        OXO,
        323.85,
        45.5,
        43.0,
        43.85,
        7.2,
        55.1,
        1.05,
        196,
        0.011,
        (
            (0, 9.8),
            (3, 10.45),
            (17, 10.45),
            (37, 11.72),
            (56, 13.21),
            (78, 13.87),
            (99, 14.16),
            (117, 13.32),
        ),
        5.4,
        13.9,
        214,
    ),
    VARDAGEN: Ladle(
        VARDAGEN,
        330,
        45.25,
        39.7,
        33.3,
        0,
        56.4,
        1.05,
        211,
        0.017,
        (
            (0, 9.98),
            (3, 10.15),
            (17, 10.15),
            (48, 11.82),
            (61, 12.18),
            (84, 12.86),
            (102, 13.17),
            (109, 13.03),
        ),
        4.5,
        13.45,
        144,
    ),
}


def _section(d, t, phi, inset):
    """A round pressing with two drawn-out regions at the lip."""
    radial = np.sin(t)
    x = np.sin(phi)
    pinch = np.abs(x) ** 15 * radial**10 if d.lips else np.zeros_like(x)
    # Move both sides of the wall together at the pour spouts.
    width = d.radius - inset + d.lips * pinch
    return np.stack(
        (
            x * radial * width,
            np.cos(phi)
            * radial
            * (d.depth - inset)
            * (1 + 0.23 * x * x * radial**8 if d.lips else 1),
            d.height - (d.height - inset) * np.cos(t) + 1.5 * pinch,
        ),
        axis=-1,
    )


def _lay(d, xyz):
    # Rotate around the lateral axis. Ground at the tangent to the outer
    # ellipsoid. The tip of the rim is at y=0 and the handle points along +Y.
    angle = np.deg2rad(d.slope)
    c, s = np.cos(angle), np.sin(angle)
    out = xyz @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    out[..., 1] += np.hypot(d.depth * c, d.height * s) - d.height * s
    out[..., 2] += np.hypot(d.depth * s, d.height * c) - d.height * c
    return out


@lru_cache(maxsize=4)
def _bowl(d):
    phi = -np.arange(96) * np.pi / 48
    t = np.linspace(0.035, np.pi / 2, 26)
    tangent = np.arctan2(d.depth * np.tan(np.deg2rad(d.slope)), d.height)
    side = np.arctan2(d.depth / np.tan(np.deg2rad(d.slope)), d.height)
    t = np.unique(np.r_[t, tangent, side])
    skin = [_section(d, a, phi, 0) for a in t]
    # Half-round polished edge between exterior and interior pressings.
    for a in np.arange(1, 6) * np.pi / 6:
        ring = _section(d, np.pi / 2, phi, d.wall * (1 - np.cos(a)) * 0.5)
        ring[:, 2] += d.wall * 0.5 * np.sin(a)
        skin.append(ring)
    skin.extend(_section(d, a, phi, d.wall) for a in reversed(t))
    return _strip(_lay(d, np.asarray(skin)), ends=True)


@lru_cache(maxsize=4)
def _capacity(d):
    """Integrate the inner pressing to the spill plane in mL.

    A triangle that straddles the plane contributes either a small tetrahedron
    below the plane or a complete tetrahedron less its tip above it.
    """
    points, faces = _bowl(d)
    points = (points - [0, d.length / 2, 0] - d.rim * 1000) @ d.upright.T
    rings = (len(points) - 2) // 96
    inner = 96 * ((rings + 5) // 2)
    triangles = points[faces[(faces >= inner).all(axis=1)]]
    heights = triangles[:, :, 2]
    below = heights <= 0
    count = below.sum(axis=1)
    signed = np.linalg.det(triangles)
    total = signed[count == 3].sum()
    for n in (1, 2):
        selected = count == n
        one = below[selected] if n == 1 else ~below[selected]
        tip = heights[selected][one, None]
        ends = heights[selected][~one].reshape(-1, 2)
        fraction = (tip / (tip - ends)).prod(axis=1)
        total += signed[selected] @ (fraction if n == 1 else 1 - fraction)
    return float(abs(total) / 6000)


def _neck(d):
    """Flare the shaft over the back of the pressing at the bowl joint."""
    joint = _lay(d, np.array([0, d.depth, d.height]))
    y = np.r_[
        joint[1] + np.array([-0.9, 0, 1.2, 2.8, 4.6, 7, 10, 14, 19, 28]),
        np.linspace(joint[1] + 39, d.grip_start + 0.3, 6),
    ]
    if d.name == OXO:
        z = np.r_[
            joint[2] + np.array([0.3, 0.34, 0.59, 1.01, 1.7, 2.57, 3.55, 4.5, 5.52, 6.18]),
            np.linspace(joint[2] + 6.33, _center(d, y[-1]), 6),
        ]
        return np.column_stack(
            (
                y,
                z,
                [
                    12.4,
                    13.7,
                    13.65,
                    12.9,
                    12.1,
                    11.1,
                    10.1,
                    9,
                    8,
                    7.65,
                    7.4,
                    7.35,
                    7.3,
                    7.36,
                    7.4,
                    7.4,
                ],
                [
                    1.24,
                    1.35,
                    1.51,
                    1.69,
                    1.8,
                    1.8,
                    1.83,
                    1.87,
                    1.93,
                    2.02,
                    2.15,
                    2.19,
                    2.25,
                    2.25,
                    2.3,
                    2.3,
                ],
            )
        )
    if d.name == VARDAGEN:
        y[-1] = d.grip_start - 11.7
        z = np.r_[
            joint[2] + np.array([0.5, 0.6, 0.75, 1.15, 1.85, 2.75, 3.23, 3.86, 4.3, 4.65]),
            np.linspace(joint[2] + 4.7, _center(d, y[-1]), 6),
        ]
        return np.column_stack(
            (
                y,
                z,
                [7.5, 7.6, 7.7, 7.4, 7.1, 6.5, 6.2, 5.9, 5.6, 5.2, 4.5, 4.03, 3.81, 3.72, 3.7, 3.7],
                [
                    1.1,
                    1.18,
                    1.2,
                    1.2,
                    1.2,
                    1.23,
                    1.26,
                    1.36,
                    1.41,
                    1.58,
                    1.75,
                    2,
                    2.5,
                    2.6,
                    2.7,
                    2.72,
                ],
            )
        )
    z = np.r_[
        joint[2] + np.array([0.1, 0.26, 0.8, 1.5, 2.5, 3.7, 4.7, 5.5, 6.0, 6.4]),
        np.linspace(joint[2] + 6.45, _center(d, y[-1]), 6),
    ]
    return np.column_stack(
        (
            y,
            z,
            [9, 10.2, 10.8, 10, 9, 8.3, 7.7, 7.2, 6.95, 6.68, 6.52, 6.64, 6.94, 7.1, 7.32, 7.35],
            [1.05, 1.4, 1.7, 2.35, 3.1, 3.8, 4.5, 5.1, 5.6, 5.85, 5.9, 5.95, 6, 6.05, 6.1, 6.1],
        )
    )


@lru_cache(maxsize=4)
def _shaft(d):
    y, z, w, h = _neck(d).T[:, :, None]
    a = np.arange(32) * np.pi / 16
    if d.name == OXO:
        # A flattened blank with rolled edges and a shallow channel.
        x = w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.58
        z = z + h * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.6 + 0.83 * (x / w) ** 2
    else:
        x = w * np.sin(a)
        z = z + h * np.cos(a)
    return _strip(np.stack((x, np.broadcast_to(y, x.shape), z), axis=-1), ends=True)


def _slope(d, y):
    return (d.length - y) * d.incline


def _center(d, y):
    return _root(d) + _slope(d, y)


def _radii(d, y):
    r = _curve(np.asarray(y) - d.grip_start, d.grip_half)
    q = np.maximum((np.asarray(y) - d.length + 10.55) / 10.6, 0)
    r = r * np.sqrt(np.maximum(1 - q * q, 0))
    aspect = {VARDAGEN: 1, HJALTE: 0.9, OXO: 0.815}[d.name]
    return r, r * aspect


def _stations(d):
    cy = d.length - d.eye
    gap = d.bore + (2.7 if d.name == OXO else 1)
    # Front bevel, palm rest, eye, domed end. A regular grid makes it
    # possible to cut the aperture through both faces without a Boolean.
    # Eleven narrow grooves on either side of the lower OXO grip.
    grooves = d.grip_start + np.linspace(17.5, 45, 67) if d.name == OXO else []
    return np.unique(
        np.r_[
            grooves,
            d.grip_start + np.array([0, 0.3, 0.9, 3, 10, 17, 48, 54.5, 61]),
            np.linspace(d.grip_start + 2, cy - gap, 28),
            np.linspace(cy - gap, cy + gap, 17),
            np.linspace(cy + gap, d.length, 15)[:-1],
            d.length - 0.06,
            d.length,
        ]
    )


@lru_cache(maxsize=4)
def _grip(d):
    """Join both faces of the tapered grip around an open hanging eye."""
    cy = d.length - d.eye
    gap = d.bore + (2.7 if d.name == OXO else 1)
    y = _stations(d)
    t = np.arange(48) * np.pi / 24
    w, h = _radii(d, y)
    w[:3] -= [0.68, 0.26, 0.07]
    h[:3] -= [0.68, 0.26, 0.07]
    x = w[:, None] * np.sin(t)
    z = _slope(d, y)[:, None] + h[:, None] * np.cos(t)
    if d.name == OXO:
        u = np.clip((y - d.grip_start - 17.5) / 2.5, 0, 11)
        x *= 1 - 0.128 * np.sin(u[:, None] * np.pi) ** 2 * np.sin(t) ** 4
    points = np.stack((x, np.broadcast_to(y[:, None], x.shape), z), axis=-1)
    v, f = _strip(points, ends=True)
    i = np.searchsorted(y, cy - gap)
    j = i + 16
    cells = np.arange(len(y) * 48).reshape(len(y), 48)
    keep = np.ones((len(y) - 1, 48), dtype=bool)
    trim = 8
    for mid in (0, 24):
        keep[i:j, (mid + np.arange(-trim, trim)) % 48] = False
    shell = (v, f[np.r_[np.repeat(keep.ravel(), 2), np.ones(96, bool)]])
    # Both rectangles run counterclockwise as viewed from above.
    sections = []
    for side, mid in ((1, 0), (-1, 24)):
        index = (mid + side * np.arange(-trim, trim + 1)) % 48
        edge = v[
            np.r_[
                cells[i, index[:-1]],
                cells[i:j, index[-1]],
                cells[j, index[:0:-1]],
                cells[j:i:-1, index[0]],
            ]
        ]
        angles = np.arctan2(edge[:, 1] - cy, edge[:, 0])
        rings = [edge]
        bevel = (
            ((2, 0), (0.94, 0.46), (0.43, 1.3), (0, 2.7))
            if d.name == OXO
            else ((0.7, 0), (0.25, 0.12), (0, 0.48), (0, 1.4))
        )
        for expansion, inset in bevel:
            xx = (d.bore + expansion) * np.cos(angles)
            yy = cy + (d.bore + expansion) * np.sin(angles)
            ww, hh = _radii(d, yy)
            zz = _slope(d, yy) + side * (hh * np.sqrt(1 - (xx / ww) ** 2) - inset)
            rings.append(np.column_stack((xx, yy, zz)))
        sections.append(rings)
    v, f = _join((shell, _strip(sections[0] + sections[1][::-1])))
    used, faces = np.unique(f, return_inverse=True)
    return v[used], faces.reshape(-1, 3)


@lru_cache(maxsize=4)
def _eyelet(d):
    angle = np.arange(64) * np.pi / 32
    rings = []
    for r, s in [
        (0, -0.86),
        (0.08, -0.94),
        (0.5, -1),
        (0.5, -1.02),
        (-0.6, -1.02),
        (-1, -0.97),
        (-1, 0.97),
        (-0.6, 1.02),
        (0.5, 1.02),
        (0.5, 1),
        (0.08, 0.94),
        (0, 0.86),
    ]:
        x = (d.bore + r) * np.cos(angle)
        y = d.length - d.eye + (d.bore + r) * np.sin(angle)
        w, h = _radii(d, y)
        z = _slope(d, y) + s * (h * np.sqrt(1 - (x / w) ** 2))
        rings.append(np.column_stack((x, y, z)))
    return _join((_strip(rings[::-1] + [rings[-1]]),))


@lru_cache(maxsize=4)
def _root(d):
    meshes = (_grip, _eyelet) if d.name == HJALTE else (_grip,)
    return -min(np.min(mesh(d)[0][:, 2]) for mesh in meshes)


def _handle(d):
    v, f = _grip(d)
    return v + [0, 0, _root(d)], f


def _lining(d):
    v, f = _eyelet(d)
    return v + [0, 0, _root(d)], f


def _collar(d):
    y = d.grip_start + np.array([-12, -11.86, -11.58, -11, -1, -0.4, -0.12, 0.06])[:, None]
    r = np.array([9.48, 10.05, 10.32, 10.45, 10.45, 10.36, 10.22, 9.95])[:, None]
    a = np.arange(48) * np.pi / 24
    return _strip(
        np.stack(
            (r * np.sin(a), np.broadcast_to(y, (len(y), len(a))), _center(d, y) + r * np.cos(a)),
            axis=-1,
        ),
        ends=True,
    )


class _Utensil(Model):
    def __init__(self, d):
        super().__init__()
        self.spec = d
        self.mass = d.mass
        self.sculpt("pan_steel", _bowl, d)
        self.sculpt("steel", _shaft, d)
        if d.name == VARDAGEN:
            self.grasp(self.sculpt("turned_beech", _handle, d))
            self.sculpt("pan_steel", _collar, d)
            for y in (d.grip_start + 20.5, d.grip_start + 40.0):
                _, h = _radii(d, y)
                self.cylinder("space_gray", 0, y, _center(d, y), 2.55, 2 * h + 0.16, sides=28)
        else:
            self.grasp(self.sculpt("black", _handle, d))
            if d.name == HJALTE:
                self.sculpt("pan_steel", _lining, d)

    def asset(self, name, finish_override=None):
        asset = super().asset(name, finish_override)
        d = self.spec
        return replace(asset, sites=_grip_sites(d, asset, 10))


@lru_cache(maxsize=4)
def recipe(name):
    return _Utensil(LADLES[name])


def _grip_sites(d, asset, along):
    y = d.grip_start + along
    width, _ = _radii(d, y)
    sites = []
    for site, sign in zip(asset.sites, (-1, 1), strict=True):
        part = next(p for p in asset.parts if p.name == site.part)
        point = np.array([sign * width, y - d.length / 2, _center(d, y)]) / 1000
        sites.append(replace(site, offset=(point - part.center) / part.half))
    return sites


@lru_cache(maxsize=4)
def recorded(name):
    """Read archived inline kits with the earlier tube stems at their original scale."""
    from . import ikea, kitchen, utensils

    model = Model()
    if name == OXO:
        kitchen.build(model, "soup_ladle")
        return model
    utensils.build(model, "ikea_365_hjalte_soup_ladle")
    model.mass = 155
    if name == HJALTE:
        return model
    dims = {VARDAGEN: (91.469, 330.0, 102.201, 144), "ikea_80584512": (56.267, 203.0, 62.869, 96)}
    variant = ikea.Variant("cooking_tools", "kitchen", HJALTE, *dims[name], "steel")
    return ikea.fit(variant, model)


def is_recorded(asset):
    return asset.name in LADLES and any(p.name == "tube_2" for p in asset.parts)
