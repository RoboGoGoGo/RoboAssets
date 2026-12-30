"""A hard maple prep board. One piece of virtual lumber cut across all six faces."""

from functools import lru_cache

import numpy as np

from .finishes import MAPLE
from .surfaces import _box


def _maple(x, y, z, rng):
    """Sample growth rings in millimetres. The grain continues around the ends."""
    # Adjacent strips are turned over and glued flush along the long edge.
    strip = np.searchsorted([-71, -3, 49], y)
    u = y - np.take([-86, -37, 23, 74], strip)
    shift = x + np.take([-120, 57, -16, 73], strip)
    across = u + np.take([4, 21, -69, -19], strip) + 0.027 * shift
    rise = z + np.take([32, -76, -49, 46], strip)
    rise += 1.2 * np.sin(shift / 35) + 0.38 * np.sin(u / 7 + shift / 24)
    rise += 0.13 * np.sin(shift / 7 + across / 6)
    # Two short mineral streaks and small deviations around a pin knot.
    knot = ((x - 64) / 18) ** 2 + ((y - 68) / 6) ** 2
    across = across + 0.58 * np.sin(shift / 43 + u / 12) + 3.4 * np.exp(-knot)
    radius = np.hypot(across, rise)
    phase = radius * 2.6 + 1.8 * np.sin(radius * 0.5) + 0.14 * np.sin(shift / 5)
    late = np.exp(5 * (np.cos(phase) - 1))
    fibers = np.sin(16 * u + 0.45 * phase + 0.17 * shift)
    tone = np.take([1.03, 0.975, 1.035, 0.995], strip)
    tone += 0.014 * np.sin(radius * 0.73) + 0.01 * fibers
    tone += rng.normal(0, 0.012, tone.shape)
    rgb = tone[..., None] * MAPLE.rgb - late[..., None] * [11, 20, 22]
    tint = 0.9 * np.exp(-knot * 12)
    for px, py, span in ((-87, -12, 17), (42, -63, 33)):
        taper = np.square((x - px) / span)
        taper = taper + np.square((y - py + 0.65 * np.sin(x / 23)) / 0.43)
        tint += np.exp(-taper)
    rgb -= tint[..., None] * [36, 46, 39]
    # The cut ends absorb more oil. Keep the faces matte and unprinted.
    return np.uint8(np.clip(rgb * (0.92 if np.ndim(x) == 0 else 1), 0, 255))


@lru_cache(maxsize=1)
def _atlas():
    # Pack the two broad faces and four narrow edges with padded borders.
    # Each island shares a consistent 2.5 pixels per millimetre.
    mm = np.array([316, 204, 19])
    scale, pad = 2.5, 8
    rng = np.random.default_rng(942)
    tiles, offsets = [], []
    for axis in range(3):
        i, j = [a for a in range(3) if a != axis]
        w, h = np.ceil(mm[[i, j]] * scale).astype(int) + 2 * pad
        v, u = np.mgrid[:h, :w] + 0.5 - pad
        xyz = [None] * 3
        xyz[i], xyz[j] = u / scale - mm[i] / 2, v / scale - mm[j] / 2
        for sign in (-1, 1):
            xyz[axis] = sign * mm[axis] / 2
            offsets.append((pad, sum(len(t) for t in tiles) + pad))
            tiles.append(_maple(*xyz, rng))
    atlas = np.empty((sum(len(t) for t in tiles), max(t.shape[1] for t in tiles), 3), np.uint8)
    for tile, (_, start) in zip(tiles, offsets, strict=True):
        y = start - pad
        atlas[y : y + len(tile), : tile.shape[1]] = tile
        atlas[y : y + len(tile), tile.shape[1] :] = tile[:, -1:]
    return atlas, np.array(offsets), mm * scale


@lru_cache(maxsize=8)
def surface(part):
    points, faces, normals = _box(part.size, part.bevel, 4)
    # Keep a UV seam on each eased edge while retaining the smooth normals.
    average = normals[faces].sum(axis=1)
    axis = np.argmax(abs(average), axis=1)
    side = np.take_along_axis(average, axis[:, None], axis=1)[:, 0] > 0
    index = faces.ravel()
    ids = np.repeat(2 * axis + side, 3)
    axes = np.array([[1, 2], [0, 2], [0, 1]])[ids // 2]
    atlas, offset, extent = _atlas()
    unit = points[index] / part.size + 0.5
    uv = offset[ids] + np.take_along_axis(unit * extent, axes, axis=1)
    uv /= atlas.shape[1::-1]
    uv[:, 1] = 1 - uv[:, 1]
    triangles = np.arange(len(index)).reshape(-1, 3)
    return points[index], triangles, normals[index], uv, (atlas, None, None)
