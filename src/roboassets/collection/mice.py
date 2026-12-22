"""Mouse shells and controls. The cable end of the mouse points along -Y."""

from dataclasses import dataclass
from math import pi

import numpy as np

from .forms import _strip
from .housewares import rail


def _outline(a, b, power, n=80):
    t = np.arange(n) * (2 * pi / n)
    xy = np.column_stack((np.cos(t), np.sin(t)))
    return np.sign(xy) * np.abs(xy) ** (2 / power) * [a, b]


def _band(xy, levels):
    return _strip(
        [np.column_stack((xy * scale, np.full(len(xy), z))) for scale, z in levels], ends=True
    )


@dataclass(frozen=True)
class Shell:
    """A domed upper surface shared by the palm rest and the inset keys."""

    radius: float
    length: float
    power: float
    rim: float
    height: float
    rise: float
    waist: float = 0

    def shape(self, xy):
        x, y = xy.T
        return np.column_stack((x * (1 - self.waist * np.exp(-((y / 22) ** 2))), y))

    def surface(self, xy, lift=0):
        x, y = xy.T
        r = (abs(x / self.radius) ** self.power + abs(y / self.length) ** self.power) ** (
            2 / self.power
        )
        z = self.rim + (self.height - self.rim) * np.maximum(1 - r, 0) ** 0.61 * (
            1 + self.rise * y / self.length
        )
        return np.column_stack((self.shape(xy), z + lift))

    def cover(self):
        xy = _outline(self.radius, self.length, self.power)
        skirt = np.column_stack((self.shape(xy) * 0.98, np.full(len(xy), self.rim - 1.5)))
        return _strip(
            [skirt, *(self.surface(xy * np.cos(t)) for t in np.linspace(0, 1.53, 21))], ends=True
        )

    def key(self, boundary, lift):
        # The perimeter follows the dome all the way around the inset.
        center = boundary.mean(axis=0)
        rings = [self.surface(boundary, -1.3), self.surface(boundary, lift * 0.45)]
        rings.extend(
            self.surface(center + (boundary - center) * s, lift)
            for s in np.linspace(0.982, 0.05, 15)
        )
        return _strip(rings, ends=True)

    def seam(self, m, start, end, width=0.35, color="101013"):
        y = np.linspace(start, end, 24)
        m.tube(color, width, *self.surface(np.column_stack((0 * y, y)), 0.68))

    def z(self, y):
        return self.surface(np.array([[0, y]]))[0, 2]


def _tread(width, radius, center, tilt):
    """Stagger the ridges along the axle to form a knurled scroll wheel."""
    rings = []
    t = np.arange(96) * pi / 48
    for i, x in enumerate(np.linspace(-width / 2, width / 2, 15)):
        r = radius - 0.48 * (2 * x / width) ** 8 + 0.18 * np.cos(t * 32 + i * pi)
        y, z = r * np.cos(t), r * np.sin(t)
        rings.append(
            np.column_stack(
                (x * np.cos(tilt) - z * np.sin(tilt), y, x * np.sin(tilt) + z * np.cos(tilt))
            )
            + center
        )
    return _strip(rings, ends=True)


def _base(m, s, color):
    edge = s.shape(_outline(s.radius, s.length, s.power))
    m.sculpt(
        color,
        _band,
        edge,
        [(0.84, 0.6), (0.91, 1.1), (0.98, 4), (1, s.rim - 2), (0.995, s.rim - 0.9)],
    )
    m.sculpt("111115", _band, edge, [(0.985, s.rim - 1.4), (0.994, s.rim - 0.45)])
    for y in (-0.62 * s.length, 0.62 * s.length):
        m.box("424348", 0, y, 0.61, s.radius * 1.04, 7, 1.22, 0.55)
    m.box("141416", 0, 0, 0.67, 12, 19, 1.1)
    m.box("434044", 0, 0, 0.2, 5, 8, 0.4)


def _wheel(m, s, y, color, width=6):
    slot = _outline(width / 2 + 0.9, 8.1, 6) + [0, y]
    m.sculpt("0c0c0e", s.key, slot, 1)
    m.sculpt(color, _tread, width, 7.4, (0, y, s.z(y) - 3.6), 0)


def _satechi(m, v):
    k = v.variant
    slim = k == "slim_ex"
    travel = k == "travel"
    s = Shell(v.width / 2, 55.5, 4.3 if slim else 2.85 if travel else 2.42, 10, 30, 0.30)
    _base(m, s, "ededef" if slim else "1c1c20")
    m.sculpt(v.coat, s.cover)
    if not travel:
        # The M1 and C1 have an oval black inlay surrounded by an exposed metal lip.
        edge = (
            _outline(28, 27.2, 4.1) + [0, -25.1] if slim else _outline(23.2, 30, 2.2) + [0, -19.5]
        )
        m.sculpt("999b9f" if slim else "a0a0a5", s.key, edge * 1.012, 0.29)
        m.sculpt(v.accent, s.key, edge, 0.67)
    s.seam(m, -51 if slim else -49, -11 if slim else -8, 0.33, "88898b" if slim else "0b0b0d")
    _wheel(m, s, -31 if slim else -29, "steel" if slim else "rubber" if travel else "747477")
    if travel:
        m.cylinder("404043", 0, -9, s.z(-9), 3.1, 1.9)
    else:
        s.seam(m, -16, -13, 0.51, "4ac9da")
        if k == "c1":
            m.box("111115", 0, -8, s.z(-8), 4.3, 8.6, 2.8, 1.35)
            m.box("36363b", 0, -8, s.z(-8) + 1, 3.2, 7.3, 1.6, 0.76)
    if k == "c1":
        # Only the lead at the strain relief is included in the working envelope.
        m.cylinder("17171b", 0, -57, 6, 3.2, 10, "y")
        rail(m, "rubber", 1.96, (0, -59, 6), (0, -77, 2.6), (3, -88, 2.5), (10, -95, 2.5))
    else:
        m.box("59595c", 0, -54.5, 5.7, 10.1, 2.2, 4.2, 1.03)
        m.box("0b0b0e", 0, -55.25, 5.7, 8.8, 1, 3.4, 0.49)
        m.box("49494d", 0, -55.61, 5.7, 6, 0.5, 0.77)


def _gaming(m, v):
    midnight = v.variant == "midnight"
    m8 = v.variant == "m8"
    comfort = v.variant == "comfort"
    s = Shell(
        33 if midnight else v.width / 2,
        v.depth / 2,
        3.05 if m8 else 2.63,
        10,
        38,
        0.61,
        0.12 if midnight else 0.07,
    )
    _base(m, s, "19191c")
    m.sculpt("232326" if comfort else v.coat, s.cover)
    if midnight:
        # An extended side support for the thumb.
        ledge = _outline(14, 32, 2.7) + [-30, 7]
        m.sculpt("27272a", _band, ledge, [(0.99, 2), (1, 5), (0.87, 11), (0.55, 15)])
    edge = _outline(s.radius * 0.90, s.length * 0.47, 2.35) + [0, -s.length * 0.45]
    if comfort:
        edge = _outline(s.radius * 0.87, s.length * 0.86, 2.45)
    m.sculpt("111115", s.key, edge * 1.015, 0.29)
    m.sculpt(v.coat if comfort else "2c2c30", s.key, edge, 0.68)
    s.seam(m, -s.length * 0.9, -2, 0.48)
    if not m8:
        strip = _outline(5.4 if midnight else 4.6, 21, 3.8) + [0, -22]
        m.sculpt("121214", s.key, strip, 1.1)
        m.box("39393b", 0, -10, s.z(-10) + 0.65, 4, 8, 3, 1.3)
    _wheel(m, s, -28, v.accent if m8 else "1c1c1e", 7)
    for y in (-17, -2):
        m.box(v.accent if m8 else "16161b", -s.radius * 0.88, y, 16, 5, 13.8, 4.6, 2.25)
    if comfort:
        for sign in (-1, 1):
            m.oval("rubber", sign * 31, 2, 13, 9, 62, 18)
    elif not m8:
        edge = _outline(8.5, 7.8, 2, 40) + [0, 36]
        m.sculpt("232326", s.key, edge, 0.26)
        m.tube("d9dbd9" if midnight else "171719", 0.54, *s.surface(edge, 0.32), closed=True)


def _upright(m, v):
    # The narrow ridge sits over the concave thumb side. The primary
    # buttons and the axle slope away on the opposite side.
    bm = v.variant == "bm27"
    base = _outline(39, 55, 2.65 if bm else 2.23)
    m.sculpt("19191c", _band, base, [(0.88, 0), (0.99, 3), (1, 7), (0.96, 10)])
    levels = [
        (6, 39, 54, 0, 0),
        (12, 37, 53, 2, 0),
        (18, 32, 51, 6, 0),
        (25, 28, 49, 8, 0),
        (36, 25, 44, 7, 0),
        (48, 21, 38, 4, 1),
        (58, 17, 31, 0, 3),
        (65, 11, 22, -3, 5),
        (69, 5, 12, -5, 6),
        (70, 2, 6, -6, 6),
    ]

    if not bm:
        levels = [(z, rx, ry * (1 - 0.08 * z / 70), dx - z / 8, dy) for z, rx, ry, dx, dy in levels]

    def crown():
        rings = []
        for z, rx, ry, dx, dy in levels:
            xy = _outline(rx, ry, 2.4) + [dx, dy]
            rings.append(np.column_stack((xy, np.full(len(xy), z))))
        return _strip(rings, ends=True)

    m.sculpt(v.coat, crown)

    # Evaluate the same cross sections as the shell so the key plate
    # stays flush across the steep change in slope near the thumb ridge.
    def side(u, z, lift=0, sign=1):
        heights, *profiles = zip(*levels, strict=True)
        rx, ry, dx, dy = (np.interp(z, heights, values) for values in profiles)
        x = dx + sign * (rx * (1 - abs(u) ** 2.4) ** (1 / 2.4) + lift)
        return np.stack((x, dy + ry * u, z), axis=-1)

    def pad():
        boundary = _outline(0.73, 23, 3) if bm else _outline(0.56, 25.5, 2.48)
        rings = []
        for scale, lift in [
            (1, -1.0),
            (1, 0.55),
            *((s, 1.05) for s in np.linspace(0.98, 0.04, 19)),
        ]:
            u, z = (boundary * scale).T
            rings.append(side(u + offset, z + 41, lift))
        return _strip(rings, ends=True)

    offset = -0.23 if bm else -0.41
    m.sculpt(v.accent, pad)
    y = np.linspace(-0.95, 0.48 if bm else 0.13, 24)
    z = 45 if bm else 40
    m.tube("141418", 0.57, *side(y, np.full_like(y, z), 1.02))
    center = side(-0.52 if bm else -0.65, z, -2.5)
    m.sculpt("16161a" if bm else "767579", _tread, 7, 8, center, -1.02)
    for i in (-1, 1):
        m.box("19191c", -16 if bm else -22, 2 + i * 8, 49, 8, 14, 5, 2.4)
    if not bm:
        for j in range(10):
            z = np.array([9, 12, 18, 25, 36, 41])
            m.tube("38383c", 0.88, *side(np.full(z.shape, (j - 4.5) * 0.085), z, 0.1, -1))
    m.box("141415", 0, -53, 7, 10, 3, 4)


def build(m, v):
    if v.form == "vertical_mouse":
        _upright(m, v)
    elif v.variant in ("m1", "c1", "slim_ex", "travel"):
        _satechi(m, v)
    elif v.variant in ("midnight", "nightfall", "m8", "comfort"):
        _gaming(m, v)
    else:
        raise ValueError(v.variant)
