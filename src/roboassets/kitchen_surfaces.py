"""Part-local kitchen finishes. The original supports and link frames stay in metres."""

import re
from math import cos, pi, sin

import numpy as np

from . import refrigerators as cold
from .rack_mesh import _wire
from .surfaces import _barrel, _box, revolved
from .trim import _join, _pressed_front

COUNTERTOP = frozenset(
    (
        "espresso_machine",
        "slot_toaster",
        "electric_kettle",
        "rice_cooker",
        "stand_mixer",
        "waffle_iron",
        "sandwich_press",
    )
)


def shells(asset):
    from .library import load

    stock = load(asset.name)
    # A pinned earlier assembly can have a different group, dial or linkage.
    if {j.name for j in asset.joints} != {j.name for j in stock.joints}:
        return {}
    result = countertop(asset) if asset.name in COUNTERTOP else refrigerator(asset)
    # A customer finish takes precedence over the default material treatment.
    original = {p.name: p.finish for p in stock.parts}
    for p in asset.parts:
        if p.name in result and p.finish != original.get(p.name):
            result[p.name] = (*result[p.name][:3], p.finish)
    return result


def _at(mesh, offset):
    v, f, n = mesh
    return v + offset, f, n


def _block(size, center, edge=0.001):
    return _at(_box(tuple(size), min(edge, min(size) * 0.45), 3), center)


def _shelves(parts):
    return [p for p in parts if re.fullmatch(r"(?:shelf|freezer|freezer_shelf)(?:_\d+)?", p.name)]


def refrigerator(model):
    """Thin glass with molded runners, rear stops and protected front edges."""
    stock = model.name == "refrigerator"
    parts = {p.name: p for p in model.parts if p.visible}
    result = {}
    if model.name != "refrigerator_panel_ready":
        for p in parts.values():
            if p.name.endswith("_panel") and p.link != "fixed":
                result[p.name] = (
                    *_pressed_front(p.size, model.name == "refrigerator_retro"),
                    p.finish,
                )
    shelves = _shelves(parts.values())
    if not shelves or "back" not in parts:
        return result
    back = parts["back"]
    bw, bd, bh = back.size
    frame = [_box(back.size, back.bevel or 0.0006, 2)]
    for p in shelves:
        w, d, h = p.size
        k = h / 0.018 if stock or model.name == "refrigerator_column" else h / 0.014
        # Keep the top exactly at the contact plane. A second edge ring
        # catches grazing reflections without obscuring the food beneath.
        glass = [_block((w, d, 0.006 * k), (0, 0, h / 2 - 0.003 * k), 0.0018 * k)]
        for side in (-1, 1):
            glass.append(
                _block(
                    (w - 0.012 * k, 0.003 * k, 0.002 * k),
                    (0, side * (d / 2 - 0.004 * k), h / 2 - 0.007 * k),
                )
            )
        result[p.name] = (*_join(glass), cold.GLASS)
        x, y, z = np.subtract(p.center, back.center)
        # The molded rear fence and brackets belong to the liner, so their
        # material remains opaque and independent of the glass.
        frame.append(_block((w, 0.009 * k, 0.018 * k), (x, y + d / 2, z - 0.002 * k), 0.003 * k))
        for side in (-1, 1):
            sx = x + side * (w / 2 - 0.005 * k)
            frame.append(_block((0.012 * k, d, 0.019 * k), (sx, y, z - 0.003 * k), 0.003 * k))
            frame.append(
                _block(
                    (0.025 * k, d * 0.86, 0.009 * k),
                    (sx - side * 0.006 * k, y + 0.022 * k, z - 0.010 * k),
                    0.002 * k,
                )
            )
            for v in (-0.31, 0.31):
                frame.append(
                    _block(
                        (0.016 * k, 0.048 * k, 0.012 * k), (sx, y + d * v, z - 0.019 * k), 0.003 * k
                    )
                )
        if stock:
            frame.append(
                _block((w, 0.011 * k, 0.019 * k), (x, y - d / 2, z - 0.001 * k), 0.003 * k)
            )
        if w > 0.77 * k:
            frame.append(_block((0.014 * k, d, 0.014 * k), (x, y, z - 0.006 * k), 0.003 * k))
    if stock:
        for side in (-1, 1):
            for i in range(18):
                frame.append(
                    _block(
                        (0.012 * k, 0.005 * k, 0.025 * k),
                        (side * bw * 0.37, -bd / 2, bh * (i - 8.5) / 19),
                    )
                )
        frame.append(
            _block((0.19 * k, 0.016 * k, 0.094 * k), (0, -bd / 2, bh / 2 - 0.073 * k), 0.006 * k)
        )
        base = parts["base"]
        result["base"] = (*_box(base.size, 0.003 * k, 3), cold.LINER)
        plinth = parts["plinth"]
        w, d, h = plinth.size
        vents = [_box(plinth.size, 0.003 * k, 3)]
        for i in range(5):
            vents.append(_block((w * 0.94, 0.008 * k, 0.005 * k), (0, -d / 2, (i - 2) * 0.012 * k)))
        result["plinth"] = (*_join(vents), cold.TRIM)
    result["back"] = (*_join(frame), cold.LINER)
    for p in parts.values():
        if re.fullmatch(r"drawer_\d+_bottom", p.name):
            w, d, h = p.size
            ribs = [_box(p.size, 0.002 * k, 2)]
            for x in np.linspace(-w * 0.46, w * 0.46, 21):
                ribs.append(_block((0.009 * k, d * 0.94, 0.004 * k), (x, 0, -h / 2), 0.0018 * k))
            result[p.name] = (*_join(ribs), p.finish)
        if "_rack_" in p.name:
            w, d, h = p.size
            rails = [_box(p.size, 0.002 * k, 3)]
            for x in np.linspace(-w * 0.45, w * 0.45, 12):
                rails.append(_block((0.003 * k, d * 0.8, 0.003 * k), (x, 0, -h / 2)))
            result[p.name] = (*_join(rails), p.finish)
    return result


def _lathe(*profile):
    return revolved(tuple((r / 1000, z / 1000) for r, z in profile))


def _hoop(radius, thickness, height):
    r = radius
    t = thickness
    h = height
    return _lathe((r - t, h - t), (r + t, h - t), (r + t, h + t), (r - t, h + t), (r - t, h - t))


def _cylinder(radius, length, axis="z", edge=0.001):
    return _barrel((radius, length), axis, min(edge, radius * 0.42, length * 0.42), 3, 48)


def _round(size, edge):
    return _box(size, min(edge, 0.48 * min(size)), 5)


def _wand_grip(size):
    w, d, h = size
    yield _round(size, 0.004)
    for i in range(4):
        yield _at(_cylinder(w * 0.54, h * 0.045), (0, 0, (i - 1.5) * h * 0.125))


def _head(size):
    # Stainless cup deck with turned-up side rails and drainage slots.
    yield _round(size, 0.022)
    yield _block((0.199, 0.19, 0.004), (0, 0, 0.035), 0.0016)
    for side in (-1, 1):
        yield _wire((side * 0.1, -0.086, 0.035), (side * 0.1, 0.086, 0.035), 0.0038)
    for i in range(-9, 10):
        yield _block((0.003, 0.143, 0.002), (i * 0.009, 0, 0.037), 0.0008)


def _whisk(side):
    # Front and rear loops run down into the bowl. The original whisk
    # posts still carry the shaft's mass and contact envelope.
    for dy in (-0.028, 0.028):
        path = [
            (-side * 0.042, 0, 0.042),
            (-side * 0.008, dy, 0.01),
            (0, dy, -0.048),
            (-side * 0.004, dy * 0.8, -0.087),
            (-side * 0.02, dy * 0.5, -0.11),
            (-side * 0.042, 0, -0.118),
        ]
        for a, b in zip(path, path[1:], strict=False):
            yield _wire(a, b, 0.0019)


def _grill(waffle):
    # Recess the upper plate into the moving shell, clear of the lower grid.
    h = 0.017 if waffle else 0.0195
    w, d = (0.209, 0.203) if waffle else (0.257, 0.196)
    yield _block((w, d, 0.004), (0, 0, -h + 0.006))
    for i in range(-4, 5):
        yield _block((w - 0.004, 0.005, 0.005), (0, i * 0.021, -h + 0.0025))
        if waffle:
            yield _block((0.005, d - 0.004, 0.005), (i * 0.022, 0, -h + 0.0025))


def _toaster_slot():
    yield _round((0.203, 0.048, 0.003), 0.001)
    for sign in (-1, 1):
        for i in range(-7, 8):
            x = i * 0.013
            yield _wire((x, sign * 0.022, 0), (x, sign * 0.019, 0.042), 0.001)
        for z, depth in [(0.042, 0.019), (0.012, 0.021)]:
            yield _wire((-0.099, sign * depth, z), (0.099, sign * depth, z), 0.0014)


def countertop(asset):
    """Authored for the stock dimensions. Rescale in the part's own frame."""
    parts = {p.name: p for p in asset.parts if p.visible}
    k = next((j.travel / 0.004 for j in asset.joints if j.name == "control"), 1)
    result = {}

    def put(name, *meshes, finish=None):
        if name in parts:
            v, f, n = _join(meshes)
            result[name] = (v * k, f, n, finish or parts[name].finish)

    def size(name):
        return tuple(np.divide(parts[name].size, k))

    name = asset.name
    if "switch" not in parts:
        return {}
    put("switch", _round(size("switch"), 0.005))
    if name == "espresso_machine":
        put("head", *_head(size("head")), finish=cold.STEEL)
        put(
            "base",
            _round(size("base"), 0.016),
            _block((0.218, 0.147, 0.007), (0, -0.084, 0.016), 0.003),
            finish=cold.TRIM,
        )
        put("tower", _round(size("tower"), 0.016), finish=cold.STEEL)
        if "tank_grip" in parts:
            put(
                "tank",
                _block((0.124, 0.044, 0.006), (0, 0, -0.1245), 0.002),
                *(_block((0.005, 0.044, 0.249), (s * 0.0595, 0, 0.003), 0.002) for s in (-1, 1)),
                *(_block((0.114, 0.004, 0.249), (0, s * 0.020, 0.003)) for s in (-1, 1)),
                finish=cold.GLASS,
            )
            for key in ("tank_foot", "tank_socket", "tank_grip", "tank_post0", "tank_post1"):
                put(key, _round(size(key), 0.004), finish=cold.TRIM)
        else:
            put(
                "tank",
                _round(size("tank"), 0.009),
                _block((0.153, 0.046, 0.008), (0, 0, 0.124), 0.003),
                finish=cold.GLASS,
            )
        put(
            "group",
            _lathe(
                (0, -19),
                (39, -19),
                (40, -17),
                (40, -13),
                (37, -11),
                (37, 9),
                (40, 11),
                (40, 17),
                (38, 19),
                (0, 19),
            ),
            finish=cold.NICKEL,
        )
        put(
            "collar",
            _lathe((0, -8), (28, -8), (35, -6), (39, -2), (39, 6), (37, 8), (0, 8)),
            finish=cold.NICKEL,
        )
        put(
            "filter_handle",
            _cylinder(0.010, 0.137, "x", 0.004),
            _at(_cylinder(0.0115, 0.012, "x"), (-0.046, 0, 0)),
            finish=cold.SEAL,
        )
        put("nozzle", *_wand_grip(size("nozzle")), finish=cold.SEAL)
        for key in ("jet0", "jet1"):
            put(key, _lathe((4, -13.5), (6, -13.5), (7, -10), (7, 13.5), (4, 13.5), (4, -13.5)))
        for i in range(12):
            put(f"drain{i}", _round((0.011, 0.124, 0.006), 0.0028), finish=cold.STEEL)
    elif name == "slot_toaster":
        put("housing", _round(size("housing"), 0.027), finish=cold.TRIM)
        for i in range(2):
            put(f"slot{i}", *_toaster_slot(), finish=cold.SEAL)
            put(f"end{i}", _round(size(f"end{i}"), 0.011))
        put(
            "knob",
            _cylinder(0.013, 0.016, "y", 0.003),
            _block((0.0025, 0.002, 0.01), (0, -0.008, 0.006)),
            finish=cold.NICKEL,
        )
        put("tab", _round(size("tab"), 0.007))
        put(
            "bezel",
            _cylinder(0.016, 0.011, "y"),
            *[
                _at(_cylinder(0.001, 0.003, "y"), (0.015 * cos(a), -0.005, 0.015 * sin(a)))
                for a in np.linspace(-0.6, pi + 0.6, 7)
            ],
        )
    elif name == "electric_kettle":
        put(
            "body",
            _lathe(
                (0, -80.5),
                (72, -80.5),
                (80, -78),
                (83, -68),
                (83, 6),
                (82, 42),
                (80, 68),
                (79, 80.5),
                (76, 80.5),
                (76, 68),
                (78, 30),
                (79, -66),
                (74, -75),
                (0, -75),
            ),
            finish=cold.STEEL,
        )
        put("rim", _hoop(80, 3, 0))
        put(
            "cover",
            _lathe((0, -5), (78, -5), (81, -2), (81, 1), (78, 4), (61, 5), (0, 5)),
            finish=cold.SEAL,
        )
        put(
            "spout",
            _block((0.043, 0.046, 0.006), (0, 0, -0.013)),
            *[_block((0.043, 0.003, 0.032), (0, side * 0.021, 0)) for side in (-1, 1)],
        )
        put(
            "mesh",
            *[_wire((-0.015, y, 0), (0.015, y, 0), 0.0008) for y in np.linspace(-0.019, 0.019, 13)],
        )
        put("grip", _round(size("grip"), 0.012))
        for i in range(2):
            put(f"grip_mount{i}", _round(size(f"grip_mount{i}"), 0.011))
        put("window", _round(size("window"), 0.002), finish=cold.BLACK)
    elif name == "rice_cooker":
        put(
            "pot",
            _lathe(
                (0, -74.5),
                (98, -74.5),
                (114, -70),
                (124, -58),
                (126, -43),
                (126, 74.5),
                (116, 74.5),
                (115, -47),
                (106, -58),
                (0, -58),
            ),
            finish=cold.STEEL,
        )
        put("panel", _round(size("panel"), 0.022), finish=cold.SEAL)
        put(
            "bowl",
            _lathe(
                (0, -138),
                (86, -138),
                (104, -126),
                (108, -108),
                (112, 0),
                (110, 2),
                (106, 2),
                (105, -105),
                (102, -118),
                (86, -133),
                (0, -133),
            ),
        )
        put("band", _hoop(120, 8, 0))
        put(
            "cover",
            _lathe(
                (0, -16), (119, -16), (127, -12), (127, -2), (123, 6), (107, 14), (77, 16), (0, 16)
            ),
            _at(_cylinder(0.022, 0.006), (0, 0.053, 0.016)),
            finish=cold.SEAL,
        )
        for i in range(2):
            put(f"ear{i}", _round(size(f"ear{i}"), 0.012))
    elif name == "stand_mixer":
        put(
            "bowl",
            _lathe(
                (0, -56.5),
                (57, -56.5),
                (66, -51),
                (79, -40),
                (91, -18),
                (96, 11),
                (97, 56.5),
                (93, 56.5),
                (92, 11),
                (87, -17),
                (76, -36),
                (56, -51),
                (0, -51),
            ),
            finish=cold.NICKEL,
        )
        put("lip", _hoop(97, 3, 0), finish=cold.NICKEL)
        put("head", _round(size("head"), 0.039))
        put("column", _round(size("column"), 0.044))
        put("foot", _round(size("foot"), 0.029))
        put("stripe", _round(size("stripe"), 0.002), finish=cold.NICKEL)
        for key, sign in (("whisk_a", -1), ("whisk_b", 1)):
            put(key, *_whisk(sign))
        put(
            "drive",
            _cylinder(0.008, 0.118),
            _at(_cylinder(0.018, 0.021), (0, 0, 0.048)),
            finish=cold.NICKEL,
        )
    elif name in ("sandwich_press", "waffle_iron"):
        waffle = name == "waffle_iron"
        w, d, h = size("cover")
        put("cover", _block((w, d, h - 0.008), (0, 0, 0.004), 0.012), finish=cold.STEEL)
        # The stem is dark and shares the lid transform. Keep the upper
        # cooking face attached to it through the entire sweep.
        offset = np.subtract(parts["cover"].center, parts["stem"].center) / k
        put(
            "stem",
            _round(size("stem"), 0.005),
            *[_at(m, offset) for m in _grill(waffle)],
            finish=cold.SEAL,
        )
        if not waffle:
            for key in parts:
                if key.startswith("plate"):
                    put(key, _round(size(key), 0.0018), finish=cold.SEAL)
        put(
            "handle",
            _round(size("handle"), 0.007),
            *[_block((0.012, 0.022, 0.018), (x, 0, -0.014), 0.004) for x in (-w * 0.20, w * 0.20)],
        )
    return result
