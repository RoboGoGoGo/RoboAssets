"""Shared collision and release compatibility for modeled kitchen tools."""

from functools import lru_cache

import numpy as np

from . import pizza_wheels
from .cheese_planes import FRANMARA, KONCIS, PLANES
from .dough_whisk import VARDAGEN as DOUGH_WHISK
from .green_peeler import UPPFYLLD as GREEN_PEELER
from .infuser import IDEALISK as TEA_INFUSER
from .koncis_press import KONCIS as GARLIC_PRESS
from .ladles import LADLES
from .locking_tongs import OXO as LOCKING_TONGS
from .oxo_press import OXO as OXO_PRESS
from .peeler import VARDAGEN as POTATO_PEELER
from .peelers import PEELERS
from .scoops import IDEALISK, SCOOPS, UPPFYLLD
from .serving_tongs import TILLAMPAD
from .swivel_peeler import OXO as SWIVEL_PEELER
from .tongs import TONGS
from .vardefull import VARDEFULL
from .whisks import WHISKS
from .y_peeler import OXO as Y_PEELER

GRIP_POSITIVE_Y = frozenset(LADLES) | set(SCOOPS)
WHISK_TOOLS = frozenset(WHISKS) | {DOUGH_WHISK}
TOOLS = (
    GRIP_POSITIVE_Y
    | frozenset(PLANES)
    | frozenset(pizza_wheels.WHEELS)
    | WHISK_TOOLS
    | frozenset(PEELERS)
    | {TEA_INFUSER, GARLIC_PRESS, OXO_PRESS}
    | set(TONGS)
)


def is_recorded(asset):
    """Recognize the tube stems in the original catalog and pinned recipes."""
    if asset.name not in TOOLS:
        return False
    stem = {KONCIS: "tube_1", TILLAMPAD: "tube_0"}.get(asset.name, "tube_2")
    return any(p.name == stem for p in asset.parts)


@lru_cache(maxsize=16)
def recorded(name):
    from . import ladles

    if name == pizza_wheels.UPPFYLLD:
        from . import ikea

        old = ikea.Variant(
            "cooking_tools",
            "kitchen",
            pizza_wheels.HAVSTULPAN,
            178.0,
            43.149,
            396.085,
            48,
            "efefeb",
        )
        return ikea.fit(old, recorded(old.basis))
    if name in (VARDEFULL, GREEN_PEELER):
        from . import ikea

        size = (
            (23.249, 178, 23.249, 48, "2e2d2f")
            if name == VARDEFULL
            else (13.536, 102, 13.536, 24, "33aa73")
        )
        old = ikea.Variant("kitchen_essentials", "kitchen", SWIVEL_PEELER, *size)
        return ikea.fit(old, recorded(old.basis))
    if name == OXO_PRESS:
        from . import kitchen
        from .parts import Model

        m = Model()
        kitchen.build(m, "garlic_press")
        return m
    if name == GARLIC_PRESS:
        from . import ikea, recipe

        old = ikea.Variant(
            "cook_and_serve",
            "kitchen",
            "pbr_citronhaj_spice_mill",
            159.0,
            121.5,
            362.25,
            121,
            "steel",
        )
        return ikea.fit(old, recipe(old.basis))
    if name == TEA_INFUSER:
        from . import ikea

        old = ikea.Variant(
            "bake_and_prep", "kitchen", DOUGH_WHISK, 152, 37.764, 411.155, 24, "steel"
        )
        return ikea.fit(old, recorded(old.basis))
    if name == POTATO_PEELER:
        from . import ikea
        from .whisks import KONCIS as KONCIS_WHISK

        old = ikea.Variant(
            "bake_and_prep", "kitchen", KONCIS_WHISK, 178, 154.837, 685.12, 48, "a3a2a1"
        )
        return ikea.fit(old, recorded(old.basis))
    if name in (TILLAMPAD, pizza_wheels.HAVSTULPAN):
        from . import utensils
        from .objects200 import MASS
        from .parts import Model

        m = Model()
        key = name.removeprefix("pbr_")
        utensils.build(m, key)
        m.mass = MASS[key]
        return m
    if name in WHISK_TOOLS or name in (SWIVEL_PEELER, LOCKING_TONGS):
        from . import baking, kitchen
        from .objects200 import MASS
        from .parts import Model

        m = Model()
        key = name.removeprefix("pbr_")
        if key in ("balloon_whisk", "swivel_peeler", "serving_tongs"):
            kitchen.build(m, key)
        else:
            baking.build(m, key)
            m.mass = MASS[key]
        return m
    if name == KONCIS:
        from . import baking
        from .parts import Model

        m = Model()
        baking.build(m, "koncis_cheese_plane")
        m.mass = 50
        return m
    if name in LADLES or name == IDEALISK:
        return ladles.recorded(name)
    if name == UPPFYLLD:
        from . import ikea, recipe

        v = ikea.Variant(
            "cooking_tools",
            "kitchen",
            "pbr_knorrhane_cooking_spoon",
            32.177,
            178.0,
            43.328,
            48,
            "91baba",
        )
        return ikea.fit(v, recipe(v.basis))
    raise KeyError(name)


def recorded_asset(name, *, reference=False):
    """Rebuild an earlier grip definition only for exact checksum comparison."""
    if name in (Y_PEELER, pizza_wheels.OXO):
        from ..consumer import PREVIOUS_PRODUCTS

        return PREVIOUS_PRODUCTS[name].build(name)
    if name == FRANMARA:
        from dataclasses import replace

        from ..inventory import _collection
        from ..model import Site

        old = _collection("implements", previous=True)[name].build(name)
        if reference:
            sites = (Site("grip", "body_0", ("grasp", "lift")), Site("blade", "body_6", ("slide",)))
            old = replace(old, sites=sites)
        return old
    return recorded(name).asset(name)


def _blocks(name):
    if name in pizza_wheels.WHEELS:
        yield from pizza_wheels.blocks(name)
    elif name == OXO_PRESS:
        from .oxo_press import blocks

        yield from blocks()
    elif name == GARLIC_PRESS:
        from .koncis_press import blocks

        yield from blocks()
    elif name in TONGS:
        yield from TONGS[name].blocks()
    elif name in PEELERS:
        yield from PEELERS[name].blocks()
    elif name == TEA_INFUSER:
        from .infuser import blocks

        yield from blocks()
    elif name == DOUGH_WHISK:
        from .dough_whisk import blocks

        yield from blocks()
    elif name in WHISKS:
        from .whisks import blocks

        yield from blocks(name)
    elif name in PLANES:
        from .cheese_planes import blocks

        yield from blocks(name)
    elif name in SCOOPS:
        from .scoop_contact import blocks

        yield from blocks(name)
    else:
        from .ladle_contact import _blocks as ladle_blocks

        yield from ladle_blocks(LADLES[name])


def _faces(n):
    i = np.arange(n)
    j = (i + 1) % n
    side = np.vstack([np.c_[i, j, j + n], np.c_[i, j + n, i + n]])
    base = np.array([[0, k, k + 1] for k in range(1, n - 1)])
    return np.vstack([side, base[:, ::-1], base + n])


def _prism_faces(p):
    """Use the outward diagonal if a wall bends between two planar layers."""
    n = len(p) // 2
    f = _faces(n)
    for i in range(n):
        j = (i + 1) % n
        # The next vertex of the same end face is always inside the prism.
        a, b, c = p[f[i]]
        normal = np.cross(b - a, c - a)
        if ((p[i + n] - a) @ normal) * ((p[(j + 1) % n] - a) @ normal) < 0:
            f[i] = [i, j, i + n]
            f[i + n] = [j, j + n, i + n]
    return f


@lru_cache(maxsize=8)
def contact_mesh(name):
    """One closed, outward-facing mesh per convex patch, in asset coordinates."""
    vertices = []
    triangles = []
    start = 0
    for pts, _ in _blocks(name):
        faces = (
            _prism_faces(pts)
            if name in TONGS
            or name in pizza_wheels.WHEELS
            or name == OXO_PRESS
            or (name in PEELERS and (name != POTATO_PEELER or len(pts) == 6))
            else _faces(len(pts) // 2)
        )
        # Left and right of the eye are mirror images.
        a, b, c = pts[faces[0]]
        if np.dot(np.cross(b - a, c - a), a - pts.mean(axis=0)) < 0:
            faces = faces[:, ::-1]
        vertices.append(pts)
        triangles.append(faces + start)
        start += len(pts)
    return np.vstack(vertices) * 0.001, np.vstack(triangles)


def portable(asset, factor):
    """Section boxes for primitive-only formats. Leave the mouth and eye open."""
    from ..model import Part

    proxy = asset.parts[0]
    for i, (block, index) in enumerate(_blocks(asset.name)):
        lo = block.min(axis=0) * (0.001 * factor)
        hi = block.max(axis=0) * (0.001 * factor)
        yield Part(
            f"section_{i}",
            (hi + lo) / 2,
            hi - lo,
            asset.parts[index + 1].finish,
            friction=proxy.friction,
        )


def shells(asset):
    """Part-local visual triangles for untextured MJCF export."""
    from . import recipe
    from .visual import surface_arrays

    factor = scale(asset)
    if factor is None:
        return {}
    result = {}
    for p, shape in zip(
        (p for p in asset.parts if p.visible), recipe(asset.name).shapes, strict=True
    ):
        v, f, n = surface_arrays(shape)
        result[p.name] = (v * factor, f, n, p.finish)
    return result


@lru_cache(maxsize=24)
def scale(asset):
    """Restrict the contact mesh to this revision and uniformly scaled copies."""
    from . import recipe

    if asset.name not in TOOLS:
        return None
    if asset.name in pizza_wheels.WHEELS and asset.joints:
        return 1.0 if asset == pizza_wheels.rolling_rig(asset.name) else None
    if asset.name == OXO_PRESS and asset.joints:
        from .oxo_press import press_rig

        return 1.0 if asset == press_rig() else None
    if asset.behavior == "locking_tongs":
        return 1.0 if asset == TONGS[asset.name].squeeze_rig() else None
    if asset.behavior == "garlic_press":
        from .koncis_press import press_rig

        return 1.0 if asset == press_rig() else None
    if asset.behavior == "infuser":
        from .infuser import squeeze_rig

        return 1.0 if asset == squeeze_rig() else None
    if asset.behavior == "swivel":
        peeler = PEELERS.get(asset.name)
        return 1.0 if peeler and asset == peeler.swivel_rig() else None
    if asset.behavior == "ejector":
        from .scoops import release_rig

        return 1.0 if asset == release_rig() else None
    current = recipe(asset.name).asset(asset.name)
    if tuple(p.name for p in current.parts) != tuple(p.name for p in asset.parts):
        return None
    scale = asset.parts[0].size[1] / current.parts[0].size[1]
    if any(
        not np.allclose(np.r_[p.center, p.size] * scale, np.r_[q.center, q.size], atol=2e-8, rtol=0)
        for p, q in zip(current.parts, asset.parts, strict=True)
    ):
        return None
    return scale


@lru_cache(maxsize=8)
def solid(asset):
    from robophysics.mesh import TriangleMesh
    from robophysics.solid import Solid

    factor = scale(asset)
    if factor is None:
        return None
    vertices, faces = contact_mesh(asset.name)
    return Solid(TriangleMesh(vertices * factor, faces))
