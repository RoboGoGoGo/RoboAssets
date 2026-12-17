"""Thrown and pressed vessels. The handle faces the visitor along -Y.

Dimensions are in mm, measured up from the table. Each cross-section records
height, outer radius and inner radius. The same measurements drive the wall
mesh, open collision volume, capacity and grasp affordances.
"""

from dataclasses import dataclass, replace

from .finishes import IVORY
from .model import Asset, Finish, Part, Radial, Site

_CELADON = Finish((49, 135, 132), 0.18)
_GLAZE = Finish((253, 246, 221), 0.15)
_BISQUE = Finish((199, 128, 92), 0.65)


@dataclass(frozen=True)
class Vessel:
    grams: int
    finish: Finish
    foot: float
    sections: tuple
    # Aperture width, lower & upper mounting heights, handle stock thickness
    handle: tuple = ()
    material: str = "ceramic"

    @property
    def radial(self):
        return Radial(
            self.foot / 1000, tuple(tuple(v / 1000 for v in row) for row in self.sections), 32
        )

    def build(self, name, finish=None):
        glaze = finish or self.finish
        spec = self.radial
        h, outer, inner = spec.sections[-1]
        r = max(a for _, a, _ in spec.sections)
        mid = (outer + inner) / 2
        edge = min(0.0015, (outer - inner) / 2)
        # Turn back over a softened lip. Include the interior and underside
        # in the closed surface, even in the default low-cost contact model.
        outside = [(a, z) for z, a, _ in spec.sections[:-1]]
        inside = [(b, z) for z, _, b in reversed(spec.sections[:-1])]
        profile = (
            (0, 0),
            (spec.foot, 0),
            *outside,
            (outer, h - edge),
            (outer - edge * 0.27, h - edge * 0.25),
            (mid, h),
            (inner + edge * 0.27, h - edge * 0.25),
            (inner, h - edge),
            *inside,
            (0, spec.sections[0][0]),
        )
        parts = [Part.revolved("body_wall", profile, glaze, "body")]
        z, radius, _ = spec.sections[-2]
        if self.handle:
            z = (self.handle[1] + self.handle[2]) / 2000
        sites = [
            Site("left_side", "body_wall", ("grasp",), (-radius / r, 0, 2 * z / h - 1)),
            Site("right_side", "body_wall", ("grasp",), (radius / r, 0, 2 * z / h - 1)),
            Site("rim", "body_wall", ("fill", "pour"), (0, mid / r, 1)),
        ]
        if self.handle:
            gap, low, high, t = (v / 1000 for v in self.handle)

            def member(key, d, y, z, height):
                return Part(
                    key,
                    (0, -y, z),
                    (1.35 * t, d, height),
                    glaze,
                    "body",
                    collision=False,
                    bevel=0.38 * t,
                )

            parts.extend(
                (
                    member("lower_bridge", gap + t, r + (gap + t) / 2, low + t / 4, 1.5 * t),
                    member("upper_bridge", gap + t, r + (gap + t) / 2, high - t / 4, 1.5 * t),
                    member("handle", t, r + gap + t / 2, (high + low) / 2, high - low - 2 * t),
                )
            )
            sites.append(Site("loop", "handle", ("hook", "grasp"), (0, -1, 0)))
            size = (2 * r, 2 * r + gap + t, h)
            center = (0, -(gap + t) / 2, h / 2)
        else:
            size, center = (r, h), (0, 0, h / 2)
        proxy = Part(
            "envelope", center, size, glaze, "body", self.grams / 1000, visible=False, friction=0.43
        )
        return Asset(name, [proxy, *parts], sites=sites)

    def detailed(self, model):
        """Use the wall, bottom and three separate handle members for contact."""
        shell = next(p for p in model.parts if p.name == "body_wall")
        proxy = next(p for p in model.parts if p.collision)
        r, h = shell.size
        envelope = replace(proxy, center=shell.center, size=(r, h))
        source = self.radial
        scale = h / source.sections[-1][0]
        sections = tuple((z * scale, min(a * scale, r), b * scale) for z, a, b in source.sections)
        spec = Radial(source.foot * scale, (*sections[:-1], (h, *sections[-1][1:])), source.sides)
        return replace(
            model,
            parts=[envelope, *model.parts[1:]],
            radial=spec,
            attachments=_LOOP if self.handle else (),
        )


_LOOP = ("lower_bridge", "upper_bridge", "handle")


def loop(name, member):
    if name in DRINKWARE and DRINKWARE[name].handle and member in _LOOP:
        return member
    return None


DRINKWARE = {
    "cortado_mug": Vessel(
        184,
        _CELADON,
        24,
        ((7, 29, 20), (11, 31, 25), (17, 32, 27.5), (67, 32, 28), (80, 32, 28.8)),
        (25, 24, 68, 10),
    ),
    "porcelain_demitasse": Vessel(
        102,
        _GLAZE,
        18,
        ((6, 21, 13), (10, 24, 18), (15, 27, 22), (21, 28, 24), (46, 28, 24.5), (54, 28, 25)),
        (16, 21, 43, 7),
    ),
    "stoneware_diner_mug": Vessel(
        358,
        Finish((171, 67, 47), 0.23),
        33,
        ((7, 38, 28), (12, 42, 35), (19, 43, 37), (87, 43, 37.5), (100, 43, 39)),
        (32, 24, 82, 13),
    ),
    "latte_bowl": Vessel(
        295,
        IVORY,
        30,
        ((10, 34, 24), (14, 40, 30), (22, 48, 40), (35, 55, 49), (50, 58, 53), (68, 60, 56)),
    ),
    "matcha_chawan": Vessel(
        392,
        _BISQUE,
        28,
        ((9, 30, 18), (14, 44, 35), (20, 54, 44), (33, 63, 55), (54, 65, 58), (76, 64, 59)),
    ),
    "cold_brew_glass": Vessel(
        282,
        Finish((107, 163, 171), 0.1, 0.16),
        29,
        ((15, 32, 26), (22, 32, 29), (128, 37, 34), (152, 37.5, 35)),
        material="glass",
    ),
}
