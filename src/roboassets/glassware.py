"""Picardie size presets. The native contact hull and fluted glass share a section table."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .model import Finish, Radial


@dataclass(frozen=True)
class Picardie:
    nominal_ml: int
    floor_mm: float
    wall_mm: float
    span_mm: float
    # Outer radii at successive stations through the waist and shoulder.
    outline: tuple
    grey: bool = False

    @property
    def finish(self):
        return Finish((142, 137, 150) if self.grey else (235, 247, 246), 0.095)

    def hull(self, recipe):
        diameter, height = recipe.size
        radius = diameter / 2
        foot = recipe.feature / 100
        floor = self.floor_mm / height
        wall = self.wall_mm / radius
        a, b, c, d, e = self.outline
        # The heavy heel blends into a thinner upper wall. The rim rolls
        # outward before rounding over the mouth. Dimensions are fractions
        # of the overall height and lip radius, except the floor and gauge.
        rows = (
            (floor, foot + 0.018, foot - 0.281),
            (floor + 0.028, foot + 0.03, foot - 0.108),
            (floor + 0.077, foot + 0.054, foot - 0.019),
            (0.405, a, a - wall),
            (0.596, b, b - wall),
            (0.695, c, c - wall),
            (0.728, d, d - wall),
            (0.762, e, e - wall * 0.81),
            (0.927, 0.956, 0.956 - wall * 0.81),
            (0.973, 0.969, 0.969 - wall * 0.81),
            (0.986, 1, 0.934),
            (0.996, 0.994, 0.942),
            (1, 0.981, 0.957),
        )
        return Radial(
            foot * radius / 1000,
            tuple((z * height / 1000, o * radius / 1000, i * radius / 1000) for z, o, i in rows),
            sides=24,
        )

    def grasp(self, radial):
        """Keep the released span at its actual new height on the tapered wall."""
        r = self.span_mm / 2000
        for lower, upper in zip(radial.sections, radial.sections[1:], strict=False):
            z, a, _ = lower
            h, b, _ = upper
            if a <= r < b:
                return z + (h - z) * (r - a) / (b - a), r
        raise ValueError("The published grip no longer meets the glass")

    def metadata(self, radial):
        return {
            "design": "picardie",
            "shape": "fluted highball" if self.nominal_ml == 500 else "fluted tumbler",
            "color": "smoke grey" if self.grey else "clear",
            "nominal_ml": self.nominal_ml,
            "interior_ml": round(radial.capacity * 1e6, 1),
        }


# Same design in six catalog sizes. The dimensions and capacities of the
# reference glasses are recorded separately from estimated wall profiles.
PICARDIE = {
    "picardie_3": Picardie(90, 10.5, 3.65, 53.04, (0.730, 0.801, 0.836, 0.859, 0.888)),
    "picardie_438": Picardie(130, 8.6, 3.6, 61.32, (0.781, 0.846, 0.877, 0.890, 0.915)),
    "picardie_675": Picardie(200, 8.6, 3.65, 66.906, (0.750, 0.820, 0.845, 0.877, 0.905)),
    "picardie_gray": Picardie(250, 9, 3.6, 69.252, (0.741, 0.815, 0.850, 0.873, 0.898), True),
    "picardie_1038": Picardie(310, 9, 3.25, 72.54, (0.786, 0.853, 0.875, 0.890, 0.915)),
    "picardie_highball": Picardie(500, 11, 3.7, 72.004, (0.750, 0.810, 0.840, 0.860, 0.890)),
}


def fluted(part):
    # Previous GGG releases have an eight-section cone with a different
    # interior. Display those as authored, including on old replays.
    return part.name == "shell" and len(part.profile) == 2 * 13 + 3


@lru_cache(maxsize=12)
def fluted_mesh(profile):
    """A continuous, closed pressing, including the inside and recessed heel."""
    from .surfaces import revolved

    # Work from the actual local profile so resizing a glass scales its wall,
    # foot, and opening together. The last outer ring and first inner ring
    # bound the annular lip. No disk spans the mouth.
    foot, low = profile[1]
    radius = max(r for r, _ in profile)
    height = -2 * low
    wall = (len(profile) - 3) // 2
    outside = profile[2 : 2 + wall]
    inside = profile[-2 : -2 - wall : -1]

    def shoulder(curve):
        # Support the arched ends of the nine pressed panels with matching
        # stations on both sides of the glass.
        r, z = np.array(curve).T
        levels = np.unique(np.r_[z, low + height * np.linspace(0.635, 0.775, 13)])
        return list(zip(np.interp(levels, z, r), levels, strict=True))

    sole = [
        (foot * r, low + z * height)
        for r, z in (
            (0, 0.016),
            (0.64, 0.016),
            (0.74, 0.015),
            (0.815, 0.004),
            (0.842, 0),
            (0.946, 0),
            (0.978, 0.002),
            (0.995, 0.009),
            (1, 0.022),
        )
    ]
    lip = [
        (radius * r, low + z * height)
        for r, z in (
            (0.971, 0.976),
            (0.984, 0.979),
            (0.995, 0.982),
            (1, 0.986),
            (0.999, 0.991),
            (0.994, 0.996),
            (0.981, 1),
            (0.957, 1),
            (0.947, 0.999),
            (0.939, 0.995),
            (0.934, 0.986),
        )
    ]
    path = (*sole, *shoulder(outside[:-3]), *lip, *reversed(shoulder(inside[:-3])), profile[-1])
    sides = 9 * 16
    xyz, faces, normals = revolved(path, sides=sides)
    points, normals = xyz.copy(), normals.copy()
    rings = points[:-2].reshape(-1, sides, 3)
    level = (rings[:, :1, 2] - low) / height
    theta = 2 * np.pi * np.arange(sides) / sides
    # At both jaw sites sin(9 theta) = 0, even though the ribs are odd in number.
    wave = np.sin(9 * theta)
    relief = (wave * 0.44 + wave**3 * 0.56) * radius * 0.018

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    edge = 0.719 - 0.028 * wave
    floor = (inside[0][1] - low) / height
    panel = smooth((edge - level) / 0.042) * smooth((level - floor * 0.3) / (floor * 1.3))
    inner = np.arange(len(rings))[:, None] > np.argmax(level)
    depth = np.where(inner, panel * 0.28, panel) * relief
    rings[:, :, 0] += depth * np.cos(theta)
    rings[:, :, 1] += depth * np.sin(theta)

    # Average *unit* tangents. Long wall sections and the short supports at
    # the lip should contribute equally to each smooth normal.
    def unit(v):
        return v / np.linalg.norm(v, axis=-1, keepdims=True)

    along = unit(np.diff(rings, axis=0))
    around = np.roll(rings, -1, axis=1) - np.roll(rings, 1, axis=1)
    normals[sides : -sides - 2] = unit(np.cross(around[1:-1], along[:-1] + along[1:])).reshape(
        -1, 3
    )
    return points, faces, normals


def surface(part, grey):
    """Vary attenuation across the thicker pressed edges, heel and rolled lip.

    Map by flute phase and height. Opposite sides of a rib meet continuously,
    so neither the inside nor the outside needs a split texture seam.
    """
    p, f, n = fluted_mesh(part.profile)
    h = part.size[1]
    floor = (part.profile[-1][1] / h) + 0.5
    angle = np.arctan2(p[:, 1], p[:, 0])
    phase = np.arcsin(np.sin(9 * angle)) * (2 / np.pi)
    # Across the two bottom disks use distance from the center instead.
    # Along the outer heel this meets the dark edge of the foot.
    lower = p[:, 2] / h + 0.5 <= floor + 1e-6
    phase[lower] = np.minimum(1, 2 * np.hypot(*p[lower, :2].T) / part.profile[1][0] - 1)
    uv = np.c_[0.5 + phase * 0.49, 0.025 + (p[:, 2] / h + 0.5) * 0.95]
    x = np.clip((np.linspace(0, 1, 192) - 0.5) / 0.49, -1, 1)
    wave = np.sin(x * np.pi / 2)
    z = (np.linspace(1, 0, 512)[:, None] - 0.025) / 0.95

    def band(t, width):
        return np.exp(-((t / width) ** 2))

    edge = 0.698 - 0.028 * wave
    panel = np.clip((edge - z) / 0.026, 0, 1) * np.clip((z - floor) / 0.046, 0, 1)
    facet = panel * (
        0.48 * band(x - 0.9, 0.093) + 0.19 * band(x - 0.57, 0.2) + 0.13 * band(x + 0.78, 0.21)
    )
    arch = 0.25 * band(z - edge, 0.005) + 0.05 * band(z - edge, 0.022)
    base = 0.06 + 0.42 * band(x - 0.33, 0.055) + 0.32 * band(x - 0.65, 0.052)
    heel = (0.42 if grey else 0.21) + 0.1 * x
    sole = np.clip((floor + 0.006 - z) / 0.011, 0, 1) * np.where(x > 0.86, heel, base)
    sole += (0.1 + 0.4 * x**2) * band(z - 0.012, 0.008) + 0.26 * band(z - floor, 0.005)
    rim = 0.92 * band(z - 0.992, 0.008) + 0.35 * band(z - 0.976, 0.004)
    density = np.clip(facet + arch + sole + rim, 0, 1)
    color = np.array(part.finish.rgb) * (1 - density[..., None] * 0.87)
    coverage = (0.31 if grey else 0.15) + density * 0.67
    base = np.rint(np.dstack((color, coverage * 255))).astype(np.uint8)
    return p, f, n, uv, (base, None, None)
