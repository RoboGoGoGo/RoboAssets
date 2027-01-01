"""Closed polygonal collision volumes in asset coordinates."""

from dataclasses import replace
from functools import lru_cache

import numpy as np

from .consumer import BORES, VESSELS, tape_contact
from .drinkware import DRINKWARE
from .machined import TURNINGS
from .model import Part, Radial, Site
from .products import vessel
from .series import OPEN, RECIPES
from .spindles import spindle
from .textured_goods import GOODS as TEXTURED

# Base radius at the underside and wall sections (height, outside, inside).
_VESSELS = {
    "cup": Radial(0.042, ((0.006, 0.042, 0.038), (0.108, 0.042, 0.038))),
    "tumbler": Radial(0.031, ((0.008, 0.035, 0.029), (0.144, 0.046, 0.042))),
    "bowl": Radial(0.040, ((0.012, 0.058, 0.039), (0.030, 0.076, 0.069), (0.072, 0.088, 0.083))),
}


def detailed(asset, *, recipe=None):
    if not asset.movable:
        raise ValueError("L1 requires a free body")
    if asset.specimen:
        from .fresh import specimen_info

        return specimen_info(asset.specimen).build(as_name=asset.name)
    from .collection import pans

    if asset.name in pans.PANS:
        return pans.detailed(asset)
    if asset.name in TURNINGS:
        return replace(asset, radial=TURNINGS[asset.name].radial)
    if asset.name in DRINKWARE:
        return DRINKWARE[asset.name].detailed(asset)
    proxy = next(p for p in asset.parts if p.collision)
    if len(proxy.size) == 3:
        return replace(asset, compound=True)
    if len(proxy.size) != 2:
        raise ValueError("Expected a cylindrical envelope or a box assembly")
    r, h = proxy.size
    if asset.name in TEXTURED:
        return replace(asset, radial=TEXTURED[asset.name].contact(r, h))
    if asset.name in VESSELS:
        return replace(asset, radial=vessel(VESSELS[asset.name][2]))
    if asset.name in BORES:
        return replace(asset, radial=tape_contact(asset.name, r, h))
    if asset.name in ("lime", "plum"):
        # Add side grasp annotations at the widest point of the stock profile.
        asset = replace(
            asset,
            sites=(
                Site("left_side", "skin", ("grasp",), (-1, 0, 2 * 0.39 / 0.926 - 1)),
                Site("right_side", "skin", ("grasp",), (1, 0, 2 * 0.39 / 0.926 - 1)),
            ),
        )
    spec = _VESSELS.get(asset.name, Radial(r, ((h, r, 0),)))
    recipe = recipe or RECIPES.get(asset.name)
    if recipe and recipe.family in OPEN:
        spec = vessel(recipe)
    if recipe and recipe.family in ("spools", "castors"):
        spec = spindle(recipe)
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
def _solid(spec, center, height, attachments=()):
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    vertices, faces = [], []
    theta = np.arange(spec.sides) * 2 * np.pi / spec.sides
    inner_scale = 1
    if not spec.foot:
        # Put a flat opposite each of the four expanding pins.
        theta += np.pi / spec.sides
        inner_scale = 1 / np.cos(np.pi / spec.sides)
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
    if spec.contoured:
        # One convex component. Internal caps between rings would introduce
        # artificial contact edges and double-count the ends in the inertia.
        n = spec.sides
        vertices.extend(ring(spec.foot, 0))
        faces.extend((0, j + 1, j) for j in range(1, n - 1))
        for z, r, _ in spec.sections:
            start = len(vertices) - n
            vertices.extend(ring(r, z))
            for j in range(n):
                a, b = start + j, start + (j + 1) % n
                faces.extend(((a, b, a + n), (b, b + n, a + n)))
        cap = len(vertices) - n
        faces.extend((cap, cap + j, cap + j + 1) for j in range(1, n - 1))
    elif spec.foot:
        loft(ring(spec.foot, 0), ring(r, z))
    last = None
    for z, outer, inner in spec.sections:
        if not inner:
            break
        a, b = ring(outer, z), ring(inner * inner_scale, z)
        current = np.stack((a, np.roll(a, -1, axis=0), np.roll(b, -1, axis=0), b), axis=1)
        if last is not None:
            for lo, hi in zip(last, current, strict=True):
                loft(lo, hi)
        last = current
    offset = np.subtract(center, (0, 0, height / 2))
    vertices = vertices + offset
    if attachments:
        extra, indices = _boxes(attachments)
        faces = np.vstack((faces, indices + len(vertices)))
        vertices = np.vstack((vertices, extra))
    return Solid(TriangleMesh(vertices, faces))


def body_frame(asset):
    """Return the principal frame in local asset coordinates and optional solid."""
    from .model import frame

    proxy = next(p for p in asset.parts if p.collision)
    if asset.compound and asset.specimen:
        from .produce_loft import solid as loft_solid

        solid = loft_solid(asset.specimen)
    elif asset.compound:
        from . import flatware
        from .collection import ladle_contact
        from .collection.contact import contact_parts

        solid = None
        if asset.name in flatware.PRESSED:
            solid = flatware.solid(asset)
        elif asset.name in ladle_contact.LADLES:
            solid = ladle_contact.solid(asset)
        if solid is None:
            solid = _box_union(
                tuple(
                    (piece.center, piece.size)
                    for p in asset.parts
                    if p.visible
                    for piece in contact_parts(asset.name, p)
                )
            )
    elif asset.radial is not None:
        solid = _solid(
            asset.radial,
            proxy.center,
            proxy.size[1],
            tuple((p.center, p.size) for p in asset.parts if p.name in asset.attachments),
        )
    else:
        return frame(proxy.center), None
    pose = frame(solid.center)
    pose[:3, :3] = solid.axes
    return pose, solid


def _difference(lo, hi, a, b):
    """Partition one box minus another into at most six disjoint slabs."""
    left, right = np.maximum(lo, a), np.minimum(hi, b)
    if np.any(right <= left):
        yield lo, hi
        return
    for i in range(3):
        if lo[i] < left[i]:
            end = hi.copy()
            end[i] = left[i]
            yield lo, end
            lo = lo.copy()
            lo[i] = left[i]
        if hi[i] > right[i]:
            start = lo.copy()
            start[i] = right[i]
            yield start, hi
            hi = hi.copy()
            hi[i] = right[i]


@lru_cache(maxsize=128)
def _box_union(parts):
    """Integrate only actual material, even where members overlap."""
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    return Solid(TriangleMesh(*_boxes(parts)))


def _boxes(parts):
    pieces = []
    for center, size in sorted(parts, key=lambda p: np.prod(p[1]), reverse=True):
        half = np.array(size) / 2
        # Align touching faces before cutting. Tiny roundoff slivers have no volume.
        todo = [(np.round(center - half, 12), np.round(center + half, 12))]
        for a, b in pieces:
            todo = [part for lo, hi in todo for part in _difference(lo, hi, a, b)]
            if not todo:
                break
        pieces.extend(todo)
    corners = np.array([(x, y, z) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)) for z in (0, 1)])
    faces = []
    for quad in (
        (0, 2, 4, 6),
        (1, 3, 5, 7),
        (0, 1, 3, 2),
        (2, 3, 5, 4),
        (4, 5, 7, 6),
        (6, 7, 1, 0),
    ):
        i, j, k, last = quad
        faces.extend(((i, j, k), (i, k, last)))
    vertices = np.vstack([lo + corners * (hi - lo) for lo, hi in pieces])
    indices = np.vstack([np.add(faces, 8 * i) for i in range(len(pieces))])
    return vertices, indices
