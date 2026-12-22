"""Flat-lying kitchen knives. Published lengths and widths in mm, other values estimated."""

from dataclasses import dataclass

import numpy as np

from .model import Asset, Finish, Part, Site

_STEEL = Finish((205, 209, 211), 0.29, 1)
_RESIN = Finish((34, 32, 32), 0.34)
_LENGTH = 203.2
_HALF = 9.2


@dataclass(frozen=True)
class Knife:
    handle: float
    width: float
    grams: int
    serrated: bool = False

    def build(self, name, finish=None):
        # Local X starts where the bolster meets the heel. Centre the full footprint.
        length = _LENGTH + self.handle
        x0 = self.handle - length / 2
        y0 = self.width / 2 - 12
        parts = [
            Part(
                "proxy",
                (0, 0, _HALF / 1000),
                (length / 1000, self.width / 1000, 2 * _HALF / 1000),
                _STEEL,
                "body",
                self.grams / 1000,
                visible=False,
            )
        ]

        def box(label, x, y, z, w, d, h, coat, edge, axis=None):
            parts.append(
                Part(
                    label,
                    ((x + x0) / 1000, (y + y0) / 1000, (z + _HALF) / 1000),
                    (w / 1000, d / 1000, h / 1000),
                    coat,
                    "body",
                    collision=False,
                    bevel=edge / 1000,
                    round_axis=axis,
                )
            )

        box("blade", _LENGTH / 2, -y0, 0, _LENGTH, self.width, 3.4, _STEEL, 0.45)
        box("bolster", -7, -y0, 0, 14, self.width, 17.8, _STEEL, 2)
        span = self.handle - 14
        middle = -14 - span / 2
        box("tang", middle, -1, 0, span, 24, 3.4, _STEEL, 0.6)
        for side, sign in (("upper", 1), ("lower", -1)):
            box(side, middle, -1, sign * 5.35, span, 24, 7.3, finish or _RESIN, 3)
        for i, t in enumerate((0.15, 0.50, 0.85)):
            box(f"rivet_{i}", -self.handle + span * t, 0, 0, 5.8, 5.8, 2 * _HALF, _STEEL, 0.19, "z")
        sites = tuple(
            Site(label, "tang", ("grasp",), (0, (1 + y) / 12, 0))
            for label, y in (("left_side", -9.5), ("right_side", 10.5))
        )
        return Asset(name, parts, sites=sites)


KNIVES = {
    "classic_chef_knife": Knife(114.3, 48.26, 245),
    "classic_bread_knife": Knife(109.22, 25.4, 166, True),
}


def _loft(x, y, z):
    """Join clockwise YZ rings along X. Cap both ends with independent flat normals."""
    import trimesh as tm

    x, y, z = np.broadcast_arrays(x[:, None], y, z)
    points = np.stack((x, y, z), axis=-1)
    n = y.shape[1]
    grid = np.arange(y.size).reshape(y.shape)
    a = grid[:-1]
    b = np.roll(a, -1, axis=1)
    faces = np.stack((a, a + n, b, b, a + n, b + n), axis=-1).reshape(-1, 3)
    # Central differences avoid shading ripples where stations are unevenly spaced.
    along = np.gradient(points, x[:, 0], axis=0)
    around = np.roll(points, -1, axis=1) - np.roll(points, 1, axis=1)
    normals = np.cross(along, around).reshape(-1, 3)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    vertices = points.reshape(-1, 3)
    for ring, sign in ((points[0], -1), (points[-1], 1)):
        ids = len(vertices) + np.arange(n)
        end = np.c_[ids, np.roll(ids, -1), np.full(n, ids[-1] + 1)]
        faces = np.vstack((faces, end if sign < 0 else end[:, ::-1]))
        vertices = np.vstack((vertices, ring, ring.mean(axis=0)))
        normals = np.vstack((normals, np.tile([sign, 0, 0], (n + 1, 1))))
    vertices -= (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    return tm.Trimesh(vertices=vertices / 1000, faces=faces, vertex_normals=normals, process=False)


def _blade(spec):
    # Sample the scallops exactly at each tooth tip and along the concave cutting edge.
    if spec.serrated:
        x = np.r_[np.linspace(0, 192, 32 * 12 + 1), np.linspace(192.2, _LENGTH, 56)]
        t = np.minimum(x, 192) % 6 / 6
        low = 12 - spec.width + 4.8 * t * (1 - t) + 0.38 * (x / _LENGTH) ** 3
        low += 13 * (1 - np.sqrt(1 - (np.maximum(x - 192, 0) / (_LENGTH - 192)) ** 2))
        high = (
            12
            - 0.8 * (x / _LENGTH) ** 3
            - 10.9 * (1 - np.sqrt(1 - (np.maximum(x - 197, 0) / (_LENGTH - 197)) ** 2))
        )
    else:
        x = np.linspace(0, _LENGTH, 165)
        t = x / _LENGTH
        low = 12 - spec.width + 0.15 * t + 32 * t**3.45
        high = 12 - 15.7 * t**3
    span = high - low
    thickness = 1.7 - 1.54 * (x / _LENGTH) ** 1.65
    edge = np.minimum(1.1, span * 0.15)
    top = np.minimum(0.18, span * 0.08)
    y = np.array([low, low + 0.92 * edge, low + edge, high - 2 * top, high - top, high]).T
    z = np.array(
        [
            np.full_like(x, 0.025),
            thickness * 0.21,
            thickness * 0.22,
            thickness * 0.995,
            thickness,
            thickness * 0.88,
        ]
    ).T
    return _loft(x, np.c_[y, y[:, ::-1]], np.c_[z, -z[:, ::-1]])


def _rounded(x, low, high, half, corner, *, scale=None):
    # Rounded rectangular sections, including the two thin scales either side of the tang.
    theta = (np.arange(4)[:, None] * np.pi / 2 + np.linspace(0, np.pi / 2, 9)).ravel()
    sy = np.repeat([-1, 1, 1, -1], 9)
    sz = np.repeat([1, 1, -1, -1], 9)
    r = np.broadcast_to(corner, x.shape)[:, None]
    if scale:
        # Retain a flush joint at the steel tang. Only the outside gets a large radius.
        r = np.where(sz == (1 if scale == "upper" else -1), r, 0.22)
    y = np.where(sy < 0, low[:, None] + r, high[:, None] - r) - r * np.cos(theta)
    z = (np.broadcast_to(half, x.shape)[:, None] - r) * sz + r * np.sin(theta)
    return _loft(x, y, z)


def _handle(spec, part):
    if part == "bolster":
        x = np.array([-14, -13.6, -12, -10, -8, -6, -4, -2, -1, 0])
        half = np.array([8.7, 8.9, 8.9, 8.55, 7.6, 6, 4.2, 2.7, 2.15, 1.7])
        low = -10 - (spec.width - 22) * np.array([0, 0, 0, 0.03, 0.11, 0.38, 0.88, 0.99, 1, 1])
        high = np.array([11, 11.2, 11.5, 11.8, 11.9, 12, 12, 12, 12, 12])
        return _rounded(x, low, high, half, half * 0.77)
    t = np.array(
        [
            0,
            0.002,
            0.006,
            0.012,
            0.025,
            0.04,
            0.06,
            0.09,
            0.12,
            0.16,
            0.21,
            0.30,
            0.40,
            0.5,
            0.60,
            0.72,
            0.82,
            0.94,
            0.99,
            1,
        ]
    )
    x = t * (spec.handle - 14)
    low = np.array(
        [
            -7,
            -9,
            -10.5,
            -11.6,
            -12.6,
            -13,
            -12.8,
            -11.8,
            -10.5,
            -9.4,
            -8.8,
            -8.8,
            -9.1,
            -9.5,
            -9.85,
            -10,
            -10,
            -10,
            -10,
            -10,
        ]
    )
    high = np.array(
        [
            6,
            7.2,
            8.4,
            9.2,
            9.9,
            10.4,
            10.75,
            10.94,
            11,
            11,
            10.92,
            10.75,
            10.6,
            10.5,
            10.5,
            10.6,
            10.75,
            10.94,
            11,
            11,
        ]
    )
    if part == "tang":
        return _rounded(x, low, high, 1.7, 0.14)
    half = np.interp(
        t, [0, 0.01, 0.025, 0.05, 0.08, 0.99, 1], [1.7, 2.7, 3.32, 3.58, 3.65, 3.65, 3.53]
    )
    return _rounded(x, low, high, half, half * 1.38, scale=part)


def _material(part):
    """Brushing follows the grind across the blade and the polish along the bolster."""
    import trimesh as tm
    from PIL import Image, ImageDraw, ImageFont

    from .surface_maps import _pixels

    blade = part.name == "blade"
    steel = part.finish.metal > 0.5
    w, h = (2048, 512 if part.size[1] > 0.03 else 256) if blade else (512, 128)
    rng = np.random.default_rng(715)
    grain = rng.normal(size=(h, w))
    if steel:
        field = rng.normal(size=(10, w) if blade else (h, 10)).astype("f")
        brush = np.asarray(Image.fromarray(field).resize((w, h), Image.Resampling.BICUBIC))
        brush = brush * (0.44 if blade else 0.15)
        relief = 0.024 * brush + 0.004 * grain
        tint = 1 + 0.022 * brush + 0.009 * grain
        rough = part.finish.roughness + 0.035 * brush + 0.016 * grain
    else:
        relief = 0.014 * grain
        tint = 1 + 0.045 * grain
        rough = part.finish.roughness + 0.027 * grain
    if blade:
        # An original maker's mark on one face, with a duller finish in the etch.
        label = Image.new("L", (w, h))
        draw = ImageDraw.Draw(label)
        draw.text((95, 54), "ROBOASSETS", font=ImageFont.load_default(size=32), fill=255)
        draw.line((96, 94, 296, 94), fill=200, width=2)
        kind = "CHEF" if h == 512 else "BREAD"
        draw.text((96, 101), f"{kind}   /   8 IN", font=ImageFont.load_default(size=19), fill=255)
        etched = np.asarray(label) / 255
        tint *= 1 - 0.65 * etched
        rough += 0.29 * etched
        relief -= 0.12 * etched
    dv, du = np.gradient(relief)
    normal = np.stack((-du, dv, np.ones_like(du)), axis=-1)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    return tm.visual.material.PBRMaterial(
        name=part.name,
        baseColorTexture=_pixels(tint[..., None] * part.finish.rgb),
        normalTexture=_pixels(127.5 * (normal + 1)),
        metallicRoughnessTexture=_pixels(
            np.stack((np.ones_like(rough), rough, np.ones_like(rough)), axis=-1) * 255
        ),
        metallicFactor=part.finish.metal,
        roughnessFactor=1.0,
    )


def knife_mesh(name, part):
    spec = KNIVES[name]
    mesh = _blade(spec) if part.name == "blade" else _handle(spec, part.name)
    # Project the broad faces in the direction of the grind.
    uv = mesh.vertices[:, :2] / np.array(part.size[:2]) + 0.5
    if part.name == "blade":
        underside = mesh.vertices[:, 2] < 0
        uv[underside, 0] = 0.2 + 0.8 * uv[underside, 0]
    return mesh, _material(part), np.clip(uv, 0, 1)
