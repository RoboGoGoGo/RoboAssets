"""Part-local visual shells. Keep the authored collision proxies and joint frames."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from . import construction as c
from . import fleet, suites
from .glassware import PICARDIE, fluted, fluted_mesh
from .model import Finish
from .surfaces import _barrel, _box, loft

CARS = frozenset(
    name
    for group in fleet.GROUPS
    for name, spec in group.items.items()
    if spec.family == "passenger_vehicles"
)
UPHOLSTERY = frozenset(
    name for group in suites.GROUPS for name in group.items if name != "neck_roll"
) | {
    "chair",
    "sectional_sofa",
    "reading_armchair",
    "ottoman",
    "daybed",
    "reading_nook",
    "double_bed",
    "bunk_bed",
    "crib",
    "piano_stool",
    "vanity_stool",
    "reading_chair",
    "wingback_queen",
    "tufted_queen",
    "hotel_king",
}
GLASS = Finish((31, 46, 57), 0.14, 0.46)
TRIM = Finish((26, 29, 34), 0.34, 0.18)


def _axis(mesh, order):
    vertices, faces, normals = mesh
    return vertices[:, order], faces, normals[:, order]


def _join(meshes):
    vertices, faces, normals = [], [], []
    offset = 0
    for v, f, n in meshes:
        vertices.append(v)
        faces.append(f + offset)
        normals.append(n)
        offset += len(v)
    return np.vstack(vertices), np.vstack(faces), np.vstack(normals)


@lru_cache(maxsize=32)
def _alloy(radius, thickness):
    """Short annular lip and six radial spokes in one indexed wheel mesh."""
    count = 32
    angle = np.arange(count) * (2 * np.pi / count)
    radial = np.column_stack((np.cos(angle), np.zeros(count), np.sin(angle)))
    i = np.arange(count)
    j = (i + 1) % count
    half = thickness / 2
    rings = []
    path = [(0.86, -half), (0.86, half), (1, half), (1, -half), (0.86, -half)]
    for (r, y), (s, z) in zip(path[:-1], path[1:], strict=True):
        a = radial * (radius * r) + (0, y, 0)
        b = radial * (radius * s) + (0, z, 0)
        n = radial * np.sign(y - z) + (0, np.sign(s - r), 0)
        faces = np.vstack((np.c_[i, j, i + count], np.c_[j, j + count, i + count]))
        rings.append((np.vstack((a, b)), faces, np.vstack((n, n))))
    v, f, n = _box((radius * 0.67, thickness, radius * 0.18), thickness * 0.19, 1)
    rings.append(_barrel((radius * 0.43, thickness), "y", 0.003, 1, 20))
    for t in np.arange(6) * np.pi / 3:
        x, z = np.cos(t), np.sin(t)
        rotation = np.array(((x, 0, z), (0, 1, 0), (-z, 0, x)))
        rings.append(((v + (radius * 0.55, 0, 0)) @ rotation, f, n @ rotation))
    return _join(rings)


def _body(panel, frame, wheels, car):
    """Sweep a rounded sill and shoulder along X, clearing the wheel wells."""
    length, width, height = panel.size
    start = panel.center[0] - length / 2
    end = start + length
    low = frame.center[2] - frame.size[2] / 2
    high = panel.center[2] + height / 2
    stations = {start: low + 0.08, start + 0.12: low, end - 0.12: low, end: low + 0.08}
    for tire in wheels:
        x = tire.center[0]
        if not start < x < end:
            continue
        r = tire.size[0] / 2
        for sign in (-1, 1):
            stations[x + sign * r * 1.22] = low
        for a in np.linspace(0, np.pi, 13):
            stations[x + 1.13 * r * np.cos(a)] = r + 1.13 * r * np.sin(a)
    # Keep the deck level underneath pickup beds, spare wheels and spoilers.
    stations[end - 0.175] = low
    sections = []
    for x, z in sorted(stations.items()):
        edge = min(end - x, x - start)
        taper = max(0, 1 - edge / 0.26) ** 2
        top = high - (
            0.069 * max(0, 1 - (x - start) / 0.86) ** 2 + 0.023 * max(0, 1 - edge / 0.12) ** 2
            if car
            else 0.016 * taper
        )
        sections.append(
            (
                x,
                width - 0.14 * max(0, 1 - edge / 0.14) ** 2,
                top - z,
                min(0.095, (top - z) * 0.28),
                0,
                (z + top) / 2,
            )
        )
    v, f, n = _axis(loft(tuple(sections), 2), (2, 0, 1))
    # Roll the hood down at its outer edges and tuck the sill beneath the doors.
    v[:, 1] *= 1 - 0.055 * np.maximum(0, 1 - (v[:, 2] - low) / 0.09) ** 2
    return v - panel.center, f, n


def _cabin(name, roof, pillars, panes, mirrors, paint):
    """Apply one shared taper to glazing, pillars and roof, including their edges."""
    car = name in CARS
    length, width, _ = roof.size
    x, _, z = roof.center
    height = pillars[0].size[2]
    base = z - 0.035 - height
    rake = 0.53 if car else 0.19
    rear = 0.12 if car else 0.035
    if name in ("family_sedan", "airport_taxi", "sport_coupe"):
        rear = 0.46
    inset = 0.16 if car else 0.055

    def section(t):
        front = x - length / 2 + rake * t - (0.24 if car else 0)
        back = x + length / 2 - rear * t
        return front, back, width - 2 * inset * t

    front, back, d = section(1)
    cap = tuple(
        (dz, back - front - pad, d - pad, r, (front + back) / 2 - x, 0)
        for dz, pad, r in (
            (-0.035, -0.035, 0.077),
            (-0.012, 0, 0.105),
            (0.021, 0.09, 0.15),
            (0.035, 0.29, 0.19),
        )
    )
    result = {roof.name: (*loft(cap, 3), paint)}
    for p in (*pillars, *panes):
        glass = p in panes
        screen = p.size[0] == 0.022
        rows = []
        for sign in (-1, 1):
            level = p.center[2] + sign * p.size[2] / 2
            lo, hi, d = section((level - base) / height)
            scale = (hi - lo) / length
            cx = (lo + hi) / 2 + (p.center[0] - x) * scale
            if screen:
                cx = lo - 0.008 if p.center[0] < x else hi + 0.008
            rows.append(
                (
                    level - p.center[2],
                    0.022 if screen else p.size[0] * scale,
                    d - (0.115 if screen else 0.026 if glass else 0),
                    0.009 if glass else 0.019,
                    cx - p.center[0],
                    0,
                )
            )
        finish = GLASS if glass else paint if p in (pillars[0], pillars[-1]) else TRIM
        result[p.name] = (*loft(tuple(rows), 2), finish)
    for p in mirrors:
        # Span the narrowing A-pillar with the inner end of the housing.
        delta = 2 * inset * (p.center[2] - base) / height
        v, f, n = _box((0.202, 0.11 + delta, 0.115), 0.044, 2)
        shift = (
            section((p.center[2] - base) / height)[0] + 0.094 - p.center[0],
            -np.sign(p.center[1]) * (0.02 + delta) / 2,
            0,
        )
        result[p.name] = (v + shift, f, n, TRIM)
    return result


def _bumper(part, panel, pillars, car):
    """One material and draw for bumper, intake, door reveals and sill trim."""
    x, _, z = part.center
    front = x < panel.center[0]
    width = part.size[1]
    meshes = []

    def add(size, center, r):
        v, f, n = _box(size, r, 1)
        meshes.append((v + center - part.center, f, n))

    add((0.09, width - 0.066, 0.121), (x, 0, z), 0.039)
    if front:
        add((0.043, width * 0.49, 0.188), (x + 0.033, 0, z + 0.165), 0.02)
        add((0.066, width * 0.68, 0.116), (x + 0.017, 0, z - 0.171), 0.031)
        if car:
            high = panel.center[2] + panel.size[2] / 2
            low = high - panel.size[2] - 0.21
            for p in pillars[1:-1]:
                # Center pillars fall between the axles on two-door-pair cabins.
                if len(pillars) == 3:
                    for side in (-1, 1):
                        add(
                            (0.009, 0.026, high - low - 0.074),
                            (
                                p.center[0] - 0.12,
                                side * (width / 2 - 0.008),
                                (high + low - 0.074) / 2,
                            ),
                            0.003,
                        )
    return _join(meshes)


@lru_cache(maxsize=24)
def _road(name, parts):
    wheels = [p for p in parts if p.round_axis == "y"]
    frame = parts[0]
    panel = parts[len(wheels) + 1]
    paint = replace(panel.finish, roughness=0.24, metal=0.26)
    roof = next(p for p in parts if p.name == "roof")
    cab = parts[parts.index(roof) + 1 :]
    pillars = [p for p in cab if p.size[:2] == (0.088, roof.size[1])]
    panes = [p for p in cab if p.finish == c.glass.finish]
    mirrors = [p for p in cab if p.size == (0.174, 0.09, 0.125)]
    result = _cabin(name, roof, pillars, panes, mirrors, paint)
    result[panel.name] = (*_body(panel, frame, wheels[::6], name in CARS), paint)
    for tire, rim, hub in zip(wheels[::3], wheels[1::3], wheels[2::3], strict=True):
        result[tire.name] = (
            *_barrel((tire.size[0] / 2, tire.size[1]), "y", 0.031, 2, 32),
            Finish((27, 29, 31), 0.71),
        )
        result[rim.name] = (
            *_alloy(rim.size[0] / 2, rim.size[1]),
            Finish((198, 202, 209), 0.28, 0.74),
        )
        result[hub.name] = (*_barrel((hub.size[0] / 2, hub.size[1]), "y", 0.005, 1, 24), TRIM)
    for p in parts:
        if p.name in result or p.round_axis:
            continue
        w, d, h = p.size
        if (w, h) == (0.09, 0.118):
            result[p.name] = (*_bumper(p, panel, pillars, name in CARS), TRIM)
        elif (w, h) == (0.06, 0.095):
            result[p.name] = (
                *_box(p.size, 0.025, 2),
                replace(p.finish, roughness=0.14, metal=0.23),
            )
        elif (w, h) == (0.03, 0.215):
            # The bus route display follows the windshield rake.
            v, f, n = _box(p.size, 0.013, 1)
            pitch = 0.19 / pillars[0].size[2]
            v = v.copy()
            n = n.copy()
            v[:, 0] += (
                pitch * (v[:, 2] + p.center[2] - pillars[0].center[2] + pillars[0].size[2] / 2)
                + 0.01
            )
            n[:, 2] -= pitch * n[:, 0]
            n /= np.linalg.norm(n, axis=1)[:, None]
            result[p.name] = (v, f, n, TRIM)
        elif (d, h) == (0.036, 0.045):
            v, f, n = _box((w, 0.105, h), 0.018, 1)
            result[p.name] = (v + (0, -np.sign(p.center[1]) * 0.0345, 0), f, n, TRIM)
        elif p is frame:
            # Keep the undertray inside the shell to avoid coplanar end faces.
            rear = 0.13 if w > panel.size[0] else 0
            v, f, n = _box((w - 0.26 + rear, d, h), 0.05, 1)
            result[p.name] = (v + (rear / 2, 0, 0), f, n, TRIM)
        elif (d, h) == (0.075, 0.052):
            v, f, n = _box((w - 0.55, d, 0.066), 0.022, 1)
            result[p.name] = (v + (0.085, -np.sign(p.center[1]) * 0.117, -0.007), f, n, TRIM)
        elif (w, h) == (0.035, 0.024) or h == 0.038:
            result[p.name] = (*_box(p.size, min(0.05, min(p.size) * 0.4), 1), p.finish)
        elif p.finish == panel.finish and p.center[2] > roof.center[2] - 0.1:
            result[p.name] = (*_box(p.size, min(0.05, min(p.size) * 0.3), 2), paint)
    return result


@lru_cache(maxsize=64)
def _cushion(size):
    # Crown the two faces and pinch in below the welt. Turn the section for backs.
    upright = size[1] < 0.9 * min(size[0], size[2])
    w, d, h = (size[2], size[0], size[1]) if upright else size
    r = min(w * 0.21, d * 0.21, h * 0.35)
    rows = (
        (-0.5, 0.26),
        (-0.43, 0.09),
        (-0.29, 0),
        (0.15, 0),
        (0.27, 0.08),
        (0.30, 0.21),
        (0.33, 0.07),
        (0.37, 0.09),
        (0.46, 0.57),
        (0.5, 1.17),
    )
    mesh = loft(tuple((z * h, w - 2 * r * k, d - 2 * r * k, r, 0, 0) for z, k in rows), 2)
    return _axis(mesh, (1, 2, 0)) if upright else mesh


@lru_cache(maxsize=48)
def _pressed_front(size, retro):
    """Rounded sheet-metal returns with a gentle crown across the door."""
    w, d, h = size
    # Form a rounded blank, flatten the return and transform normals by
    # the inverse transpose so reflected light rolls over the shoulder.
    radius = 0.039 if retro else 0.012
    v, faces, n = _box((w, 2 * radius + 0.004, h), radius, 5, subdivisions=12)
    scale = np.array([1.0, d / (2 * radius + 0.004), 1.0])
    v = v * scale
    n = n / scale
    x = v[:, 0] / (w / 2)
    front = (d / 2 - v[:, 1]) / d
    sag = 0.007 if retro else 0.0028
    v[:, 1] += sag * x**2 * front
    n[:, 1] /= 1 - sag * x**2 / d
    n[:, 0] -= n[:, 1] * 4 * sag * x * front / w
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return v, faces, n


def shells(asset):
    from . import flatware

    if asset.name in flatware.PRESSED:
        return flatware.shells(asset)
    if asset.name in PICARDIE:
        return {
            p.name: (*fluted_mesh(p.profile), p.finish)
            for p in asset.parts
            if p.visible and fluted(p)
        }
    if asset.name in ("oven", "sink", "sink_spout"):
        from . import range_mesh

        return range_mesh.oven(asset) if asset.name == "oven" else range_mesh.sink(asset)
    if asset.name == "dishwasher":
        from .rack_mesh import baskets

        return baskets(asset)

    from .cooking import LIDS
    from .vehicles import ROAD_IDS
    from .workbench import INDEX

    source = asset.name.removesuffix("_lid")
    if source in LIDS and (
        source != asset.name or not any(p.name == LIDS[source].knob for p in asset.parts)
    ):
        from .collection import recipe
        from .collection.visual import surface_arrays
        from .surfaces import ellipsoid

        shapes = recipe(source).shapes
        result = {}
        for part in asset.parts:
            if not part.visible or part.name.startswith("box_"):
                continue
            shape = shapes[int(part.name.rsplit("_", 1)[1])]
            mesh = ellipsoid(part.size) if shape.kind == "oval" else surface_arrays(shape)
            result[part.name] = (*mesh, part.finish)
        return result
    design = INDEX.get(asset.name)
    if design and design.shells:
        return design.shells(asset)
    from . import kitchen_surfaces, refrigerators

    if (
        asset.name in kitchen_surfaces.COUNTERTOP
        or asset.name == "refrigerator"
        or asset.name in refrigerators.DESIGNS
    ):
        return kitchen_surfaces.shells(asset)
    if asset.name in ROAD_IDS and any(p.name == "roof" and p.visible for p in asset.parts):
        return _road(asset.name, tuple(p for p in asset.parts if p.visible))
    if asset.name in UPHOLSTERY:
        details = {
            p.name: (*_cushion(p.size), p.finish)
            for p in asset.parts
            if p.visible
            and not p.round_axis
            and len(p.size) == 3
            and max(p.size) > 0.15
            and (
                p.finish in (c.leather.finish, c.fabric.finish, c.linen.finish)
                or p.name in ("seat", "back")
            )
        }
        # Fine bevels on feet and brackets span only a few screen pixels.
        # Spend these triangles on the seat profile instead.
        for p in asset.parts:
            if (
                p.visible
                and p.name not in details
                and not p.round_axis
                and len(p.size) == 3
                and 0 < p.bevel <= 0.006
            ):
                details[p.name] = (*_box(p.size, p.bevel, 1), p.finish)
        return details
    return {}
