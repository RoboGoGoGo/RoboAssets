"""Common formed sheet, pierced hinges and locking tongs in millimetres."""

from dataclasses import replace

import numpy as np

from ..flatware import _curve
from ..model import Asset, Site
from .forms import _strip, _turn
from .parts import Model


def _closed(vertices, faces):
    # The left part is reflected after forming. Keep normals pointing out.
    a, b, c = vertices[faces].transpose(1, 0, 2)
    if np.sum(np.einsum("ij,ij->i", np.cross(a, b), c)) < 0:
        faces = faces[:, ::-1]
    return vertices, faces


def _seal(outer, inner):
    """Bridge a folded blank at the hem and at its two cut ends."""
    n = len(outer[0])
    points, faces = _strip(np.concatenate([outer, inner[:, ::-1]], axis=1))
    i = np.arange(n - 1)
    cross = np.vstack((np.c_[i, i + 1, 2 * n - 1 - i], np.c_[i + 1, 2 * n - 2 - i, 2 * n - 1 - i]))
    ends = np.vstack((cross[:, ::-1], cross + len(points) - 2 * n))
    return _closed(points, np.vstack((faces, ends)))


def _level(points, z):
    return np.column_stack((points, np.full(len(points), z)))


def _annulus(rings):
    from .forms import _join

    return _closed(*_join([_strip(np.array([*rings, rings[0]]))]))


def _punched(outside, inside, z, t):
    """Thin stamped steel. Small lands keep the edge highlight local to the cut."""
    rings = []
    for side in (-1, 1):
        f = [outside, 0.959 * outside + 0.041 * inside, 0.048 * outside + 0.952 * inside, inside]
        rings.extend(_level(p, z + t * side / 2) for p in (f if side == -1 else f[::-1]))
    return _annulus(rings)


def _radial(anchors, phi):
    xy = np.asarray(anchors)
    keys = np.arctan2(xy[:, 1], xy[:, 0]) % (2 * np.pi)
    ks = sorted(zip(keys, np.linalg.norm(xy, axis=1), strict=True))
    ks = [(ks[-1][0] - 2 * np.pi, ks[-1][1]), *ks, (ks[0][0] + 2 * np.pi, ks[0][1])]
    return _curve(phi, ks)[:, None] * np.column_stack((np.cos(phi), np.sin(phi)))


def _round(profile):
    rings = _turn(profile, 48)
    return _closed(*_strip(rings[:, :, [0, 2, 1]], ends=True))


def rotate(angle, side):
    c, s = np.cos(angle), side * np.sin(angle)
    return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])


class Pair(Model):
    """Grip each of the two real handle surfaces instead of the shared proxy."""

    def __init__(self, mass, coats, mesh, place, contacts):
        super().__init__()
        self.mass = mass
        for i, coat in enumerate(coats):
            self.sculpt(coat, mesh, i)
        self.grasp(contacts[0][0])
        self.place = place
        self.contacts = contacts

    def asset(self, name, finish_override=None):
        a = super().asset(name, finish_override)
        sites = []
        for i, key, action, point in self.contacts:
            part = a.parts[i + 1]
            rel = (self.place(point) * 0.001 - part.center) / part.half
            sites.append(Site(key, part.name, (action,), np.clip(rel, -1, 1)))
        return replace(a, sites=tuple(sites))


def _bridge(rings):
    for i in range(len(rings) - 1):
        yield rings[i : i + 2].reshape(-1, 3)


def mounted(asset, members, fixtures, joints):
    """Immobilize the central pin. Both arms and the lock remain movable."""
    parts = [replace(p, link=k) for p, k in zip(asset.parts[1:], members, strict=True)]
    parts.extend(fixtures(parts))
    sites = tuple(
        replace(s, actions=("squeeze",)) if "grasp" in s.actions else s for s in asset.sites
    )
    return Asset(asset.name, parts, joints, behavior="locking_tongs", sites=sites)


def opening(stroke, maximum, slide, angle):
    """Slide the lock to its stop before swinging the arms apart."""
    # Accept equivalent decimal metre and millimetre conversions.
    if abs(slide - stroke) <= 1e-12:
        slide = stroke
    if not (0 <= slide <= stroke and 0 <= angle <= maximum) or (angle and slide < stroke):
        raise ValueError("Close both jaws before moving the lock")
    return {"release": slide, "left": angle, "right": angle}
