"""IDEALISK spring tea infuser. Construction dimensions in mm, handle toward -Y."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site, Spring
from .forms import _strip, _turn, _wire
from .parts import Model

IDEALISK = "ikea_46956800"
CUP = 18.68
DEPTH = 17.08
RIM = 21.28
CY = 150 - RIM
WIRE = 0.163
THREADS = 68
GRIP = 73.5
COIL = 6.94
END = 7.92
SPRING_WIRE = 1.92
CURL = 1.64
CENTRE = 97.22
PIN_X = 11.98
PIN_Y = 89.77
EYE = 1.59
TRAVEL = np.deg2rad(37.0)


def merge(shells):
    vertices = []
    faces = []
    offset = 0
    for v, f in shells:
        vertices.append(v)
        faces.append(f + offset)
        offset += len(v)
    return np.vstack(vertices), np.vstack(faces)


def _cloth():
    """Warp and weft on an equidistant polar grid meet the folded rim at both ends."""
    grid = (np.arange(THREADS) + 0.5) * (2.0 / THREADS) - 1
    for col, u in enumerate(grid[1:-1], 1):
        end = np.sqrt(0.982**2 - u * u)
        v = np.r_[-end, grid[abs(grid) < end - 0.0001], end]
        step = (v + 1) * (0.5 * THREADS) - 0.5
        radius = np.hypot(u, v)
        theta = np.pi / 2 * radius
        k = np.sin(theta) / radius
        # Alternate on both axes so each strand goes over then under its neighbours.
        weave = 0.56 * WIRE * np.cos(np.pi * (col + step))
        for swap in (False, True):
            y, z = (v * k, u * k) if swap else (u * k, v * k)
            n = np.column_stack([np.cos(theta), y, z])
            pts = n * np.array([DEPTH, CUP, CUP]) + [1.52, CY, 0]
            pts += (-1 if swap else 1) * weave[:, None] * n
            yield _strip(_wire(pts, WIRE, n, False)[:, ::2], ends=True)


def _rim(coarse=False):
    """A flanged double return captures the wire ends."""
    profile = [
        (0.045, 18.91),
        (0.11, 18.55),
        (0.37, 18.32),
        (0.72, 18.19),
        (1.92, 18.19),
        (2.19, 18.31),
        (2.29, 18.50),
        (2.29, 18.71),
        (2.18, 18.90),
        (2.01, 18.96),
        (1.44, 19.1),
        (0.99, 19.4),
        (0.86, 19.88),
        (0.99, 20.4),
        (1.26, 20.74),
        (1.39, 20.94),
        (1.36, 21.13),
        (1.24, RIM),
        (0.92, RIM),
        (0.46, 21.15),
        (0.18, 20.84),
        (0.045, 20.39),
    ]
    t = _turn(profile, 24 if coarse else 96)
    rings = t[:, :, [1, 0, 2]] * [1, -1, 1] + [0, CY, 0]
    return np.concatenate([rings, rings[:1]], axis=0)[::-1]


def _welded(rings):
    v, f = _strip(rings)
    count = len(v) - rings.shape[1]
    return v[:count], f % count


@lru_cache
def _basket():
    return merge(_cloth()), _welded(_rim())


def _loop(coarse):
    # The terminal wires leave the one and a half turns on opposite faces.
    angle = np.linspace(0, -3 * np.pi, 49 if coarse else 157)
    path = np.column_stack(
        [COIL * np.cos(angle), END + COIL * np.sin(angle), np.linspace(-CURL, CURL, len(angle))]
    )
    return _wire(path, SPRING_WIRE, [0, 0, 1], coarse)


def _rail(coarse):
    # Flatten the middle of the arm to give both pads the same contact height.
    line = np.linspace(END, PIN_Y - 3.8, 8 if coarse else 32)
    extras = np.array([41, GRIP, 79])
    y = np.sort(np.r_[line[np.min(abs(line[:, None] - extras), axis=1) > 1.0], extras])
    t = (y - END) / (PIN_Y - END)
    x = COIL + (PIN_X - COIL) * (t + 0.161 * np.sin(t * np.pi))
    x -= np.clip((y - (PIN_Y - 7)) / 4, 0, 1) * 0.03

    def ease(v):
        v = np.clip(v, 0, 1)
        return v * v * (3 - 2 * v)

    z = -CURL * (1 - ease((y - END) / (41 - END))) - 0.85 * ease((y - 79) / 5.3)
    return _wire(np.column_stack([x, y, z]), SPRING_WIRE, [0, 0, 1], coarse)


def _polar(radius, t):
    return radius * np.column_stack([np.cos(t), np.sin(t)])


def _layer(points, z):
    return np.stack(
        [np.column_stack([points, np.full(len(points), z + dz)]) for dz in (0.51, -0.51)], axis=1
    )


def _eye(center, border, z):
    dist = np.linalg.norm(border - center, axis=1)
    inner = center + (border - center) * (EYE / dist[:, None])
    outer = _layer(border, z)
    inside = _layer(inner, z)
    for i in range(len(inner)):
        a, b = inside[i - 1], inside[i]
        gap = np.arccos(np.clip((inner[i - 1] - center) @ (inner[i] - center) / EYE**2, -1, 1))
        if gap < 0.35:
            yield [a, outer[i - 1], outer[i], b]
            continue
        u = inner[i - 1] - center
        q = np.arctan2(u[1], u[0])
        points = _layer(center + _polar(EYE, q + np.linspace(0, gap, 13)), z)
        for j in range(12):
            yield [points[j], outer[i - 1 if j < 6 else i], points[j + 1]]
        yield [points[6], outer[i - 1], outer[i]]


def _plate():
    # A narrow boss at the outer rivet and a wider boss at the hinge.
    a = np.arctan2(PIN_Y - CENTRE, PIN_X)
    half = 1.88
    small, big = 2.89, 3.23
    C = np.array([0, CENTRE])
    H = np.array([PIN_X, PIN_Y])
    f = np.arcsin(half / big)
    c = C + np.vstack(
        [
            _polar(big, np.linspace(a + f, 0.4, 8)),
            np.array(
                [
                    [3.13, 1.78],
                    [3.07, 2.54],
                    [3.07, 4.2],
                    [2.99, 10.27],
                    [2.81, 10.68],
                    [2.54, 10.94],
                    [2.16, 11.07],
                    [0.82, 11.07],
                    [0.46, 10.97],
                    [0.21, 10.64],
                    [0.19, 10.37],
                    [0.12, 5.08],
                    [0.04, 3.58],
                    [-0.1, 3.37],
                ]
            ),
            _polar(big, np.linspace(1.665, a - f + 2 * np.pi, 32)),
        ]
    )
    g = np.arcsin(half / small)
    h = H + _polar(small, np.linspace(a + np.pi + g, a + 3 * np.pi - g, 40))
    yield from _eye(C, c, 0.6)
    yield from _eye(H, h, 0.6)
    yield _layer(np.array([c[-1], h[0], h[-1], c[0]]), 0.6)


def _tab():
    p = np.array([PIN_X, PIN_Y])
    outer = p + np.vstack(
        [
            _polar(2.64, np.linspace(-0.24, np.pi + 0.24, 30)),
            [
                [-2.44, -1.36],
                [-2.32, -2.6],
                [-2.15, -3.66],
                [-1.54, -5.06],
                [-1.33, -5.72],
                [-0.98, -6.05],
                [0.43, -6.05],
                [0.78, -5.71],
                [1.02, -5.02],
                [1.91, -3.31],
                [2.44, -1.7],
            ],
        ]
    )
    yield from _eye(p, outer, -0.61)


def _rivet(x, y):
    # Dimple on the back, round swaged head on the front.
    profile = [
        (-1.73, 1.17),
        (-1.78, 1.33),
        (-1.76, 1.56),
        (-1.68, 1.82),
        (-1.5, 1.92),
        (-1.35, 1.93),
        (-1.23, 1.87),
        (-1.18, 1.76),
        (-1.18, 1.42),
        (1.18, 1.42),
        (1.18, 1.78),
        (1.23, 1.91),
        (1.34, 1.97),
        (1.53, 1.95),
        (1.71, 1.83),
        (1.92, 1.6),
        (2.08, 1.26),
        (2.14, 0.78),
        (2.16, 0.28),
        (2.16, 0.05),
        (0.75, 0.05),
        (0.71, 0.67),
        (0.59, 0.96),
        (0.35, 1.05),
        (-1.58, 1.05),
    ]
    rings = _turn(profile, 32)[:, :, [0, 2, 1]] * [1, -1, 1] + [x, y, 0]
    return _welded(np.concatenate([rings, rings[:1]], axis=0))


def _side(mesh, side):
    return mesh[0] * [side, 1, side], mesh[1]


@lru_cache
def surfaces():
    from .peeler import _wall

    cloth, rim = _basket()
    arm = _strip(_rail(False), ends=True)
    plate = _wall(_plate())
    tab = _wall(_tab())
    components = [
        ("fixed", "pan_steel", _rivet(0, CENTRE)),
        ("coil", "pan_steel", _strip(_loop(False), ends=True)),
    ]
    for s, key in ((-1, "left"), (1, "right")):
        components.extend(
            [
                (key, "steel", _side(plate, s)),
                (key, "chrome", _side(rim, s)),
                (key, "scoop_satin", _side(cloth, s)),
                (key, "pan_steel", _rivet(s * PIN_X, PIN_Y)),
                (key + "_arm", "steel", _side(tab, s)),
                (key + "_arm", "pan_steel", _side(arm, s)),
            ]
        )
    return tuple(components)


def _state(q):
    # The two pin locations follow the jaw rotations. The spring eye slides
    # on the symmetry axis, keeping both arm lengths constant.
    x = PIN_X * np.cos(q) + (PIN_Y - CENTRE) * np.sin(q)
    y = CENTRE + (PIN_Y - CENTRE) * np.cos(q) - PIN_X * np.sin(q)
    length2 = (PIN_X - COIL) ** 2 + (PIN_Y - END) ** 2
    fore = np.sqrt(length2 - (x - COIL) ** 2)
    tilt = np.arctan2(PIN_X - COIL, PIN_Y - END) - np.arctan2(x - COIL, fore)
    return tilt, y - fore - END


@lru_cache
def rest():
    # Two points of the opposite rims and the heel of the handle support the tool.
    spring = surfaces()[1][2][0]
    hoop = surfaces()[3][2][0]
    lo, hi = 0.0, 0.3
    for _ in range(48):
        pitch = 0.5 * (lo + hi)
        up = np.array([0, np.sin(pitch), np.cos(pitch)])
        if (hoop @ up).min() < (spring @ up).min():
            lo = pitch
        else:
            hi = pitch
    frame = np.stack(([1, 0, 0], np.cross(up, [1, 0, 0]), up))
    bounds = np.vstack([v @ frame.T for _, _, (v, _) in surfaces()])
    shift = 0.5 * (bounds.max(axis=0) + bounds.min(axis=0))
    shift[2] = bounds[:, 2].min()
    return frame, shift


def place(p):
    frame, shift = rest()
    return np.asarray(p) @ frame.T - shift


@lru_cache
def _mesh(i):
    v, f = surfaces()[i][2]
    return place(v), f


class Infuser(Model):
    def __init__(self):
        super().__init__()
        self.mass = 16
        for i, (_, material, _) in enumerate(surfaces()):
            self.sculpt(material, _mesh, i)
        self.grasp(7)

    def asset(self, name, finish_override=None):
        free = super().asset(name, finish_override)
        sites = []
        y = _rail(False)
        hand = y[np.argmin(np.abs(y.mean(axis=1)[:, 1] - GRIP))]
        anchor = hand[np.argmax(hand[:, 0])]
        for sign, i, site in zip((-1, 1), (7, 13), free.sites, strict=True):
            p = free.parts[i + 1]
            point = place(anchor * [sign, 1, sign]) * 0.001
            sites.append(
                replace(
                    site,
                    actions=("grasp", "squeeze"),
                    part=p.name,
                    offset=np.clip((point - p.center) / p.half, -1, 1),
                )
            )
        for sign, i, side in ((-1, 3, "left"), (1, 9, "right")):
            p = free.parts[i + 1]
            point = place([sign * 1.0, 150, 0]) * 0.001
            sites.append(
                Site(
                    side + "_rim",
                    p.name,
                    ("strain", "dip"),
                    np.clip((point - p.center) / p.half, -1, 1),
                )
            )
        return replace(free, sites=tuple(sites))


@lru_cache
def recipe():
    return Infuser()


def _sweep(section, n):
    """Extrude convex patches around the basket's X axis."""
    x, r = np.array(section).T
    rings = np.array(
        [
            np.column_stack([x, CY + r * np.cos(a), r * np.sin(a)])
            for a in np.arange(n + 1) * (2 * np.pi / n)
        ]
    )
    for a, b in zip(rings[:-1], rings[1:], strict=True):
        yield np.vstack([a, b])


def _cup_blocks():
    # Approximate the screen by a thin porous-wall envelope. There is no
    # plug inside either cup. Support a probe down to a few millimetres.
    t = np.linspace(0.03, np.pi / 2, 13)[:-1]
    outside = np.column_stack([1.52 + (DEPTH + 0.17) * np.sin(t), (CUP + 0.17) * np.cos(t)])
    inside = np.column_stack([1.52 + (DEPTH - 0.17) * np.sin(t), (CUP - 0.17) * np.cos(t)])
    for i in range(1, len(t)):
        yield from _sweep([inside[i - 1], inside[i], outside[i], outside[i - 1]], 28)
    a = np.arange(28) * 2 * np.pi / 28
    yield np.vstack(
        [
            np.column_stack([np.full(len(a), x), CY + r * np.cos(a), r * np.sin(a)])
            for x, r in (inside[-1], (1.52 + DEPTH + 0.17, outside[-1, 1]))
        ]
    )


def _ribbon(a, b, z, w, t):
    delta = np.subtract(b, a)
    v = delta[::-1] * [-1, 1] * (w / (2 * np.linalg.norm(delta)))
    xy = np.array([a - v, b - v, b + v, a + v])
    return np.vstack([np.column_stack([xy, np.full(4, z + dz)]) for dz in (-t / 2, t / 2)])


def _pin(x, y):
    r1, r2 = 1.74, 1.8
    a = np.arange(12) * np.pi / 6
    return np.vstack(
        [
            np.column_stack([x + r * np.cos(a), y + r * np.sin(a), np.full(12, z)])
            for r, z in [(r1, -1.74), (r2, 2.08)]
        ]
    )


def _straight(path):
    for x, y in zip(path[:-1], path[1:], strict=True):
        yield np.vstack((x, y))


def _half_blocks():
    yield _ribbon([0, CENTRE], [PIN_X, PIN_Y], 0.6, 3.82, 1.02), 0
    yield _ribbon([1.55, CENTRE], [1.55, CENTRE + 11.07], 0.6, 2.94, 1.02), 0
    yield from (
        (b, 1)
        for b in _sweep(
            [(0.045, 18.51), (0.87, 18.51), (1.24, RIM), (0.92, RIM), (0.045, 20.4)], 48
        )
    )
    yield from (
        (b, 1) for b in _sweep([(0.87, 18.25), (2.23, 18.25), (2.23, 18.87), (0.94, 19.45)], 32)
    )
    yield from ((p, 2) for p in _cup_blocks())
    yield _pin(PIN_X, PIN_Y), 3
    yield _ribbon([PIN_X - 0.32, PIN_Y - 6.05], [PIN_X, PIN_Y + 1.7], -0.61, 4.22, 1.02), 4
    yield from ((p, 5) for p in _straight(_rail(True)))


def blocks():
    yield place(_pin(0, CENTRE)), 0
    for p in _straight(_loop(True)):
        yield place(p), 1
    for p, i in _half_blocks():
        for side, offset in ((-1, 2), (1, 8)):
            yield place(p * [side, 1, side]), i + offset


def coordinates(angle):
    """Physical joint coordinates for a URDF, SDF or USD controller, in SI units."""
    if not 0 <= angle <= TRAVEL:
        raise ValueError("Jaw angle outside travel")
    tilt, slide = _state(angle)
    return {
        "left": float(angle),
        "right": float(angle),
        "coil": float(-slide * 0.001),
        "left_arm": float(tilt),
        "right_arm": float(tilt),
    }


class Follower(Joint):
    """Nominal geared travel parameterizes the exact moving hinge."""

    def transform(self, q):
        if not 0 <= q + 1e-9 <= self.travel + 2e-9:
            raise ValueError("Joint outside range")
        tilt, slide = _state(q * TRAVEL / self.travel)
        result = super().transform(tilt if self.pivot is not None else 0.0)
        result[:3, 3] += rest()[0][:, 1] * slide * 0.001
        return result


def guided_joint(**kwargs):
    kind = Joint if kwargs["name"] in ("left", "right") else Follower
    return kind(**kwargs)


@lru_cache
def linkage():
    frame, _ = rest()
    axis = frame[:, 2]
    tilt, slide = _state(TRAVEL)
    joints = []
    for s, key in ((-1, "left"), (1, "right")):
        joints.append(
            Joint(
                key,
                -s * axis,
                float(TRAVEL),
                place([s, 150, 0]) * 0.001,
                place([0, CENTRE, 0]) * 0.001,
                damping=0.0,
                resistance=0.0,
                spring=Spring(0.039, rest=-0.044, damping=0.001),
            )
        )
    for s, key in ((-1, "left_arm"), (1, "right_arm")):
        joints.append(
            Follower(
                key,
                s * axis,
                float(tilt),
                place([s * 11.5, GRIP, 0]) * 0.001,
                place([s * COIL, END, 0]) * 0.001,
                damping=0.0,
                resistance=0.0,
            )
        )
    joints.append(
        Follower(
            "coil",
            -frame[:, 1],
            float(-slide * 0.001),
            place([0, END - COIL, -CURL * 2 / 3]) * 0.001,
            damping=0.0,
            resistance=0.0,
        )
    )
    return tuple(joints)


def _pads():
    """Coarser pockets for the native fixture's box contacts. Masses in grams."""
    yield 0, np.array([[-1.7, CENTRE - 1.7, -1.7], [1.7, CENTRE + 1.7, 2.0]]), 0.0
    for p in _straight(_loop(True)[::3]):
        yield 1, p, 1.40 / 16
    for side, i in ((-1, 2), (1, 8)):
        mult = np.array([side, 1, side])
        yield i, _ribbon([1.55, CENTRE], [1.55, CENTRE + 11.07], 0.6, 2.94, 1.02) * mult, 0.25
        for u in np.arange(4) * 0.25:
            a = np.array([0, CENTRE])
            delta = np.array([PIN_X, PIN_Y - CENTRE])
            yield i, _ribbon(a + u * delta, a + (u + 0.25) * delta, 0.6, 3.82, 1.02) * mult, 0.13
        for p in _sweep([(0.045, 18.25), (2.0, 18.25), (1.3, RIM), (0.045, 20.4)], 20):
            yield i + 1, p * mult, 3.61 / 20
        lat = np.linspace(0, np.pi / 2, 6)
        for j, n in enumerate((18, 16, 14, 10, 6)):
            lo, hi = lat[j : j + 2]
            arc = np.array([lo, hi])
            rs = np.cos(arc) * (CUP - 0.1)
            rs[1] = max(rs[1], 0.01)
            xs = np.sin(arc) * DEPTH + 1.52
            for p in _sweep(list(zip(xs, rs, strict=True)), n):
                yield i + 2, p * mult, 0.76 * (np.sin(hi) - np.sin(lo)) / n
        yield i + 3, _pin(PIN_X, PIN_Y) * mult, 0.17
        yield (
            i + 4,
            _ribbon([PIN_X - 0.32, PIN_Y - 6.05], [PIN_X, PIN_Y + 1.7], -0.61, 4.22, 1.02) * mult,
            0.21,
        )
        wire = _rail(True)
        for p in _straight(wire):
            yield (
                i + 5,
                p * mult,
                1.69
                * (p[len(p) // 2 :, 1].mean() - p[: len(p) // 2, 1].mean())
                / (PIN_Y - 3.8 - END),
            )


@lru_cache
def squeeze_rig():
    """Mount the central rivet. Lightly preloaded spring closes the jaws."""
    free = recipe().asset(IDEALISK)
    parts = [replace(p, link=s[0]) for p, s in zip(free.parts[1:], surfaces(), strict=True)]
    for n, (member, shape, g) in enumerate(_pads()):
        ref = parts[member]
        points = place(shape) * 0.001
        lo, hi = points.min(0), points.max(0)
        parts.append(
            Part(
                f"pad_{n}",
                (lo + hi) / 2,
                hi - lo,
                ref.finish,
                ref.link,
                mass=g * 0.001,
                visible=False,
            )
        )
    sites = tuple(
        replace(s, actions=("squeeze",)) if "grasp" in s.actions else s for s in free.sites
    )
    return Asset(IDEALISK, parts, linkage(), behavior="infuser", sites=sites)


def metadata(factor):
    _, slide = _state(TRAVEL)
    info = {
        "shape": "Spring tongs with two woven wire baskets and a folded rim",
        "materials": ["stainless steel"],
        "basket": {
            "diameter_mm": round(RIM * 2 * factor, 2),
            "wire_mm": round(WIRE * factor, 3),
            "strands_per_half": 2 * (THREADS - 2),
            **(
                {
                    "travel_deg": round(float(np.rad2deg(TRAVEL))),
                    "heel_travel_mm": round(float(-slide), 3),
                }
                if factor == 1
                else {}
            ),
        },
    }
    if factor == 1:
        left, right = linkage()[:2]
        info["mechanism"] = {
            "joint": left.name,
            "paired_with": right.name,
            "travel_rad": left.travel,
            "axis": list(left.axis),
            "pivot_mm": [round(1000 * x, 3) for x in left.pivot],
            "fidelity": "L2",
            "spring_return": True,
        }
    return info


def contact_pivot(j):
    """Fixed-axis approximation for the arm contact boxes in native worlds.

    Rotate about the perpendicular bisector of the heel's travel. The
    approximating arc hits both endpoints. Pin transforms for visuals,
    action sites and MJCF instead retain the exact moving pivots.
    """
    pivot = np.array(j.pivot)
    frame, _ = rest()
    # p - R p = translation, where p is relative to the closed heel.
    shift = frame[:, 1] * _state(TRAVEL)[1] * 0.001
    return pivot + 0.5 * (shift + np.cross(j.axis, shift) / np.tan(j.travel * 0.5))


def follower_bounds(joint, corners):
    """The heel slides monotonically, with at most 4.9 degrees of arm rotation."""
    shift = rest()[0][:, 1] * _state(TRAVEL)[1] * 0.001
    radius = 0.0
    if joint.pivot is not None:
        length = np.linalg.norm(corners - joint.pivot, axis=1).max()
        radius = length * 2 * np.sin(_state(TRAVEL)[0] / 2)
    return shift, radius
