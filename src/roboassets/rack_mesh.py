"""Coated steel basket grids and molded silverware caddy, in part-local metres."""

from functools import lru_cache

import numpy as np

from .surfaces import _barrel
from .trim import _join


@lru_cache(maxsize=32)
def _rod(length, radius):
    return _barrel((radius, length), "z", radius * 0.72, 2, 10)


def _wire(a, b, radius=0.0022):
    delta = np.subtract(b, a)
    length = np.linalg.norm(delta)
    z = delta / length
    x = np.cross(z, (0, 1, 0) if abs(z[1]) < 0.9 else (1, 0, 0))
    x /= np.linalg.norm(x)
    basis = np.array([x, np.cross(z, x), z])
    verts, faces, normals = _rod(round(length, 7), radius)
    return verts @ basis + np.add(a, b) / 2, faces, normals @ basis


def _grid():
    for x in np.linspace(-0.252, 0.252, 25):
        yield _wire((x, -0.229, 0.0048), (x, 0.229, 0.0048))
    for y in np.linspace(-0.229, 0.229, 19):
        yield _wire((-0.262, y, 0.0006), (0.262, y, 0.0006))
    for x in (-0.231, -0.084, 0.084, 0.231):
        yield _wire((x, -0.229, -0.004), (x, 0.229, -0.004), 0.003)


def _side():
    for y in np.linspace(-0.229, 0.229, 19):
        yield _wire((0, y, -0.054), (0, y, 0.043))
    for z, r in ((0.043, 0.0035), (-0.006, 0.0025), (-0.053, 0.0025)):
        yield _wire((0, -0.231, z), (0, 0.231, z), r)


def _dividers(plates):
    # Two aligned rows of angled tines for plates, one low comb for glasses.
    h = 0.056 if plates else 0.031
    span = 0.179 if plates else 0.240
    for y in (-0.052, 0.052) if plates else (0,):
        yield _wire((-span, y, -h), (span, y, -h))
        for x in np.linspace(-span + 0.004, span - 0.022, 11 if plates else 9):
            tip = (x + 0.016, y, h - 0.004)
            yield _wire((x, y, -h), tip)
            yield _wire((tip[0] - 0.001, y, h - 0.011), (tip[0], y, h), 0.0028)


def _caddy():
    for x in np.linspace(-0.052, 0.052, 11):
        yield _wire((x, -0.071, -0.063), (x, 0.071, -0.063))
        for y in (-0.071, 0, 0.071):
            yield _wire((x, y, -0.063), (x, y, 0.022))
    for y in np.linspace(-0.071, 0.071, 15):
        for x in (-0.052, 0.052):
            yield _wire((x, y, -0.063), (x, y, 0.022))
    for z in np.linspace(-0.063, 0.022, 6):
        for x in (-0.052, 0.052):
            yield _wire((x, -0.071, z), (x, 0.071, z), 0.0026)
        for y in (-0.071, 0, 0.071):
            yield _wire((-0.052, y, z), (0.052, y, z), 0.0026)
    for x in (-0.04, 0.04):
        yield _wire((x, 0, 0.018), (x, 0, 0.060), 0.005)
    yield _wire((-0.045, 0, 0.060), (0.045, 0, 0.060), 0.006)


@lru_cache(maxsize=5)
def _shape(kind):
    if kind == "basket":
        return _join(_grid()), (0.534, 0.468, 0.014)
    if kind == "side":
        return _join(_side()), (0.01, 0.468, 0.094)
    if kind == "cutlery":
        return _join(_caddy()), (0.11, 0.147, 0.132)
    plates = kind == "plate_dividers"
    return _join(_dividers(plates)), (0.364, 0.132, 0.112) if plates else (0.486, 0.032, 0.062)


def baskets(asset):
    if not any(p.name == "cutlery" for p in asset.parts):
        return {}  # Keep archived recipes unchanged.
    result = {}
    for p in asset.parts:
        kind = p.name.split("_")[0] if p.name.startswith(("basket_", "side_")) else p.name
        if kind in {"basket", "side", "plate_dividers", "cup_guides", "cutlery"}:
            (v, f, n), size = _shape(kind)
            scale = np.divide(p.size, size)
            normal = n / scale
            result[p.name] = (
                v * scale,
                f,
                normal / np.linalg.norm(normal, axis=1, keepdims=True),
                p.finish,
            )
    return result
