"""Convex pieces for the interior, shaft, grip and open eye of a ladle."""

import numpy as np

from .ladles import HJALTE, LADLES, VARDAGEN, _center, _lay, _neck, _radii, _section


def _basin(d):
    """A triangular frustum per patch. No plate spans the opening."""
    angle = np.deg2rad(d.slope)
    tangent = np.arctan2(d.depth * np.tan(angle), d.height)
    nose = np.arctan2(d.depth / np.tan(angle), d.height)
    t = np.r_[0, 0.35, min(tangent, nose), max(tangent, nose), 1.2, np.pi / 2]
    phi = np.arange(16) * np.pi / 8
    rings = _section(d, t[:, None], phi, 0)
    # The points of the inner triangle lie on the same three rays as
    # the outer triangle. Adjacent patches meet without overlapping.
    center = np.array([0, 0, d.height])
    scales = np.array([1, 1 - d.wall / d.radius])[:, None, None]
    for i, (a, b) in enumerate(zip(rings[:-1], rings[1:], strict=True)):
        for j in range(len(phi)):
            yield _lay(d, center + (np.array([a[j], b[j - 1], b[j]]) - center) * scales)
            if i:
                yield _lay(d, center + (np.array([a[j], a[j - 1], b[j - 1]]) - center) * scales)


def _shaft(d):
    """Keep the bevels parallel through changes in aspect ratio."""
    shape = _neck(d)[1:]
    shape[-1, 0] = d.grip_start - (12 if d.name == VARDAGEN else 0)
    rings = []
    for y, z, w, h in shape:
        e = min(w, h) * 0.58
        rings.append(
            [
                [w - e, y, z + h],
                [w, y, z + h - e],
                [w, y, z - h + e],
                [w - e, y, z - h],
                [-w + e, y, z - h],
                [-w, y, z - h + e],
                [-w, y, z + h - e],
                [-w + e, y, z + h],
            ]
        )
    rings = np.asarray(rings)
    for i in range(len(rings) - 1):
        yield rings[i : i + 2]


def _taper(d, y, *, heel=False, collar=False):
    w, h = _radii(d, y)
    z = _center(d, y)
    if collar:
        h = np.full_like(h, 10.45)
        w = np.full_like(w, 10.45)
    if heel:
        w[-1] *= z[-1] / h[-1]
        h[-1] = z[-1]
    w *= np.minimum(1, z / h)
    h = np.minimum(h, z)
    a = np.arange(16) * np.pi / 8
    rings = np.stack(
        (
            w[:, None] * np.sin(a),
            np.broadcast_to(y[:, None], (len(y), len(a))),
            z[:, None] + h[:, None] * np.cos(a),
        ),
        axis=-1,
    )
    for i in range(len(y) - 1):
        yield rings[i : i + 2]


def _grip(d, *, collar=True):
    cy = d.length - d.eye
    if collar and d.name == VARDAGEN:
        yield from _taper(d, d.grip_start + np.array([-12, 0]), collar=True)
    radius = d.bore - (1 if d.name == HJALTE else 0)
    yield from _taper(
        d,
        np.r_[
            d.grip_start + np.array([a for a, b in d.grip_half if a + d.grip_start < cy - radius]),
            cy - radius,
        ],
        heel=True,
    )
    # Leave a through hole for a hanging peg. Use a chamfer on each side
    # of the eye so the grip still has its rounded bearing surface.
    for side in (-1, 1):
        rings = []
        for t in np.linspace(-np.pi / 2, np.pi / 2, 9):
            y = cy + radius * np.sin(t)
            x = radius * np.cos(t)
            w, h = _radii(d, y)
            z = _center(d, y)
            h = min(z, h * np.sqrt(1 - (x / w) ** 2))
            r = min((w - x) * 0.65, h * 0.65)
            rings.append(
                [
                    [x, y, z + h],
                    [w - r, y, z + h],
                    [w, y, z + h - r],
                    [w, y, z - h + r],
                    [w - r, y, z - h],
                    [x, y, z - h],
                ]
            )
        rings = np.array(rings) * [side, 1, 1]
        for i in range(len(rings) - 1):
            yield rings[i : i + 2]
    yield from _taper(d, np.r_[np.linspace(cy + radius, d.length - 0.55, 5), d.length])


def _blocks(d):
    for index, group in enumerate((_basin, _shaft, _grip)):
        for block in group(d):
            yield block.reshape(-1, 3) - [0, d.length / 2, 0], index


class Cavity:
    """The exact inner facets of the L1 pressing, relative to its lowest lip.

    A ray from the centre intersects a triangle when its three coordinates in
    the triangle's vertex basis are nonnegative. Their sum is the fraction of
    the distance to the wall. Any point above the lip can enter or leave.
    """

    def __init__(self, asset):
        from .tool_contact import scale

        factor = scale(asset)
        if asset.name not in LADLES or factor is None or not asset.compound:
            raise ValueError("Expected a detailed ladle")
        d = LADLES[asset.name]
        self.upright = d.upright
        rim = d.rim * 1000 + [0, d.length / 2, 0]
        self.center = d.rim * factor
        triangles = np.array([patch[1] for patch in _basin(d)])
        self.walls = (triangles - rim) @ self.upright.T * (0.001 * factor)
        self.extent = np.abs(self.walls).max(axis=(0, 1))
        # A held tool can be put back onto its prescribed path between steps.
        # Separate both sides by a few micrometres so numerical pose error
        # cannot put a just-corrected particle on the wrong side of the wall.
        self.skin = min(0.0005, 1e-5 / self.extent.max())
        inverse = np.linalg.inv(self.walls)
        self.basis = inverse.transpose(1, 0, 2).reshape(3, -1).copy()

    def measure(self, local):
        """Return coordinates relative to the lip and fraction of wall distance."""
        xyz = (local - self.center) @ self.upright.T
        near = (xyz[:, 2] <= 0) & (np.abs(xyz) <= self.extent + 0.002).all(axis=1)
        ratio = np.full(len(local), np.inf)
        if near.any():
            weights = xyz[near] @ self.basis
            valid = (
                (weights[:, 0::3] >= -1e-9)
                & (weights[:, 1::3] >= -1e-9)
                & (weights[:, 2::3] >= -1e-9)
            )
            if not valid.any(axis=1).all():
                raise RuntimeError("Gap in the ladle wall")
            hit = valid.argmax(axis=1)
            ratio[near] = weights.reshape(-1, 3)[np.arange(len(hit)) * len(self.walls) + hit].sum(
                axis=1
            )
        return xyz, ratio

    def project(self, before, local):
        """Correct grid crossings of either face below the rim, without changing velocities."""
        start, previous = before
        xyz, ratio = self.measure(local)
        leaving = (previous <= 1) & (ratio > 1) & (xyz[:, 2] <= 0)
        entering = (previous > 1) & (start[:, 2] < 0) & (xyz[:, 2] < 0) & (ratio <= 1)
        ids = np.flatnonzero(leaving | entering)
        r = ratio[ids]
        if not np.all((r > 0) & np.isfinite(r)):
            raise ValueError("Ladle moved too far in one step")
        points = xyz[ids] * ((1 + np.where(leaving[ids], -self.skin, self.skin)) / r)[:, None]
        return ids, points @ self.upright + self.center
