"""UPPFYLLD transverse peeler 405.782.59. Local dimensions in mm from the heel."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from ..model import Asset, Joint, Part, Site
from .forms import _join, _strip, _turn
from .parts import Model
from .peeler import ANGLE, _wall, curved_pressing

UPPFYLLD = "ikea_40578259"
ROOT = np.array([0, 57, -7.1])
PITCH = ANGLE / 2
PIVOT = np.array([0, 107.95190471, -3.7])
EYE = 13.18
BORE = 5.83
LAND = 44.0
HALF = 11.32
EDGE = 2.2
LIP = 6.16
OPEN = 22.17
MASS = 30
GREEN = "uppfylld_green"
COATS = (GREEN, "pan_steel", "scoop_satin", "pan_steel")


def _outline():
    """Right half of the parting line, from heel to the inside of the yoke.
    Return position, outward normal and local radius of the molded edge.
    """
    rows = []

    def segment(end, radius, n, *controls):
        x, y, *_, r = rows[-1]
        a = np.array([(x, y), *controls, end])
        for t in np.linspace(0, 1, n + 1)[1:]:
            b = a
            while len(b) > 2:
                b = b[:-1] * (1 - t) + b[1:] * t
            x, y = b[0] * (1 - t) + b[1] * t
            dx, dy = b[1] - b[0]
            d = np.hypot(dx, dy)
            rows.append((x, y, dy / d, -dx / d, r + (radius - r) * t))

    for t in np.linspace(0, np.pi / 2, 29):
        x, y = np.sin(t), -np.cos(t)
        rows.append((13.22 * x, 13.22 * (1 + y), x, y, 4.64))
    segment((11.61, 36.6), 4.28, 18, (13.22, 17.6), (12.23, 31.64))
    segment((HALF, 44), 4.19, 8, (11.37, 38.52), (HALF, 40.5))
    segment((10.65, 51.4), 4.08, 8, (HALF, 46.3), (10.91, 48.3))
    segment((8.38, 79.2), 3.96, 18, (9.73, 61.38), (8.38, 76.85))
    segment((15.9, 87.29), 2.41, 18, (8.38, 83.65), (11.07, 86.67))
    segment((19.21, 87.75), 2.07, 4, (16.83, 87.41))
    segment((29.81, 99.6), 1.85, 21, (25.28, 88.45), (29.81, 93.58))
    segment((29.81, 105.9), 1.64, 6)
    segment((29.69, 110.87), 1.26, 6, (29.8, 107.7))
    segment((28.04, 112.49), 1.04, 10, (29.64, 111.85), (29.06, 112.49))
    segment((26.66, 112.49), 1.04, 1)
    segment((24.78, 110.69), 1.04, 10, (25.52, 112.49), (24.78, 111.8))
    segment((24.78, PIVOT[1] + 2.29), 1.04, 1)
    start = len(rows) - 1
    segment((24.78, PIVOT[1] - 2.29), 1.04, 12)
    segment((24.78, 101.52), 1.04, 5)
    segment((17.51, 94.1), 1.36, 20, (24.78, 97.53), (21.53, 94.1))
    segment((0, 94.1), 1.82, 8)
    return np.asarray(rows), start


def _flat(xy):
    """Triangulate the planar part of one face, including the half-eye."""

    def cross(p, q):
        return p[..., 0] * q[..., 1] - p[..., 1] * q[..., 0]

    ids = np.arange(len(xy))
    result = []
    while len(ids) > 3:
        p = xy[ids]
        a, b = np.roll(p, 1, axis=0), np.roll(p, -1, axis=0)
        score = cross(p - a, b - a) / (np.sum((a - b) ** 2, axis=-1) + 1e-14)
        for i in np.argsort(-score, kind="stable"):
            if score[i] < 1e-9:
                raise ValueError("self-intersecting face of UPPFYLLD")
            edge = np.array([a[i], p[i], b[i]])
            near = cross((np.roll(edge, -1, axis=0) - edge)[:, None], p - edge[:, None])
            if np.count_nonzero((near >= -1e-9).all(0)) == 3:
                result.append(ids[[(i - 1), i, (i + 1) % len(ids)]])
                ids = np.delete(ids, i)
                break
    return np.array([*result, ids])


def _wall_grid(layers, j, k):
    """Leave the cheek open for a blind spindle socket at the end of each arm."""
    cells = np.arange(layers.size // 3).reshape(layers.shape[:2])
    keep = np.ones(np.subtract(layers.shape[:2], 1), bool)
    keep[j : j + 12, k : k + 12] = False
    a, b = cells[:-1, :-1][keep], cells[:-1, 1:][keep]
    c, d = cells[1:, :-1][keep], cells[1:, 1:][keep]
    yield layers.reshape(-1, 3), np.stack([a, b, c, b, d, c], axis=-1).reshape(-1, 3)
    patch = layers[j : j + 13, k : k + 13]
    rim = np.vstack((patch[0, :-1], patch[:-1, -1], patch[-1, :0:-1], patch[:0:-1, 0]))
    offset = rim[:, 1:] - PIVOT[1:]
    unit = offset / np.linalg.norm(offset, axis=1)[:, None]
    bore = [rim]
    for x, r in [(24.78, 1.74), (24.88, 1.59), (25.06, 1.48), (28.22, 1.48), (28.36, 1.31)]:
        bore.append(np.column_stack((np.full(len(rim), x), PIVOT[1:] + unit * r)))
    v, f = _strip(bore)
    last = np.arange(len(v) - len(rim), len(v))
    yield (
        np.vstack((v, bore[-1].mean(0))),
        np.vstack((f, np.column_stack((last, np.roll(last, -1), np.full(len(last), len(v)))))),
    )


STAMP = 36.49
LABEL = (7.61, 3.05)


def _surround(outside, *holes):
    """Split the field above and below the lettering. Each loop runs CCW.
    Straight bridges connect neighboring glyphs at their horizontal extremes.
    """

    def halves(p):
        a = np.lexsort((p[:, 1], p[:, 0]))[0]
        b = np.lexsort((p[:, 1], -p[:, 0]))[0]
        p = np.roll(p, -a, axis=0)
        j = (b - a) % len(p)
        return p[: j + 1], np.vstack((p[j:], p[0]))

    low, high = halves(outside)
    cuts = [halves(h) for h in holes]
    for rows in ((low, *[q[::-1] for q, _ in cuts[::-1]]), (high, *[q[::-1] for _, q in cuts])):
        p = np.vstack(rows)
        yield p, _flat(p[:, :2])


def _stamp():
    """Shallow recessed marking in the mold. No overlaid image or text plane."""
    w, h = LABEL

    def loop(nodes, z):
        nodes = np.asarray(nodes)
        return np.column_stack((nodes, np.full(len(nodes), z)))

    def sloped(nodes):
        # Draft on the letter walls picks up the light at a grazing angle.
        tangent = np.roll(nodes, -1, axis=0) - nodes
        normal = tangent[:, [1, 0]] * [-1, 1] / np.linalg.norm(tangent, axis=1)[:, None]
        miter = normal + np.roll(normal, 1, axis=0)
        return nodes + 0.056 * miter / np.sum(miter * normal, axis=1)[:, None]

    box = np.array([[-w, 0], [-w, -h], [w, -h], [w, 0], [w, h], [-w, h]])
    border = [loop(box, 7.1), loop(box * [0.986, 0.968], 6.97)]
    yield _strip(border)
    t = np.arange(64) * np.pi / 32
    oval = np.column_stack((7.20 * np.cos(t), 2.54 * np.sin(t)))
    lip = [loop(oval, 6.97), loop(oval * [0.988, 0.964], 7.092)]
    yield from _surround(border[-1], lip[0])
    yield _strip(lip)
    glyphs = []
    for letter, (start, outline) in zip(
        "IKEA",
        [
            (-5.31, [(0, 0), (1.34, 0), (1.34, 2), (0, 2)]),
            (
                -3.45,
                [
                    (0, 0),
                    (1.16, 0),
                    (1.16, 0.8),
                    (1.97, 0),
                    (3.33, 0),
                    (2.13, 1.11),
                    (3.19, 2),
                    (1.92, 2),
                    (1.16, 1.27),
                    (1.16, 2),
                    (0, 2),
                ],
            ),
            (
                0.18,
                [
                    (0, 0),
                    (2.45, 0),
                    (2.45, 0.55),
                    (1.13, 0.55),
                    (1.13, 0.78),
                    (2.07, 0.78),
                    (2.07, 1.25),
                    (1.13, 1.25),
                    (1.13, 1.46),
                    (2.45, 1.46),
                    (2.45, 2),
                    (0, 2),
                ],
            ),
            (
                2.82,
                [
                    (0, 0),
                    (0.84, 0),
                    (0.97, 0.34),
                    (1.74, 0.34),
                    (1.89, 0),
                    (3.05, 0),
                    (2.21, 2),
                    (0.77, 2),
                ],
            ),
        ],
        strict=True,
    ):
        shape = np.asarray(outline) + [start, -1]
        face = loop(shape, 7.092)
        bottom = loop(sloped(shape), 6.952)
        glyphs.append(face)
        yield _strip([face, bottom])
        if letter != "A":
            yield bottom, _flat(bottom[:, :2])
        else:
            aperture = np.array([[4.01, -0.16], [4.36, -0.16], [4.19, 0.34]])
            inner = loop(aperture, 6.952)
            surface = loop(sloped(aperture), 7.092)
            yield from _surround(bottom, inner)
            yield _strip([inner, surface])
            yield surface, _flat(surface[:, :2])
    yield from _surround(lip[-1], *glyphs)


def _mold():
    rows, k = _outline()
    xy = rows[:, :2]
    normal = rows[:, 2:4]
    radius = rows[:, 4:5]
    height = -ROOT[2]

    def wall(z, d=0):
        z = np.broadcast_to(z, radius.shape)
        return np.column_stack((xy - normal * d, z))

    roll = [
        wall(height - radius * (1 - np.sin(t)), radius * (1 - np.cos(t)))
        for t in np.linspace(0, np.pi / 2, 13)
    ]
    # The inner walls are straight beside the journals. Taper their corner
    # radius from the end of the arm to the broader fillet at the handle.
    low = np.array(roll)[::-1] * [1, 1, -1]
    limits = low[-1, :, 2:]
    z = PIVOT[2] + np.linspace(-2.29, 2.29, 13)
    rows = [wall(np.maximum(t, limits + (i + 1) * (-1.32 - limits) / 14)) for i, t in enumerate(z)]
    seam = 0.032 * np.clip((abs(xy[:, 1:] - LAND) - 8) / 3, 0, 1)
    side = np.array([*low, *rows, wall(-0.084), wall(0, seam), wall(0.084), *roll])
    patches = list(_wall_grid(side, len(low), k))

    # The two halves meet at the center of the hanging eye. A small radius
    # softens the mouth on both sides.
    phase = np.linspace(np.pi / 2, -np.pi / 2, 41)
    unit = np.column_stack((np.cos(phase), np.sin(phase)))
    eye = [
        np.column_stack(
            (
                (BORE + 0.84 * (1 - np.cos(t))) * unit + [0, EYE],
                np.full(len(unit), height - 0.84 * (1 - np.sin(t))),
            )
        )
        for t in np.linspace(0, np.pi / 2, 8)
    ]
    hole = np.array([*(np.array(eye)[::-1] * [1, 1, -1]), *eye])
    v, f = _strip(hole)
    use = np.arange(len(f) // 2).reshape(len(hole) - 1, -1)
    patches.append((v, f[np.repeat((use % len(unit) != len(unit) - 1).ravel(), 2)]))
    face = np.vstack((roll[-1], eye[-1]))
    w, h = LABEL
    field = np.vstack(
        (
            roll[-1],
            [
                [0, STAMP + w, height],
                [h, STAMP + w, height],
                [h, STAMP - w, height],
                [0, STAMP - w, height],
            ],
            eye[-1],
        )
    )
    patches.extend([(field, _flat(field[:, :2])), (face * [1, 1, -1], _flat(face[:, :2])[:, ::-1])])
    v, f = _join(patches)
    badge = [(np.column_stack((p[:, 1], STAMP - p[:, 0], p[:, 2])), q) for p, q in _stamp()]
    v, f = _join(((v, f), (v * [-1, 1, 1], f[:, ::-1]), *badge))
    used, indices = np.unique(f, return_inverse=True)
    return v[used], indices.reshape(-1, 3)


def _pin(coarse):
    rings = _turn(
        [
            (23.49, 1.01),
            (23.58, 1.23),
            (24.34, 1.23),
            (24.4, 1.15),
            (27.89, 1.15),
            (28.03, 0.94),
        ],
        16 if coarse else 48,
    )
    return rings[..., [1, 0, 2]] * [1, -1, 1] + PIVOT


def at_rest(points):
    c, s = np.cos(PITCH), np.sin(PITCH)
    return np.asarray(points) @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + PIVOT


def _blade(coarse):
    return curved_pressing(
        coarse,
        opening=OPEN,
        shoulder=22.95,
        half_width=LIP,
        at_rest=at_rest,
        pivot=PIVOT,
        normal=np.array([0, np.cos(PITCH), np.sin(PITCH)]),
        edge=EDGE,
    )


@lru_cache
def _mesh(i):
    if i == 0:
        v, f = _mold()
    elif i == 2:
        v, f = _wall(_blade(False))
    else:
        v, f = _strip(_pin(False), ends=True)
        if i == 1:
            v = v * [-1, 1, 1]
            f = f[:, ::-1]
    return v - ROOT, f


class Peeler(Model):
    def __init__(self):
        super().__init__()
        self.mass = MASS
        for i, mat in enumerate(COATS):
            self.sculpt(mat, _mesh, i)
        self.grasp(0)

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        sites = []
        for i, key, action, p in (
            (0, "left_side", "grasp", [-HALF, LAND, 0]),
            (0, "right_side", "grasp", [HALF, LAND, 0]),
            (2, "edge", "peel", at_rest([0, EDGE, -2.63])),
        ):
            part = a.parts[i + 1]
            pos = (p - ROOT) * 0.001
            sites.append(
                Site(key, part.name, (action,), np.clip((pos - part.center) / part.half, -1, 1))
            )
        return replace(a, sites=tuple(sites))


@lru_cache
def recipe():
    return Peeler()


def _between(rows):
    for a, b in zip(rows[:-1], rows[1:], strict=True):
        yield np.vstack((a, b))


def _round(y, w, h, r):
    r = min(r, w - 0.01, h - 0.01)
    t = np.linspace(0, np.pi / 2, 5)
    right = np.column_stack((w - r * (1 - np.cos(t)), np.full_like(t, y), h - r * (1 - np.sin(t))))
    side = np.vstack((right[::-1] * [1, 1, -1], right))
    return np.vstack((side, side[::-1] * [-1, 1, 1]))


def _handle_blocks():
    # Take horizontal sections through the heel and neck. Split each wall
    # around the hanging hole, keeping the centerline open through both faces.
    line, _ = _outline()
    line = line[: np.argmax(line[:, 0]) + 1]

    def section(y):
        w, r = (np.interp(y, line[:, 1], v) for v in line[:, (0, 4)].T)
        if y < 13.22:
            w = np.sqrt(13.22**2 - (13.22 - y) ** 2)
        return _round(y, w, 7.1, r)

    heel = [0.05, 0.46, 1.08, 1.87, 2.98, 4.04, 5.6, EYE - BORE]
    yield from _between([section(y) for y in heel])
    right = []
    for t in np.linspace(-np.pi / 2, np.pi / 2, 17):
        y = EYE + BORE * np.sin(t)
        x = BORE * np.cos(t)
        cap = section(y)[:10]
        right.append(np.vstack(([x, y, -7.1], cap, [x, y, 7.1])))
    for block in _between(right):
        yield block
        yield block * [-1, 1, 1]
    yield from _between(
        [
            section(y)
            for y in [
                EYE + BORE,
                24,
                31,
                35,
                36.6,
                39.2,
                42,
                44,
                46,
                49,
                51.4,
                55,
                66,
                75,
                79.2,
                81,
                82.7,
                84.2,
                85.4,
                86.45,
                87.25,
            ]
        ]
    )


def _beam(x0, y0, x1, y1, r):
    # One rounded section of the curved neck, from outside edge to inside.
    w = np.hypot(x1 - x0, y1 - y0)
    ring = _round(0, w / 2, 7.1, r)
    t = ring[:, 0] / w + 0.5
    return np.column_stack((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ring[:, 2]))


def _box(x, y, z):
    return np.array(
        [[a, b, c] for a in x for b, c in ((y[0], z[0]), (y[1], z[0]), (y[1], z[1]), (y[0], z[1]))]
    )


def _cheek():
    line, _ = _outline()
    bridge = [_beam(0, 87.25, 0, 94.1, 1.32), _beam(12, 87.25, 12, 94.1, 1.32)]
    start = np.flatnonzero(line[:, 0] == 19.21)[0]
    stop = np.flatnonzero(line[:, 0] == 17.51)[0]
    for t in range(0, 21, 2):
        p = line[start + round(1.05 * t)]
        q = line[stop - t]
        bridge.append(_beam(*p[:2], *q[:2], 1.51))

    def arm(y):
        return _beam(29.81, y, 24.78, y, 1.21)

    a, b = PIVOT[1] - 2.29, PIVOT[1] + 2.29
    c, d = PIVOT[2] - 2.29, PIVOT[2] + 2.29
    bridge.extend([arm(102), arm(a)])
    yield from _between(bridge)
    # Solid back of the socket and annular walls around each pin.
    yield _box((28.36, 29.67), (a, b), (c, d))
    for lo, hi in ((-7.1, c), (d, 7.1)):
        yield _box((24.98, 29.51), (a, b), (lo, hi))
    shell = []
    for t in np.linspace(0, 2 * np.pi, 25):
        u = np.array([np.cos(t), np.sin(t)])
        shell.append([PIVOT[1:] + u * v for v in (1.48, 2.29 / np.max(abs(u)))])
    for first, second in zip(shell[:-1], shell[1:], strict=True):
        yield np.array([[x, y, z] for x in (24.78, 28.36) for y, z in (*first, *second[::-1])])
    yield from _between(
        [
            arm(b),
            arm(110.7),
            _beam(29.26, 111.91, 25.29, 111.91, 0.91),
            _beam(28.12, 112.46, 26.6, 112.46, 0.7),
        ]
    )


def blocks():
    """Free-tool contacts retain both bores, both openings and both blade lips."""
    for b in _handle_blocks():
        yield b - ROOT, 0
    for b in _cheek():
        yield b - ROOT, 0
        yield b * [-1, 1, 1] - ROOT, 0
    for b in _between(_pin(True)):
        yield b * [-1, 1, 1] - ROOT, 1
        yield b - ROOT, 3
    for tile in _blade(True):
        for t in ([0, 1, 2], [0, 2, 3]):
            yield tile[t].transpose(1, 0, 2).reshape(-1, 3) - ROOT, 2


def swivel_rig():
    """Clamp the molded handle while the blade turns on both pins."""
    free = recipe().asset(UPPFYLLD)
    parts = [replace(p, link="swivel" if i else "fixed") for i, p in enumerate(free.parts[1:])]

    def pad(key, index, point, size, grams=0.0):
        p = parts[index]
        parts.append(
            Part(
                key,
                (point - ROOT) * 0.001,
                np.array(size) * 0.001,
                p.finish,
                p.link,
                mass=grams * 0.001,
                friction=p.friction,
                visible=False,
            )
        )

    pad("heel", 0, [0, 3.92, 0], [14.5, 6.35, 11.5])
    pad("grip", 0, [0, 39.4, 0], [2 * HALF, 37.84, 14.2])
    pad("neck", 0, [0, 74, 0], [16.74, 28, 14])
    pad("bridge", 0, [0, 90.92, 0], [40.2, 6.29, 14])
    for s, label in ((-1, "left"), (1, "right")):
        pad(f"eye_{label}", 0, [s * 9.24, EYE, 0], [6.44, 13.2, 13.16])
        pad(f"arm_{label}", 0, [s * 22.83, 93.79, 0], [6.31, 7.04, 13.4])
        pad(f"joint_{label}", 0, [s * 27.21, 101.1, 0], [4.75, 8.27, 13.88])
        pad(f"cap_{label}", 0, [s * 29.04, 108, 0], [1.22, 8.64, 12.16])
        pad(f"pin_{label}", 1, PIVOT + [s * 25.66, 0, 0], [4.42, 2.3, 2.3], 0.15)
        pad(f"web_{label}", 2, at_rest([s * 23.06, 0, -0.9]), [1.7, 10.5, 0.6], 0.11)
        pad(f"edge_{label}", 2, at_rest([0, s * 2.66, -2.32]), [43.6, 0.92, 0.51], 0.21)
        pad(f"flank_{label}", 2, at_rest([0, s * 3.92, -1.57]), [43.6, 1.61, 0.60], 0.31)
        pad(f"wing_{label}", 2, at_rest([0, s * 5.43, -0.49]), [43.6, 1.45, 0.58], 0.30)
    j = Joint(
        "swivel",
        (-1, 0, 0),
        float(ANGLE),
        tuple((at_rest([0, 5.43, -0.49]) - ROOT) * 0.001),
        tuple((PIVOT - ROOT) * 0.001),
        damping=0.000012,
        resistance=0.000001,
    )
    return Asset(UPPFYLLD, parts, [j], behavior="swivel", sites=free.sites)


def metadata(factor):
    def size(x):
        return round(float(x) * factor, 3)

    result = {
        "shape": "Molded Y peeler with a tapered grip, through eye and transverse steel blade",
        "materials": ["polypropylene", "stainless steel"],
        "eye_mm": size(2 * BORE),
        "blade": {
            "width_mm": size(2 * LIP),
            "slot_mm": [size(2 * EDGE), size(2 * OPEN)],
            "center_mm": [size(x) for x in at_rest([0, EDGE, -2.63]) - ROOT],
            "pull_axis": [0, -1, 0],
        },
    }
    if factor == 1:
        j = swivel_rig().joints[0]
        result["mechanism"] = {
            "joint": j.name,
            "fidelity": "L2",
            "axis": list(j.axis),
            "pivot_mm": [size(1000 * x) for x in j.pivot],
            "travel_rad": j.travel,
            "spring_return": False,
        }
    return result
