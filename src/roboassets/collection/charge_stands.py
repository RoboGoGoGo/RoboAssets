"""Charging hardware in its deployed pose. Positive Y runs toward the rear."""

from dataclasses import dataclass
from math import cos, radians, sin

import numpy as np

from .forms import _strip, plate
from .housewares import rail, shell, slab
from .keypads import _rounded
from .parts import orbit


@dataclass(frozen=True)
class Face:
    """Coordinates along a hinged surface, with depth measured out of its face."""

    center: tuple
    tilt: float

    @property
    def normal(self):
        a = radians(self.tilt)
        return (0, -cos(a), sin(a))

    def at(self, x=0, y=0, z=0):
        _, ny, nz = self.normal
        return np.array(self.center) + (x, nz * y + ny * z, -ny * y + nz * z)

    def plate(self, m, mat, w, h, t, r, *, x=0, y=0, z=0, legend=None):
        def blank():
            bevel = min(t * 0.29, r * 0.36, 1.6)
            rings = []
            for inset, depth in (
                (bevel, -t / 2),
                (0, bevel - t / 2),
                (0, t / 2 - bevel),
                (bevel * 0.25, t / 2 - bevel * 0.22),
                (bevel, t / 2),
            ):
                uv = _rounded(w - 2 * inset, h - 2 * inset, r - inset)
                rings.append(np.asarray([self.at(x + u, y + v, z + depth) for u, v in uv]))
            return _strip(rings, ends=True)

        return m.sculpt(mat, blank, legend=legend)

    def disc(self, m, mat, r, t, *, x=0, y=0, z=0, bore=0):
        e = min(t * 0.25, r * 0.11, 1.4)
        a, b = -t / 2, t / 2
        profile = [(r - e, a), (r, a + e), (r, b - e), (r - e * 0.32, b - 0.16 * e), (r - e, b)]
        if bore:
            profile.extend([(bore, b), (bore, a)])
        return shell(m, mat, profile, pos=self.at(x, y, z), axis=self.normal, closed=bool(bore))


def _divider(x):
    # Rounded upper corners on each rubber blade, straight at the foot.
    outline = _rounded(95, 47, 18)
    outline = np.vstack([outline[:14], [-47.5, -22], [47.5, -22]])
    coords, faces = plate(outline, 7, 0.9, False)
    return coords[:, [2, 0, 1]] + [x, 0, 54], faces


def _bolt(face, z):
    outline = np.array([(3, 9), (-5, -1), (-0.9, -1), (-2.8, -8), (5, 1), (1, 1)])
    pts, faces = plate(outline, 0.48, 0.09, False)
    return np.array([face.at(x, y, t + z) for x, y, t in pts]), faces


def usb(m, y, z, x=0):
    m.box("iron", x, y, z, 10, 1, 4, 0.46)
    m.box("101114", x, y - 0.5, z, 8.7, 0.7, 3, 0.32)
    m.box("steel", x, y - 0.83, z, 5.6, 0.35, 0.6)


def base(m, mat, w, d, h, r=13):
    face = Face((0, 0, h / 2), 90)
    face.plate(m, "rubber", w - 4, d - 4, 2, r - 2, z=1 - h / 2)
    face.plate(m, mat, w, d, h - 1, r, z=0.5)


def magnetic(m, face, mat, z, y=0):
    face.disc(m, mat, 25, 0.54, z=z, y=y, bore=21)
    face.plate(m, mat, 5.2, 19, 0.55, 2.4, y=y - 36, z=z)


def back_support(m, v):
    wallet = v.variant == "wallet"
    # The card pocket folds away from the magnetic flap to form an A-frame.
    if wallet:
        for tilt, y in ((21, -17), (-21, 17)):
            f = Face((0, y, 46), tilt)
            f.plate(m, "hide", 65, 97, 5, 8)
            if tilt > 0:
                f.plate(m, v.coat, 61, 93, 1, 6, z=2.8)
                magnetic(m, f, "131419", 3.42, 16)
                f.disc(m, "8b999e", 0.88, 0.6, x=-23, y=-36, z=3.35)
                f.disc(m, "101214", 2.4, 0.6, x=23, y=-36, z=3.35, bore=1.9)
            else:
                f.plate(m, "191b20", 62, 81, 3, 6, y=-5, z=-3.6)
                f.plate(m, "0e1012", 15, 6, 0.8, 2, y=-42, z=-5.2)
                for side in (-1, 1):
                    rail(m, "343439", 0.38, f.at(side * 28, -37, -5), f.at(side * 28, 31, -5))
        return
    vista = v.variant == "vista"
    angle = 14 if vista else 19
    f = Face((0, 0, 56), angle)
    f.plate(m, "space_gray" if vista else "37383e", 68, 111, 18, 9)
    f.plate(m, v.coat, 67, 110, 3, 8, z=9.8)
    magnetic(m, f, "17171b" if v.variant == "fusion_plus" else v.accent, 11.38, 18)
    # Fold-out foot is on the back, against the desk.
    foot = Face((0, 21, 14), -58)
    foot.plate(m, "iron", 19, 52, 2, 2)
    m.cylinder("blackmetal", 0, 0, 27, 3, 21, "x")
    for i in range(4):
        m.cylinder("opal", *f.at(33.85, -32 + i * 3, 0), 0.64, 1.2, "x")
    if vista:
        m.box("screen", -34, -8, 23, 2, 7, 12)
        m.box("steel", -34.8, -8, 24, 1, 2, 5)
    elif v.variant == "fusion":
        m.box("iron", 34, -6, 37, 1.2, 6, 11)
    else:
        m.box("black", 34, -10, 27, 2, 6, 9)


def flip(m, v):
    c, a = v.coat, v.accent
    if v.variant == "duo":
        base(m, "space_gray", 73, 153, 14, 12)
        deck = Face((0, 0, 15), 90)
        deck.plate(m, c, 72, 151, 5, 11)
        deck.plate(m, "rubber", 56, 36, 2, 8, y=46, z=2.7)
        deck.plate(m, "45454b", 51, 31, 1, 7, y=46, z=4)
        m.cylinder("black", 0, -51, 19, 5, 60, "x")
        panel = Face((0, -28, 77), 21)
        panel.plate(m, "1b1c20", 70, 130, 6, 11)
        panel.plate(m, c, 65, 125, 1.3, 9, z=3.3)
        for y in (-32, 0, 32):
            panel.disc(m, "66676b", 3, 0.45, z=4, y=y, bore=2)
        m.box("rubber", 0, -66, 21, 64, 14, 11, 5)
        m.box(a, 0, -76.6, 8, 21, 1, 2)
    elif v.variant in ("flow2", "flow3"):
        base(m, c, 72, 115, 13, 10)
        panel = Face((0, -34, 66), 17)
        panel.plate(m, a, 72, 118, 8, 10)
        panel.plate(m, c, 69, 115, 2, 9, z=4.5)
        panel.disc(m, "a5b2c0", 29, 1, z=5.7, y=22, bore=26)
        panel.disc(m, "a1b0be", 4, 1, z=5.7, y=22, bore=3)
        m.cylinder("steel", 0, -50, 12, 5, 61, "x")
        slab(m, "ecf3f9", 13, 25, 1, aspect=0.79, power=0.48)
        if v.variant == "flow3":
            slab(m, "space_gray", 13, 18, 1, y=35)
            watch = Face((0, 39, 26), 24)
            watch.disc(m, "steel", 17, 6)
            watch.disc(m, "opal", 15, 2, z=3)
    else:
        cube = v.variant == "cube"
        height = 28 if cube else 13
        base(m, c, 70, 70 if cube else 91, height, 13)
        slab(m, "ecf2fa" if cube else "42434b", height, 24, 1.3, aspect=0.89, power=0.55)
        arm = Face((0, 10, height + 23), -26)
        arm.plate(m, "steel" if cube else "space_gray", 32, 60, 6, 2.5)
        for y, z in ((22, height), (0, height + 47)):
            m.cylinder("iron", 0, y, z, 5, 35, "x")
        panel = Face((0, -6, height + 54), 25 if cube else 18)
        panel.plate(m, c, 69, 69, 22 if cube else 9, 13)
        if cube:
            panel.plate(m, "e0e9f2", 67, 67, 2, 12, z=11)
            panel.disc(m, a, 28, 0.8, z=12.1, bore=25)
            panel.disc(m, "f1f6fa", 24, 0.8, z=12.1)
        else:
            panel.disc(m, "blackmetal", 32, 3, z=5.6)
            panel.disc(m, a, 30, 2, z=7.9)
            m.sculpt("101012", _bolt, panel, 8.98)
            if v.variant == "plus":
                m.box("steel", 0, -45, 7, 11, 1.3, 4)
                usb(m, -46, 7)
            else:
                m.box("black", 0, 42, 6, 13, 8, 3)
        if cube:
            usb(m, -35, 13)


def pedestal(m, v):
    c, a = v.coat, v.accent
    active = v.variant == "pro_plus"
    cooling = v.variant == "pro"
    if cooling:
        base(m, "steel", 84, 103, 15, 24)
        m.box("space_gray", 0, 32, 62, 19, 25, 103, 9)
        m.badge("screen", (0, 19, 57), (15, 2, 28), "25W")
        m.loop("6ec7ae", 0, 17.9, 57, 13, 13, 0.5, "y")
        slab(m, "858589", 15, 22, 1, y=-16)
        m.cylinder("iron", 0, 24, 106, 10, 21, "y")
        head = Face((0, -7, 113), 36)
    else:
        slab(m, "rubber", 2, 48, 4, 1)
        slab(m, "space_gray" if active else c, 9, 49, 13, 2)
        m.cylinder("space_gray", 0, 12, 62, 7, 110)
        head = Face((0, -1, 118), 15)
    if active or cooling:
        head.disc(m, "space_gray" if active else "steel", 30, 64 if active else 43)
        end = 32 if active else 21.5
        head.disc(m, "iron", 30, 8, z=end + 3)
        for x, y in orbit(54, 30):
            head.disc(m, "646366", 0.7, 6, x=x, y=y, z=end + 3)
        head.disc(m, "steel", 30, 2, z=end + 7.4)
        head.disc(m, a, 28, 3, z=end + 9)
        if active:
            m.sculpt("0e0e10", _bolt, head, end + 10.54)
            slab(m, "545458", 16, 15, 2, y=-15)
            m.cylinder("steel", 0, 26, 136, 14, 8)
            slab(m, "opal", 140, 13, 2, y=26)
        else:
            head.disc(m, "75747a", 23, 1, z=end + 10.6, bore=21)
    else:
        head.disc(m, c, 29, 15)
        head.disc(m, a, 28, 1.6, z=8)
        m.sculpt("17181c", _bolt, head, 8.9)
        usb(m, -49, 9)


def _opening(w, d, h, r, holes):
    """Partition a rounded base into contiguous panels with true through-holes."""
    from .forms import _join

    patches = []
    # The end panels each have one circular opening. Bridge their shared
    # straight edge with the centre panel, without any interior faces.
    for x1, x2, x, radius in holes:
        lo, hi = x1 - x, x2 - x
        angles = np.linspace(0, np.pi / 2, 17)
        corners = []
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            outer = x2 == w / 2 if sx == 1 else x1 == -w / 2
            edge = hi if sx == 1 else lo
            if outer:
                a = angles + i * np.pi / 2
                corners.extend(
                    np.c_[edge + sx * (-r) + r * np.cos(a), sy * (d / 2 - r) + r * np.sin(a)]
                )
            else:
                corners.append((edge, sy * d / 2))
        # Polar subdivision keeps the inside wall round even on straight sides.
        border = []
        for i, pt in enumerate(corners):
            q = corners[(i + 1) % len(corners)]
            n = max(1, round(np.linalg.norm(np.subtract(pt, q)) / 3))
            border.extend(np.linspace(pt, q, n, endpoint=False))
        xy = np.array(border)
        unit = xy / np.linalg.norm(xy, axis=1)[:, None]

        def ring(arr, z, x=x):
            return np.c_[arr + [x, 0], np.full(len(arr), z)]

        outer0, outer1 = ring(xy, 0), ring(xy, h)
        strip = [
            outer0,
            outer1,
            ring(unit * (radius + 0.7), h),
            ring(unit * radius, h - 0.7),
            ring(unit * radius, 0.7),
            ring(unit * (radius + 0.7), 0),
            outer0,
        ]
        pts, faces = _strip(strip)
        for join in (x1, x2):
            if abs(join) < w / 2:
                faces = faces[~np.isclose(pts[faces, 0], join).all(axis=1)]
        patches.append((pts, faces))
    return _join(patches)


def multi(m, v):
    c, a = v.coat, v.accent
    if v.variant == "trio":
        m.sculpt(c, _opening, 209, 97, 10, 16, [(-104.5, 0, -69, 19), (0, 104.5, 62, 32)])
        slab(m, "3d3f42", 10, 23, 1, aspect=1.15, power=0.39)
        m.cylinder("black", 62, 30, 9, 5, 34, "x")
        arm = Face((62, 14, 31), -33)
        arm.plate(m, a, 24, 56, 5, 2.2)
        panel = Face((62, 3, 68), 19)
        panel.disc(m, "space_gray", 31, 7)
        panel.disc(m, "232325", 30, 2.7, z=4)
        m.cylinder("steel", -69, 18, 9, 4, 19, "x")
        watch = Face((-69, 10, 23), -27)
        watch.disc(m, "space_gray", 17, 7)
        watch.disc(m, "opal", 15, 2, z=4)
        for x in (-80, 80):
            m.box("rubber", x, 0, 0, 13, 86, 2)
    elif v.variant == "dock5":
        base(m, "space_gray", 220, 125, 31, 19)
        Face((0, 0, 31), 90).plate(m, "rubber", 219, 123, 5, 19)
        for x in (-37, -6, 25, 56, 87):
            m.sculpt("rubber", _divider, x)
        for i in range(4):
            x = -21 + i * 31
            if i >= 2:
                usb(m, -62.4, 20, x)
            else:
                m.box("black", x, -62, 20, 14, 3, 7)
                m.box("34343a", x, -63.5, 20, 11, 1, 2)
        for i in range(20):
            m.box("iron", -37 + i * 6, -62, 8, 3, 2, 6)
        slab(m, "27282b", 33.5, 29, 1.4, x=-72)
        m.box("95d9de", -110, 0, 15, 1, 14, 2)
    elif v.variant == "dual_slot":
        # Stepped extrusion, with a narrow front and a deep rear channel.
        m.box("steel", 0, 0, 3, 150, 110, 6, 2)
        for y, z, d in [(-43, 12, 17), (-14, 23, 34)]:
            m.box("steel", 0, y, z, 150, d, 6, 2)
            m.box("rubber", 0, y, z + 3, 148, d - 2, 3)
        for y, h in ((-53, 25), (-32, 46), (4, 68)):
            m.box("steel", 0, y, h / 2, 150, 5, h, 2)
            m.box("rubber", 0, y, h - 8, 150, 7, 19, 3)
        for y in (-44, 43):
            m.box("rubber", 0, y, 0, 145, 12, 2)
    else:
        base(m, "27272b", 89, 89, 15, 21)
        top = Face((0, 0, 15), 90)
        top.plate(m, c, 86, 86, 4, 18)
        top.plate(m, a, 66, 46, 1.2, 11, y=-15, z=2)
        m.cylinder("blackmetal", 0, 28, 22, 8, 34, "x")
        arm = Face((0, 13, 73), -16)
        arm.plate(m, "26272b", 36, 112, 14, 6)
        arm.plate(m, "161618", 29, 75, 3, 9, z=-7)
        m.cylinder("iron", 0, 0, 126, 7, 27, "x")
        phone = Face((0, -10, 126), 16)
        phone.disc(m, c, 29, 13)
        phone.disc(m, "rubber", 28, 3, z=7)
        m.box("black", 0, 37, 80, 25, 48, 6, 2)
        slab(m, "iron", 81, 18, 7, y=62)
        slab(m, "opal", 85, 14, 2, y=62)


def puck(m, v):
    if v.variant == "magsafe":
        m.sculpt("steel", _opening, 81, 81, 5, 19, [(-40.5, 40.5, 0, 28)])
        m.box("rubber", 0, 34, 5, 5, 13, 1)
        m.ring("chrome", 0, 0, 5, 29, 1, 28)
    elif v.variant == "watch":
        base(m, "space_gray", 44, 43, 10, 11)
        slab(m, "black", 10, 16, 1)
        slab(m, "opal", 10.8, 14, 1.4)
        slab(m, "e5eaf1", 11.5, 10, 1)
        m.box("steel", 0, 24, 5, 9, 8, 3)
        m.box("black", 0, 28, 5, 7, 0.5, 2)
    else:
        slab(m, "steel", 9, 32, 18)
        slab(m, "black", 18, 30, 3)
        for x, y in orbit(46, 26):
            rail(m, "iron", 1, (x * 0.81, y * 0.81, 19), (x * 1.12, y * 1.12, 19))
        slab(m, "steel", 20, 21, 3)
        m.loop("91dbef", 0, -9, 21.5, 9, 9, 0.52)
        rail(m, "rubber", 2, (0, 30, 8), (0, 68, 8), (49, 68, 8), (49, 16, 8))
        m.box("steel", 49, 7, 8, 12, 20, 6, 2)
        m.box("chrome", 49, -6, 8, 9, 8, 3)


def build(m, v):
    if v.variant in ("wallet", "vista", "fusion", "fusion_plus"):
        back_support(m, v)
    elif v.variant in ("magfusion", "pro_plus", "pro"):
        pedestal(m, v)
    elif v.variant in ("fold", "trio", "dock5", "dual_slot"):
        multi(m, v)
    elif v.form == "puck":
        puck(m, v)
    elif v.variant in ("duo", "flow2", "flow3", "cube", "plus", "mag_l"):
        flip(m, v)
    else:
        raise ValueError(v.variant)
