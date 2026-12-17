"""Visual skins for angled struts. Native room contacts use their enclosing boxes."""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np

from ..construction import Block


@dataclass(frozen=True)
class Panel(Block):
    dimensions: tuple = ()
    angles: tuple = ()
    edge: float = 0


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
    if not 0 < edge < min(w, d, h) / 2:
        raise ValueError(f"Panel radius does not fit {name}")
    angles = tuple(map(radians, (roll, pitch, yaw)))
    size = (w, d, h)
    a, b, c = np.abs(rotation(angles)) @ size
    return Panel(
        stock, float(a), float(b), float(c), x, y, z - float(c) / 2, name, None, size, angles, edge
    )


def skin(part, panel):
    """Return the scaled housing from the catalog when the envelope still matches."""
    if isinstance(panel, Panel):
        factors = np.divide(part.size, panel.size)
        if np.allclose(factors, factors[0], rtol=1e-8, atol=1e-10):
            scale = float(factors[0]) / 1000
            return tuple(d * scale for d in panel.dimensions), panel.angles, panel.edge * scale
    return None
