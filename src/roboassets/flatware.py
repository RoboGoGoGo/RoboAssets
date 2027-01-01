"""Stamped tableware, in millimetres along the tool from heel to tip."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

from .construction import Block, Design, Stock
from .model import Finish, Site

_POLISHED = Stock("steel", Finish((200, 202, 206), 0.215, 0.94), 0.39)


def _curve(y, keys):
    """Monotone cubic interpolation avoids a kink or an overshooting tip."""
    stations, values = np.asarray(keys, dtype=float).T
    step = np.diff(stations)
    rate = np.diff(values) / step
    tangent = np.zeros_like(values)
    tangent[0], tangent[-1] = rate[0], rate[-1]
    a, b = rate[:-1], rate[1:]
    np.divide(2 * a * b, a + b, out=tangent[1:-1], where=a * b > 0)
    i = np.clip(np.searchsorted(stations, y) - 1, 0, len(step) - 1)
    u = np.clip((y - stations[i]) / step[i], 0, 1)
    return (
        values[i]
        + (values[i + 1] - values[i]) * u**2 * (3 - 2 * u)
        + step[i] * u * (1 - u) * ((1 - u) * tangent[i] - u * tangent[i + 1])
    )


def _strip(y, center, width, gauge, height, samples):
    """Sweep a thin blank with a rolled edge and a shaped transverse section."""
    y, center, width, gauge = np.broadcast_arrays(y, center, width, gauge)
    radius = np.minimum(gauge * 0.35, width * 0.14)
    angles = np.linspace(np.pi / 2, 0, 5)[:-1]
    u = np.r_[-np.sin(angles), np.zeros(len(samples)), np.sin(angles[::-1])]
    lane = np.r_[-np.ones(len(angles)), samples, np.ones(len(angles))]
    x = (width[:, None] / 2 - radius[:, None]) * lane + radius[:, None] * u
    mid = height(y[:, None], x + center[:, None], 2 * x / width[:, None]) + gauge[:, None] / 2
    half = gauge[:, None] / 2 - radius[:, None] * (1 - np.sqrt(1 - u * u))
    x += center[:, None]
    bottom = np.stack((x, np.broadcast_to(y[:, None], x.shape), mid - half), axis=2)
    top = bottom.copy()
    top[:, :, 2] += 2 * half
    return np.concatenate((bottom, top[:, ::-1]), axis=1)


# Choice Dominion, 7 inches. The folds at the shoulder and bowl give the
# resting fork two supports. The last three lanes between the tines stay open.
_LENGTH = 177.8
_HANDLE = 109.0
_SHOULDER = 120.0
_BOWL = 133.0
_PROFILE = (
    (0, 0.54),
    (4, 0.16),
    (7, 0),
    (10, 0),
    (16, 0.36),
    (38, 1.74),
    (68, 3.65),
    (90, 5.22),
    (99, 5.31),
    (106, 4.65),
    (112, 3.29),
    (116, 2.19),
    (121, 0.84),
    (126, 0.16),
    (131, 0),
    (134, 0.15),
    (139, 1.13),
    (146, 3.48),
    (158, 8.29),
    (170, 13.27),
    (177.8, 17.02),
)
_OUTLINE = (
    (7, 15.56),
    (11, 15.17),
    (26, 13.1),
    (50, 10.16),
    (72, 7.66),
    (84, 6.96),
    (96, 6.96),
    (104, 6.42),
    (109, 6.48),
    (111, 6.69),
    (114, 8.84),
    (117.25, 14.34),
    (121, 18.95),
    (125, 21.96),
    (129, 23.21),
    (133, 23.56),
)


def _fork_height(y, x, u):
    # Two pressed channels taper together at the neck. Both the back and
    # the face follow the die, so relief adds no extra metal.
    depth = _curve(y, [(0, 0), (3, 0.11), (12, 0.24), (73, 0.19), (101, 0.1), (110, 0)])
    crown = _curve(y, [(0, 0), (7, 0.18), (57, 0.28), (94, 0.2), (111, 0)])
    bowl = _curve(y, [(110, 0), (120, 0.63), (131, 0.55), (143, 0.31), (170, 0)])
    return (
        _curve(y, _PROFILE)
        + (x / 11.7) ** 2 * bowl
        + (1 - u * u) * crown
        - depth * np.exp(-(((np.abs(u) - 0.68) / 0.083) ** 2))
    )


def _fork():
    stations = np.unique(
        np.r_[
            np.linspace(0, 7, 17) ** 2 / 7,
            np.arange(7, _HANDLE, 1.5),
            np.linspace(_HANDLE, _BOWL, 49),
            np.array(_OUTLINE)[:, 0],
            [y for y, _ in _PROFILE if y <= _BOWL],
            90.0,
        ]
    )
    width = _curve(stations, _OUTLINE)
    heel = stations < 7
    width[heel] = 15.56 * np.sqrt(np.maximum(0.0004, 1 - (1 - stations[heel] / 7) ** 2))
    thickness = _curve(stations, [(0, 0.98), (2, 1.32), (106, 1.32), (125, 1.24), (133, 1.21)])
    edge = np.array(
        [0, 0.16, 0.32, 0.47, 0.58, 0.61, 0.64, 0.66, 0.68, 0.70, 0.72, 0.75, 0.79, 0.84, 0.91, 1.0]
    )
    blank = _strip(stations, 0, width, thickness, _fork_height, np.r_[-edge[:0:-1], edge])
    for start, end in ((0, _HANDLE), (_HANDLE, _SHOULDER), (_SHOULDER, _BOWL)):
        yield blank[(stations >= start) & (stations <= end)]

    end = _LENGTH
    y = np.unique(
        np.r_[
            _BOWL,
            np.linspace(_BOWL + 0.05, _BOWL + 0.65, 7),
            np.arange(_BOWL + 1, end - 1, 1.25),
            np.linspace(end - 1, end, 9),
        ]
    )
    spread = _curve(y, [(_BOWL, 5.95), (151, 6.0), (end, 6.04)])
    gap = _curve(
        y,
        [
            (_BOWL, 0.2),
            (_BOWL + 0.2, 0.84),
            (_BOWL + 0.6, 1.06),
            (146, 1.35),
            (160, 2.46),
            (172, 3.78),
            (end, 4.42),
        ],
    )
    width = (spread - gap) * np.sqrt(1 - np.clip((y - end + 0.68) / 0.68, 0, 0.98) ** 2)
    thickness = _curve(y, [(_BOWL, 1.21), (155, 1.18), (176, 1.04), (end, 0.77)])
    for index in (-1.5, -0.5, 0.5, 1.5):
        yield _strip(y, index * spread, width, thickness, _fork_height, np.linspace(-1, 1, 7))


def _spreader_height(y, x, u):
    # A continuous recessed border follows the teardrop round the heel.
    rise = _curve(
        y,
        [
            (0, 0.38),
            (8, 0),
            (11, 0),
            (29, 1.14),
            (52, 3.54),
            (69, 5.08),
            (79, 5.35),
            (92, 4.72),
            (108, 2.38),
            (132, 0.44),
            (148, 0),
            (155, 0),
            (165.1, 0.23),
        ],
    )
    lip = _curve(y, [(0, 0.17), (34, 0.25), (71, 0.12), (93, 0)])
    shoulder = np.hypot(x / 7.94, np.maximum(0, 8 - y) / 8)
    distance = np.where(y < 8, shoulder, np.abs(u))
    width = _curve(y, [(0, 0.71), (22, 0.70), (47, 0.57), (76, 0.46), (93, 0.34)])
    crown = _curve(y, [(0, 0.05), (10, 0.33), (34, 0.39), (88, 0.25), (105, 0.08), (165.1, 0)])
    return rise + crown * (1 - u**2) - lip * np.exp(-(((distance - width) / 0.075) ** 2))


def _spreader():
    # Acopa Edgewood 267320009. Work from the flat end of the handle.
    # The smooth spreading edge faces the plate when laid to its right.
    neck, tip = 92.075, 165.1
    outline = [
        (8, 15.875),
        (10, 15.86),
        (18, 14.73),
        (36, 10.46),
        (52, 7.62),
        (62, 6.4),
        (66, 5.96),
        (78, 5.96),
        (85, 5.75),
        (neck, 6.61),
        (94, 7.54),
        (98, 10.47),
        (101, 11.23),
        (114, 12.7),
        (135, 14.53),
        (151, 15.8),
        (156, 15.73),
        (158, 15.28),
    ]
    y = np.unique(
        np.r_[
            np.linspace(0, 8, 23) ** 2 / 8,
            np.arange(8, 158, 1),
            np.array(outline)[:, 0],
            tip - np.linspace(0, 1, 23) ** 2 * (tip - 158),
        ]
    )
    center = _curve(
        y, [(neck, 0), (105, -0.24), (122, -1.04), (146, -3.19), (156, -4.57), (162, -4.98)]
    )
    breadth = _curve(y, outline)
    breadth *= np.sqrt(1 - np.clip((8 - y) / 8, 0, 0.9998) ** 2)
    breadth *= np.sqrt(1 - np.clip((y - 158) / (tip - 158), 0, 0.9998) ** 2)
    gauge = _curve(
        y,
        [
            (0, 1.63),
            (7, 2.51),
            (38, 2.64),
            (74, 2.73),
            (92, 2.48),
            (102, 1.84),
            (128, 1.44),
            (151, 1.21),
            (tip, 1.01),
        ],
    )
    blank = _strip(y, center, breadth, gauge, _spreader_height, np.linspace(-1, 1, 45))
    yield blank[y <= neck]
    yield blank[y >= neck]


@dataclass(frozen=True)
class _Stamp:
    blank: Callable[[], Iterator[np.ndarray]]
    action: str
    grams: float
    grip_y: float
    grip_rise: float = 0


PRESSED = {
    "dinner_fork": _Stamp(_fork, "lift", 20.7, 90, 0.16),
    "butter_spreader": _Stamp(_spreader, "slide", 27.8, 72),
}


@lru_cache
def _rings(name):
    result = {}
    for i, part in enumerate(PRESSED[name].blank()):
        if i:
            # Tuck a short bevel into the adjoining section. Merely sharing an
            # end plane can leave a seam when node transforms round to float32.
            lip = part[0].copy()
            center = (lip.max(axis=0) + lip.min(axis=0)) / 2
            lip = center + (lip - center) * [0.986, 1, 0.925]
            lip[:, 1] -= 0.045
            part = np.concatenate((lip[None], part))
        result[f"body_{i}"] = part
    return result


def _bounds(points):
    return points.min(axis=(0, 1)), points.max(axis=(0, 1))


def _blocks(name):
    blocks = []
    for part, points in _rings(name).items():
        lo, hi = _bounds(points)
        x, y, _ = (lo + hi) / 2
        blocks.append(
            Block(_POLISHED, *map(float, hi - lo), float(x), float(y), float(lo[2]), name=part)
        )
    return tuple(blocks)


def _site(key, rings, point):
    lo, hi = _bounds(rings)
    offset = 2 * (point - lo) / (hi - lo) - 1
    return Site(key, "body_0", ("grasp",), tuple(np.clip(offset, -1, 1)))


def design(name):
    # Opposing edges of a straight twelve millimetre length near balance.
    stamp = PRESSED[name]
    rings = _rings(name)["body_0"]
    grip = rings[rings[:, 0, 1] == stamp.grip_y].squeeze(axis=0)
    # Both contacts on the fork sit just above the midsurface, still on
    # the parallel flats, so two 12 mm pads clear the table.
    shift = np.array([0, 0, stamp.grip_rise])
    sites = tuple(
        _site(key, rings, (grip[i] + grip[-1 - i]) / 2 + shift)
        for key, i in (("grasp_left", 0), ("grasp_right", len(grip) // 2 - 1))
    )
    return Design(
        "cutlery",
        "kitchen",
        (stamp.action, "grasp"),
        stamp.grams,
        _blocks(name),
        (),
        None,
        sites=sites,
    )


def _part(name, part):
    # Match normalized dimensions. Older saved utensils have rectangular beams
    # with these same names and should keep their original geometry.
    rings = _rings(name).get(part.name)
    if rings is None:
        return None
    lo, hi = _bounds(rings)
    scale = np.array(part.size) / (hi - lo)
    if np.ptp(scale) > 1e-8:
        return None
    return (rings - (lo + hi) / 2) * scale


def _faces(rings):
    n = rings.shape[1]
    indices = np.arange(rings.size // 3).reshape(-1, n)
    a = indices[:-1]
    b = np.roll(a, -1, axis=1)
    faces = np.stack((a, a + n, b, b, a + n, b + n), axis=-1).reshape(-1, 3)
    # Pair the lower and upper contours at each end. A centre fan can cut
    # through a pressed channel at a shallow angle.
    for row, reverse in ((indices[0], False), (indices[-1], True)):
        low, high = row[: n // 2], row[: n // 2 - 1 : -1]
        caps = np.stack(
            (low[:-1], low[1:], high[:-1], low[1:], high[1:], high[:-1]), axis=-1
        ).reshape(-1, 3)
        faces = np.vstack((faces, caps[:, ::-1] if reverse else caps))
    return faces


def _mesh(rings, seam):
    faces = _faces(rings)
    along = np.gradient(rings, rings[:, 0, 1], axis=0)
    if seam:
        # The recessed lip is inside the next piece of metal. Including its
        # steep gradient in the visible rim creates a bright transverse line.
        along[1] = rings[2] - rings[1]
    across = np.roll(rings, -1, axis=1) - np.roll(rings, 1, axis=1)
    normal = np.cross(along, across).reshape(-1, 3)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    return rings.reshape(-1, 3), faces, normal


def shells(asset):
    result = {}
    end = last = None
    for part in asset.parts:
        if not part.visible or (rings := _part(asset.name, part)) is None:
            continue
        points, faces, normals = _mesh(rings, part.name != "body_0")
        count = rings.shape[1]
        # Continue the polish along the shared edge of the handle and neck.
        # The four tines branch out separately and have narrower contours.
        if (
            last is not None
            and len(last) == count
            and np.allclose(end, rings[1] + part.center, atol=1e-9, rtol=0)
        ):
            first = normals[count : 2 * count]
            shared = last + first
            last[:] = first[:] = shared / np.linalg.norm(shared, axis=1, keepdims=True)
        result[part.name] = points, faces, normals, part.finish
        end = rings[-1] + part.center
        last = normals[-count:]
    return result


def _breaks(y, outline, tolerance):
    """Retain a fold wherever a linear interpolation would miss the profile."""
    error = outline - outline[0] - np.outer((y - y[0]) / (y[-1] - y[0]), outline[-1] - outline[0])
    distances = abs(error).max(axis=1)
    i = int(distances.argmax())
    if distances[i] <= tolerance:
        return [0, len(y) - 1]
    left = _breaks(y[: i + 1], outline[: i + 1], tolerance)
    right = _breaks(y[i:], outline[i:], tolerance)
    return left[:-1] + [i + j for j in right]


@lru_cache(maxsize=64)
def _sections(name, part):
    """Flatten the stamping across the width, retaining steel area at each station."""
    rings = _part(name, part)
    if rings is None:
        return None
    if part.name != "body_0":
        rings = rings[1:]  # The recessed seam is already inside the preceding section.
    n = rings.shape[1] // 2
    low, high = rings[:, :n], rings[:, : n - 1 : -1]
    x = low[:, :, 0]
    y = low[:, 0, 1]
    left, right = x[:, 0], x[:, -1]
    gauge = high[:, :, 2] - low[:, :, 2]
    area = np.diff(x, axis=1) * (gauge[:, :-1] + gauge[:, 1:]) / 2
    depth = area.sum(axis=1) / (right - left)
    bottom = low[:, :, 2].min(axis=1)
    top = bottom + depth
    if part.name in ("body_3", "body_4", "body_5", "body_6"):
        top[-1] = high[-1, :, 2].max()  # preserve the raised tip
    rows = np.stack((left, right, bottom, top), axis=1)
    ids = _breaks(y, rows, max(part.size) * 0.0013)
    ids.extend([bottom.argmin(), top.argmax(), left.argmin(), right.argmax()])
    if part.name == "body_0":
        # Preserve both edges along the jaw pad even when their slight
        # change of taper falls within the bend tolerance.
        stations = _rings(name)[part.name][:, 0, 1]
        ids.extend(np.flatnonzero(np.isin(stations, PRESSED[name].grip_y + np.array([-6, 0, 6]))))
    section = np.array([[left, y, bottom], [right, y, bottom], [right, y, top], [left, y, top]])
    return section.transpose(2, 0, 1)[np.unique(ids)]


def contacts(name, part):
    sections = _sections(name, part)
    if sections is None:
        return (part,)
    # Portable box-only formats approximate the same bend with short steps.
    result = []
    for i in range(len(sections) - 1):
        lo, hi = _bounds(sections[i : i + 2])
        result.append(
            replace(
                part,
                name=f"{part.name}_section_{i}",
                center=part.center + (lo + hi) / 2,
                size=hi - lo,
                bevel=0,
            )
        )
    return tuple(result)


def contact_strips(asset):
    """Return contact sections in asset coordinates or None for a saved box design."""
    strips = []
    for part in asset.parts:
        if not part.visible:
            continue
        sections = _sections(asset.name, part)
        if sections is None:
            return None
        strips.append(sections + part.center)
    return strips


@lru_cache(maxsize=8)
def solid(asset):
    """Disjoint tapered pieces for the native solver and MuJoCo."""
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    strips = contact_strips(asset)
    if not strips:
        return None
    blocks = [s[i : i + 2] for s in strips for i in range(len(s) - 1)]
    vertices = np.asarray(blocks).reshape(-1, 3)
    faces = _faces(blocks[0])[None, :, :] + 8 * np.arange(len(blocks))[:, None, None]
    return Solid(TriangleMesh(vertices, faces.reshape(-1, 3)))
