"""Oriented casings. Native room contacts use their enclosing boxes."""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np

from ..construction import Block
from ..model import Part


@dataclass(frozen=True)
class Panel(Block):
    dimensions: tuple = ()
    angles: tuple = ()
    edge: float = 0
    kind: str = "box"
    contour: tuple = ()
    sections: tuple = ()


@dataclass(frozen=True)
class Skin:
    size: tuple
    angles: tuple
    edge: float
    kind: str
    contour: tuple = ()
    sections: tuple = ()

    def primitive(self):
        """URDF has no ellipsoid. Enclose that surface in its local box."""
        if self.kind == "cylinder":
            return "cylinder", (self.size[0] / 2, self.size[2]), "z"
        return "box", self.size, "z"


def rotation(angles):
    r, p, y = angles
    c, s = cos(y), sin(y)
    cr, sr, cp, sp = cos(r), sin(r), cos(p), sin(p)
    return np.array(
        [
            (c * cp, c * sp * sr - s * cr, c * sp * cr + s * sr),
            (s * cp, s * sp * sr + c * cr, s * sp * cr - c * sr),
            (-sp, cp * sr, cp * cr),
        ]
    )


def panel(stock, w, d, h, x, y, z, edge, name="", *, roll=0, pitch=0, yaw=0):
    """Rounded housing, specified by center in mm and intrinsic XYZ roll/pitch/yaw in degrees."""
    return casing(
        stock, "box", (w, d, h), (x, y, z), tuple(map(radians, (roll, pitch, yaw))), edge, name
    )


def turned(stock, x, y, z, profile, name=""):
    """Lathed part, specified as a closed radius/height contour in mm.

    Reuse the native profile validator and its local, mid-height datum.
    The URDF keeps a coaxial cylinder for contact.
    """
    section = Part.revolved(name or "section", profile, stock.finish)
    radius, height = section.size
    size = (2 * radius, 2 * radius, height)
    return Panel(
        stock,
        *size,
        x,
        y,
        z + section.center[2] - height / 2,
        name,
        None,
        size,
        (0, 0, 0),
        0,
        "cylinder",
        section.profile,
    )


def casing(stock, kind, size, center, angles, edge, name):
    """Place a solid in mm, with a local Z cylinder axis and roll/pitch/yaw in radians."""
    if kind not in {"box", "cylinder", "ellipsoid", "leaf"} or min(size) <= 0:
        raise ValueError(f"Invalid casing {name}")
    if kind == "cylinder" and size[0] != size[1]:
        raise ValueError(f"Expected circular section for {name}")
    valid_radius = edge == 0 if kind in ("ellipsoid", "leaf") else 0 < edge < min(size) / 2
    if not valid_radius:
        raise ValueError(f"Panel radius does not fit {name}")
    x, y, z = center
    if kind == "leaf":
        from ..surfaces import leaf_bounds

        offset, (a, b, c) = leaf_bounds(size, angles)
        x, y, z = (center + offset).tolist()
    elif kind == "ellipsoid":
        a, b, c = np.linalg.norm(rotation(angles) * size, axis=1)
    else:
        a, b, c = np.abs(rotation(angles)) @ size
    return Panel(
        stock,
        float(a),
        float(b),
        float(c),
        x,
        y,
        z - float(c) / 2,
        name,
        None,
        size,
        angles,
        edge,
        kind,
    )


def skin(part, panel):
    """Return the scaled housing from the catalog when the envelope still matches."""
    if isinstance(panel, Panel):
        factors = np.divide(part.size, panel.size)
        if np.allclose(factors, factors[0], rtol=1e-8, atol=1e-10):
            scale = float(factors[0]) / 1000
            return Skin(
                tuple(d * scale for d in panel.dimensions),
                panel.angles,
                panel.edge * scale,
                panel.kind,
                tuple((r * scale, h * scale) for r, h in panel.contour),
                tuple(tuple(value * scale for value in row) for row in panel.sections),
            )
    return None


def casings(name):
    """Resolve authored profiles without changing names in the inline collision model."""
    from ..consumer import PREVIOUS_PRODUCTS
    from ..inventory import DESIGNS
    from . import robot_design

    design = DESIGNS.get(name) or robot_design(name)
    if not design:
        from ..stock import design_for_size

        design = design_for_size(name)
    if not design:
        return {}
    # Earlier inline tools retain their panel names. Only an existing part
    # with a matching envelope can use a panel, as checked by skin().
    old = PREVIOUS_PRODUCTS.get(name)
    return (_panels(old) if old else {}) | _panels(design)


def _panels(design):
    prefix = "body" if design.grams else "fixed"
    # Design.build numbers members across the whole asset, including moving
    # groups. Preserve the oriented surface of a cable or wheel on a hinge.
    panels = {}
    start = 0
    for link, blocks in [(prefix, design.members), *((j.name, j.members) for j in design.drives)]:
        for i, b in enumerate(blocks, start):
            if isinstance(b, Panel):
                panels[b.name or f"{link}_{i}"] = b
        start += len(blocks)
    return panels
