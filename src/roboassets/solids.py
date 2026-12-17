"""Closed polygonal collision volumes in asset coordinates."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from .model import Part, Radial
from .products import vessel
from .series import OPEN, RECIPES

# Base radius at the underside and wall sections (height, outside, inside).
_VESSELS = {
    "cup": Radial(0.042, ((0.006, 0.042, 0.038), (0.108, 0.042, 0.038))),
    "tumbler": Radial(0.031, ((0.008, 0.035, 0.029), (0.144, 0.046, 0.042))),
    "bowl": Radial(0.040, ((0.012, 0.058, 0.039), (0.030, 0.076, 0.069), (0.072, 0.088, 0.083))),
}


def detailed(asset):
    if not asset.movable:
        raise ValueError("L1 requires a free body")
    proxy = next(p for p in asset.parts if p.collision)
    if len(proxy.size) != 2:
        raise ValueError("L1 requires a cylindrical envelope")
    r, h = proxy.size
    spec = _VESSELS.get(asset.name, Radial(r, ((h, r, 0),)))
    if asset.name in RECIPES and RECIPES[asset.name].family in OPEN:
        spec = vessel(RECIPES[asset.name])
    if asset.name == "cup":
        finish = next(p.finish for p in asset.parts if p.name == "shell")
        shell = Part.revolved(
            "shell",
            ((0, 0), (r, 0), (r, h), (0.038, h), (0.038, 0.006), (0, 0.006)),
            finish,
            "body",
        )
        asset = replace(asset, parts=(proxy, shell))
    return replace(asset, radial=spec)


@lru_cache(maxsize=128)
def _solid(spec, center, height):
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    vertices, faces = [], []
    theta = np.arange(spec.sides) * 2 * np.pi / spec.sides
    direction = np.column_stack((np.cos(theta), np.sin(theta)))

    def ring(r, z):
        return np.column_stack((direction * r, np.full(spec.sides, z)))

    def loft(bottom, top):
        # Keep indices disjoint across components even on shared interfaces.
        n = len(bottom)
        start = len(vertices)
        vertices.extend(bottom)
        vertices.extend(top)
        for k in (start, start + n):
            faces.extend((k, k + j, k + j + 1) for j in range(1, n - 1))
        for j in range(n):
            a, b = start + j, start + (j + 1) % n
            faces.extend(((a, b, a + n), (b, b + n, a + n)))

    z, r, _ = spec.sections[0]
    loft(ring(spec.foot, 0), ring(r, z))
    last = None
    for z, outer, inner in spec.sections:
        if not inner:
            break
        a, b = ring(outer, z), ring(inner, z)
        current = np.stack((a, np.roll(a, -1, axis=0), np.roll(b, -1, axis=0), b), axis=1)
        if last is not None:
            for lo, hi in zip(last, current, strict=True):
                loft(lo, hi)
        last = current
    offset = np.subtract(center, (0, 0, height / 2))
    return Solid(TriangleMesh(vertices + offset, faces))


def body_frame(asset):
    """Return the principal frame in local asset coordinates and optional solid."""
    from .model import frame

    proxy = next(p for p in asset.parts if p.collision)
    if asset.radial is None:
        return frame(proxy.center), None
    solid = _solid(asset.radial, proxy.center, proxy.size[1])
    pose = frame(solid.center)
    pose[:3, :3] = solid.axes
    return pose, solid
