"""Surface details for oven parts, rack slides and the deck-mounted faucet."""

from math import cos, pi, sin

import numpy as np

from .kitchen_surfaces import _at, _block, _cylinder, _hoop, _lathe
from .rack_mesh import _wire
from .surfaces import _box
from .trim import _join


def _rim(size, opening, offset):
    w, d, h = size
    width, height = opening
    for side in (-1, 1):
        yield _block(((w - width) / 2, d, h), (side * (w + width) / 4, 0, 0), 0.003)
        length = (h - height) / 2 - side * offset
        yield _block((width, d, length), (0, 0, side * (h - length) / 2), 0.002)


def _shelf(size):
    w, d, h = size
    r = h / 2
    x, y = w / 2 - r, d / 2 - r
    for side in (-1, 1):
        yield _wire((-x, side * y, 0), (x, side * y, 0), r)
        yield _wire((side * x, -y, 0), (side * x, y, 0), r)
        yield _wire((-x, side * y * 0.5, -r / 2), (x, side * y * 0.5, -r / 2), r / 2)
    for u in np.linspace(-0.93 * x, 0.93 * x, 23):
        yield _wire((u, -y, r * 0.60), (u, y, r * 0.60), r * 0.4)
    for u in (-x, 0, x):
        yield _wire((u, y, 0), (u, y, 4 * r), r / 2)
    yield _wire((-x, y, 4 * r), (x, y, 4 * r), r / 2)


def _selector(size, scale):
    w, d, h = size
    yield _cylinder(w / 2, d * 0.65, "y", scale * 0.002)
    yield _block((w * 0.3, d * 0.65, h * 0.96), (0, -d * 0.22, 0), 0.005 * scale)
    yield _at(_cylinder(w * 0.54, d * 0.2, "y"), (0, d * 0.36, 0))


def oven(asset):
    parts = {p.name: p for p in asset.parts}
    if "temperature_knob" not in parts:
        return {}
    result = {}

    def put(p, meshes):
        result[p.name] = (*_join(meshes), p.finish)

    k = parts["cooktop"].size[1] / 0.60
    screen = parts["screen"]
    opening = screen.size
    for name in ("panel", "inner", "window", "lining"):
        p = parts[name]
        # The collision panel spans the window. Only the glass crosses it visually.
        if opening[1] > opening[2]:
            # A RoboScenario rack trial can freeze the door at 90 degrees.
            w, h, d = p.size
            meshes = _rim(
                (w, d, h), (opening[0] * 0.98, opening[1] * 0.98), p.center[1] - screen.center[1]
            )
            rotation = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
            put(p, ((v @ rotation.T, f, n @ rotation.T) for v, f, n in meshes))
        else:
            put(
                p,
                _rim(
                    p.size, (opening[0] * 0.98, opening[2] * 0.98), screen.center[2] - p.center[2]
                ),
            )
    for p in parts.values():
        if p.name.startswith("tray_"):
            put(p, _shelf(p.size))
        elif p.name.startswith("dial_") or p.name.endswith("_knob"):
            put(p, _selector(p.size, k))
        elif p.name == "pull":
            w, d, h = p.size
            put(p, [_cylinder(h / 2, w, "x", 0.003 * k)])
        elif p.name == "back":
            w, d, h = p.size
            meshes = [_box(p.size, 0.001 * k, 2)]
            for side in (-1, 1):
                for i in range(5):
                    meshes.append(
                        _block(
                            (w * 0.297, 0.009 * k, 0.011 * k),
                            (side * w * 0.255, -d / 2, (i - 2) * 0.021 * k),
                            0.004 * k,
                        )
                    )
            for r in [0.080, 0.092, 0.105]:
                points = [
                    (r * k * cos(a), -d / 2, r * k * sin(a)) for a in np.linspace(0, 2 * pi, 41)
                ]
                meshes.extend(
                    _wire(a, b, 0.003 * k) for a, b in zip(points, points[1:], strict=False)
                )
            put(p, meshes)
        elif p.name == "vent":
            w, d, h = p.size
            put(
                p,
                [_block((w / 14, d, h), ((i - 5.5) * w / 12, 0, 0), 0.002 * k) for i in range(12)],
            )
    return result


def _arc():
    # Half torus with tangents vertical at the stem and aerator.
    angles = np.linspace(0, pi, 49)
    vertices = []
    normals = []
    faces = []
    for i, a in enumerate(angles):
        for j in range(24):
            b = 2 * pi * j / 24
            normal = np.array((sin(b), cos(b) * cos(a), cos(b) * sin(a)))
            vertices.append(np.array((0, 0.108 * cos(a), 0.108 * sin(a))) + 0.013 * normal)
            normals.append(normal)
            if i:
                x = (i - 1) * 24 + j
                y = (i - 1) * 24 + (j + 1) % 24
                faces.extend([(x, x + 24, y), (y, x + 24, y + 24)])
    return np.array(vertices), np.array(faces, dtype=np.int32), np.array(normals)


def sink(asset):
    parts = {p.name: p for p in asset.parts}
    if "strainer" not in parts and asset.name != "sink_spout":
        return {}
    result = {}
    k = parts["stem"].size[1] / 0.226 if "stem" in parts else parts["basin"].size[2] / 0.0224

    def put(name, *mesh):
        if name in parts:
            v, f, n = _join(mesh)
            result[name] = (v * k, f, n, parts[name].finish)

    put("neck", _at(_arc(), (0, 0.001, -0.105)))
    put(
        "stem",
        _lathe(
            (0, -113), (21, -113), (21, -87), (17, -83), (17, -79), (13, -75), (13, 20), (0, 20)
        ),
    )
    put(
        "nozzle",
        _lathe(
            (0, -67),
            (13, -67),
            (13, -37),
            (15, -33),
            (19, -31),
            (19, -26),
            (21, -24),
            (21, -23),
            (0, -23),
        ),
    )
    put("mount", _lathe((0, -16), (37, -16), (37, -12), (29, -8), (25, 13), (22, 16), (0, 16)))
    for i in range(2):
        put(
            f"tap_{i}",
            _lathe((0, -32), (26, -32), (26, -28), (22, -24), (18, 3), (13, 14), (13, 32), (0, 32)),
        )
        put(f"hub_{i}", _lathe((0, -18), (16, -18), (17, -14), (17, 8), (14, 15), (8, 18), (0, 18)))
        put(
            f"lever_{i}",
            _cylinder(0.007, 0.057, "x", 0.003),
            _at(_cylinder(0.009, 0.023, "x", 0.006), ((1 if i else -1) * 0.017, 0, 0)),
        )
    put(
        "strainer",
        _hoop(27, 2, 0),
        _hoop(15, 1, 0),
        _cylinder(0.007, 0.002),
        *[
            _wire((0, 0, 0), (0.027 * cos(a), 0.027 * sin(a), 0), 0.001)
            for a in np.linspace(0, 2 * pi, 16, endpoint=False)
        ],
    )
    return result
