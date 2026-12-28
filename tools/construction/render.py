"""Orthographic CPU rasterizer for the construction gallery."""

import io
import math

import numpy as np
from numba import njit
from PIL import Image


@njit(cache=True)
def smooth(vertices, ids, count):
    # Share normals only across shallow edges. Keep moulded corners sharp.
    head = np.full(count, -1, np.int32)
    prev = np.empty(len(ids), np.int32)
    for i, k in enumerate(ids):
        prev[i] = head[k]
        head[k] = i
    faces = np.empty((len(vertices), 3), np.float32)
    for i, t in enumerate(vertices):
        a, b, c = t[1, 0] - t[0, 0], t[1, 1] - t[0, 1], t[1, 2] - t[0, 2]
        d, e, f = t[2, 0] - t[0, 0], t[2, 1] - t[0, 1], t[2, 2] - t[0, 2]
        x, y, z = b * f - c * e, c * d - a * f, a * e - b * d
        length = math.sqrt(x * x + y * y + z * z)
        faces[i, 0], faces[i, 1], faces[i, 2] = x / length, y / length, z / length
    normals = np.empty((len(ids), 3), np.float32)
    for i, k in enumerate(ids):
        j = head[k]
        n = faces[i // 3]
        x = y = z = 0.0
        while j != -1:
            f = faces[j // 3]
            if n[0] * f[0] + n[1] * f[1] + n[2] * f[2] > 0.76:
                x += f[0]
                y += f[1]
                z += f[2]
            j = prev[j]
        length = math.sqrt(x * x + y * y + z * z)
        normals[i, 0], normals[i, 1], normals[i, 2] = x / length, y / length, z / length
    return normals


@njit(cache=True)
def paint(screen, normals, rgb, uv=None, atlas=None):
    depth = np.full((720, 960), -1e6, np.float32)
    light = np.zeros((720, 960, 2), np.float32)
    color = np.empty((720, 960, 3), np.uint8)
    for i, t in enumerate(screen):
        x, y, z = t[0]
        a, b, c = t[1] - t[0]
        d, e, f = t[2] - t[0]
        det = a * e - b * d
        if abs(det) < 1.0e-6:
            continue
        for iy in range(
            max(0, math.ceil(min(y, y + b, y + e))), min(720, math.floor(max(y, y + b, y + e)) + 1)
        ):
            for ix in range(
                max(0, math.ceil(min(x, x + a, x + d))),
                min(960, math.floor(max(x, x + a, x + d)) + 1),
            ):
                u = ((ix - x) * e - (iy - y) * d) / det
                v = ((iy - y) * a - (ix - x) * b) / det
                if u < 0 or v < 0 or u + v > 1:
                    continue
                dist = z + u * c + v * f
                if dist <= depth[iy, ix]:
                    continue
                if uv is not None and atlas is not None:
                    tx = 0
                    ty = 0
                    if uv[i, 0, 2] >= 0:
                        tx = int(
                            ((1 - u - v) * uv[i, 0, 0] + u * uv[i, 1, 0] + v * uv[i, 2, 0])
                            % 1
                            * uv[i, 0, 3]
                        )
                        ty = int(uv[i, 0, 2]) + int(
                            (1 - ((1 - u - v) * uv[i, 0, 1] + u * uv[i, 1, 1] + v * uv[i, 2, 1]))
                            % 1
                            * uv[i, 0, 4]
                        )
                    for k in range(3):
                        shade = (
                            (1 - u - v) * uv[i, 0, 5 + k]
                            + u * uv[i, 1, 5 + k]
                            + v * uv[i, 2, 5 + k]
                        )
                        if uv[i, 0, 2] >= 0:
                            shade *= atlas[ty, tx, k] / 255
                        color[iy, ix, k] = min(255, max(0, shade))
                depth[iy, ix] = dist
                n = normals[i]
                nx = (1 - u - v) * n[0, 0] + u * n[1, 0] + v * n[2, 0]
                ny = (1 - u - v) * n[0, 1] + u * n[1, 1] + v * n[2, 1]
                nz = (1 - u - v) * n[0, 2] + u * n[1, 2] + v * n[2, 2]
                inv = (1 if nz >= 0 else -1) / math.sqrt(nx * nx + ny * ny + nz * nz + 1.0e-9)
                nx *= inv
                ny *= inv
                nz *= inv
                key = max(0.0, -0.47 * nx - 0.72 * ny + 0.5 * nz)
                fill = max(0.0, 0.93 * nx - 0.36 * ny + 0.08 * nz)
                spec = max(0.0, -0.276 * nx - 0.418 * ny + 0.865 * nz) ** 42
                light[iy, ix, 0] = 0.58 + 0.5 * key + 0.25 * fill - 0.09 * ny
                light[iy, ix, 1] = 8 + 78 * spec + 40 * (1 - nz) ** 4 + 26 * fill**8
    result = np.zeros((720, 960, 4), np.uint8)
    for iy in range(720):
        for ix in range(960):
            z = depth[iy, ix]
            if z < -1e5:
                continue
            occlusion = 0.0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                for radius in (3, 9, 23, 45):
                    u = ix + radius * dx
                    v = iy + radius * dy
                    if 0 <= u < 960 and 0 <= v < 720:
                        diff = depth[v, u] - z
                        if radius * 0.9 < diff < radius * 12 + 25:
                            occlusion += min(1.0, diff / (radius * 2.5)) * 0.024
            for k in range(3):
                result[iy, ix, k] = min(
                    255,
                    (
                        (rgb[k] if uv is None else color[iy, ix, k]) * light[iy, ix, 0]
                        + light[iy, ix, 1]
                    )
                    * (1 - occlusion),
                )
            result[iy, ix, 3] = 255
    return result


def preview(vertices, normals, color, uv=None, atlas=None, angle=None):
    flat = vertices.reshape(-1, 3)
    # Face the longer horizontal dimension toward the camera.
    if angle is None:
        angle = 0.58 if np.ptp(flat[:, 0]) >= np.ptp(flat[:, 1]) else 1.03
    c, s = np.cos(angle), np.sin(angle)
    h = 0.55
    up = np.sqrt(1 - h * h)
    basis = np.array([[c, s, 0], [s * h, -c * h, -up], [s * up, -c * up, h]], "f")
    projected = flat @ basis.T
    projected -= (projected.max(0) + projected.min(0)) / 2
    projected *= min(838 / np.ptp(projected[:, 0]), 610 / np.ptp(projected[:, 1]))
    projected += [480, 360, 0]
    rgba = paint(
        projected.reshape(-1, 3, 3),
        (normals @ basis.T).reshape(-1, 3, 3),
        np.asarray(color),
        uv,
        atlas,
    )
    img = Image.fromarray(rgba).resize((480, 360), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="WEBP", quality=90, method=3)
    return buf.getvalue()
