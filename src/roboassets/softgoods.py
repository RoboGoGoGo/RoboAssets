"""Rest shapes shared by the rigid catalog, cut cloth and volumetric food models."""

from itertools import groupby

import numpy as np

from .kits import data
from .model import Asset, Finish, Part

FOOD = data("food")
CLOTHING = data("clothing")
SOFT = {**FOOD, **CLOTHING}


def entry(name):
    from .library import Entry

    if name in CLOTHING:
        return Entry(name, "clothing", "free", "home", ("pinch", "fold", "drape"), ("textile",))
    return Entry(name, "soft_food", "free", "kitchen", ("grasp", "compress"), ("food",))


def reference_spec(name):
    if name in CLOTHING:
        sites = [["grip", "panel_0", "pinch fold drape", [0, 0, 1]]]
    else:
        sites = [["top", FOOD[name]["layers"][-1][0], "grasp compress", [0, 0, 1]]]
        if FOOD[name].get("profile_mm", [[0, 0, 0]])[-1][2]:
            sites[0][-1][0] = 0.75
    return {"source": name, "fidelity": "L3", "sites": sites}


def _paint(rgb, roughness=0.62):
    return Finish(tuple(bytes.fromhex(rgb)), roughness)


def _panels(pattern):
    """Join adjacent runs of the same fabric into rectangular visual panels."""
    active = {}
    panels = []
    for row, line in enumerate(pattern):
        start, current = 0, {}
        for code, run in groupby(line):
            end = start + len(list(run))
            if code != ".":
                key = (code, start, end)
                if key in active:
                    panel = active[key]
                    panel[-1] += 1
                else:
                    panel = [int(code) - 1, start, end, row, row + 1]
                    panels.append(panel)
                current[key] = panel
            start = end
        active = current
    return panels


def _cloth(spec, finish):
    w, d, h = np.array(spec["size_mm"]) / 1000
    colors = [_paint(c, 0.91) for c in spec["palette"]]
    if finish:
        colors[0] = finish
    rows = spec["pattern"]
    dx, dy = w / len(rows[0]), d / len(rows)
    for i, (color, a, b, r, s) in enumerate(_panels(rows)):
        yield Part(
            f"panel_{i}",
            ((a + b) * dx / 2 - w / 2, d / 2 - (r + s) * dy / 2, h / 2),
            ((b - a) * dx, (s - r) * dy, h),
            colors[color],
            "body",
            collision=False,
            bevel=h * 0.12,
        )


def _food(spec, finish):
    profile = spec.get("profile_mm")
    start = 0
    for key, end, rgb in spec["layers"]:
        stock = finish if finish and not start else _paint(rgb)
        if profile:
            section = profile[start : end + 1]
            outline = [(outer, z) for z, outer, _ in section]
            if section[0][2]:
                outline += [(inner, z) for z, _, inner in reversed(section)]
                outline.append(outline[0])
            else:
                outline = [(0, section[0][0]), *outline, (0, section[-1][0])]
            yield Part.revolved(key, np.array(outline) / 1000, stock, "body")
        else:
            w, d = np.array(spec["base_mm"]) / 1000
            h = (end - start) / 1000
            yield Part(
                key,
                (0, 0, (start + end) / 2000),
                (w, d, h),
                stock,
                "body",
                bevel=min(0.003, h * 0.23),
                collision=False,
            )
        start = end
    for k, count in spec.get("seeds", []):
        z, radius, _ = profile[k]
        for j in range(count):
            a = (j + k * 0.41) * 2 * np.pi / count
            center = np.array([radius * np.cos(a), radius * np.sin(a), z]) / 1000
            yield Part(
                f"seed_{k}_{j}", center, (0.00064,), _paint("F6C87A"), "body", collision=False
            )
    count = spec.get("marbling", 0)
    for i in range(count):
        yield Part(
            f"stripe_{i}",
            (w * ((i + 0.5) / count - 0.5), 0, end / 1000),
            (0.002, d * 0.94, 0.0005),
            _paint("FED9B4"),
            "body",
            collision=False,
        )


def build(name, finish=None):
    spec = SOFT[name]
    if name in CLOTHING:
        size = np.array(spec["size_mm"]) / 1000
        parts = list(_cloth(spec, finish))
    else:
        if "profile_mm" in spec:
            profile = spec["profile_mm"]
            diameter = max(row[1] for row in profile) * 2
            dims = [diameter, diameter, profile[-1][0]]
        else:
            dims = [*spec["base_mm"], spec["layers"][-1][1]]
        size = np.array(dims) / 1000
        parts = list(_food(spec, finish))
    proxy = Part(
        "envelope",
        (0, 0, size[2] / 2),
        size,
        parts[0].finish,
        "body",
        spec["grams"] / 1000,
        visible=False,
    )
    return Asset(name, [proxy, *parts])


def garment(place, part, resolution, with_surfaces):
    from robophysics.sheet import Material, Sheet

    parts = {p.name: p for p in place.asset.parts}
    spec = CLOTHING[place.asset.name]
    w, d, h = part.size
    rows = spec["pattern"]
    m = (resolution + 4) // 5
    dx, dy = w / (len(rows[0]) * m), d / (len(rows) * m)
    index = {}
    faces = []
    groups = {}
    area = 0
    for k, (_, a, b, r, s) in enumerate(_panels(rows)):
        start = len(faces)
        for i in range(a * m, b * m):
            for j in range(r * m, s * m):
                u, v, t, q = [
                    index.setdefault(p, len(index))
                    for p in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
                ]
                if (i + j) % 2:
                    faces.extend(((u, v, t), (u, t, q)))
                else:
                    faces.extend(((u, v, q), (v, t, q)))
        if with_surfaces:
            groups.setdefault(parts[f"panel_{k}"].finish, []).extend(faces[start:])
        area += (b - a) * (s - r) * dx * dy * m * m
    points = np.array([(i * dx - w / 2, d / 2 - j * dy, h / 2) for i, j in index])
    material = Material(part.mass / area, h, spec["stretch"], spec["bend"])
    sheet = Sheet(points @ place.root[:3, :3].T + place.center, faces, material)
    if with_surfaces:
        return sheet, {stock: np.array(f) for stock, f in groups.items()}
    return sheet


def _sections(spec, size, resolution):
    """Stack triangulated disks, annuli or rectangles. Keep every authored interface."""
    w, d, h = size
    profile = spec.get("profile_mm")
    if profile:
        z, outer, inner = np.array(profile, dtype=float).T
        radius = max(outer)
        outer /= radius
        inner /= radius
        sectors = 4 * resolution
        rings = max(2, resolution // 2)
        angle = np.arange(sectors) * (2 * np.pi / sectors)
        unit = np.column_stack((np.cos(angle) * w / 2, np.sin(angle) * d / 2))
        hole = bool(inner[0])
        start = 0 if hole else 1

        def section(k):
            radii = np.linspace(inner[k], outer[k], rings + 1)
            points = (radii[start:, None, None] * unit).reshape(-1, 2)
            return points if hole else np.vstack(([0, 0], points))

        faces = []
        for i in range(sectors):
            j = (i + 1) % sectors
            if not hole:
                faces.append((0, i + 1, j + 1))
            for level in range(rings - start):
                a, b = level * sectors + start + np.array([i, j])
                faces.extend(((a, a + sectors, b + sectors), (a, b + sectors, b)))
    else:
        z = np.array([0] + [row[1] for row in spec["layers"]])
        nx = ny = resolution
        grid = np.indices((nx + 1, ny + 1)).reshape(2, -1).T
        xy = (grid / [nx, ny] - 0.5) * [w, d]

        def section(k):
            return xy

        faces = []
        for i in range(nx):
            for j in range(ny):
                a = i * (ny + 1) + j
                b = a + ny + 1
                faces.extend(((a, b, b + 1), (a, b + 1, a + 1)))
    heights = z * h / z[-1]
    levels = []
    lower = section(0)
    for k, delta in enumerate(np.diff(heights)):
        upper = section(k + 1)
        n = max(1, int(np.ceil(resolution * delta / h - 1e-10)))
        for t in np.arange(n) / n:
            xy = lower * (1 - t) + upper * t
            levels.append(np.column_stack((xy, np.full(len(xy), heights[k] + t * delta))))
        lower = upper
    levels.append(np.column_stack((lower, np.full(len(lower), h))))
    # Sorting aligns the diagonal on every side shared between two triangular prisms.
    a, b, c = np.sort(faces, axis=1).T
    stride = len(levels[0])
    prism = np.concatenate(
        [
            np.column_stack(ids)
            for ids in (
                (a, b, c, c + stride),
                (a, b, b + stride, c + stride),
                (a, a + stride, b + stride, c + stride),
            )
        ]
    )
    cells = np.concatenate([prism + i * stride for i in range(len(levels) - 1)])
    return np.vstack(levels), cells


def boundary(points, cells):
    """Keep exterior triangles and point their normals away from the opposite node."""
    rows = cells[:, [[1, 2, 3, 0], [0, 3, 2, 1], [0, 1, 3, 2], [0, 2, 1, 3]]].reshape(-1, 4)
    _, idx, count = np.unique(
        np.sort(rows[:, :3], axis=1), axis=0, return_index=True, return_counts=True
    )
    exterior = rows[idx[count == 1]]
    a, b, c, d = points[exterior].transpose(1, 0, 2)
    flip = (np.cross(b - a, c - a) * (d - a)).sum(axis=1) > 0
    exterior[flip, :3] = exterior[flip, 2::-1]
    return exterior[:, :3]


def food(place, part, resolution, with_surfaces):
    from robophysics.elastic import Elastic, SoftBody

    spec = FOOD[place.asset.name]
    points, cells = _sections(spec, part.size, resolution)
    tetra = points[cells]
    volume = abs(np.linalg.det(tetra[:, 1:] - tetra[:, :1])).sum() / 6
    material = Elastic.blatz_ko(part.mass / volume, spec["shear_pa"])
    solid = SoftBody(points @ place.root[:3, :3].T + place.center, cells, material)
    if not with_surfaces:
        return solid
    parts = {p.name: p for p in place.asset.parts}
    faces = boundary(points, cells)
    height = points[faces, 2].mean(axis=1)
    groups = {}
    for key, _, _ in spec["layers"]:
        layer = parts[key]
        select = height <= layer.center[2] + layer.half[2] + 1e-10
        groups.setdefault(layer.finish, []).append(faces[select])
        faces, height = faces[~select], height[~select]
    return solid, {stock: np.concatenate(f) for stock, f in groups.items()}
