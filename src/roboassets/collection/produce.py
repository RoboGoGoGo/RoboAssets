"""Continuous skins with registered color, relief and silhouettes for groceries."""

from functools import lru_cache

import numpy as np
from numpy import cos, pi, sin


def _folds(u, a):
    # The dough winds at a slight angle to the pastry's curved centreline.
    rolled = 4.65 * u + 0.15 * sin(a + u * 1.4) + 0.025 * sin(7 * a + 5 * u) + 0.04 * sin(3 * a)
    return np.abs(sin(pi * rolled))


def _scores(u, a):
    return (
        np.exp(-((sin(pi * (3.85 * u + 0.27 * cos(a))) / 0.46) ** 2)) * np.maximum(0, sin(a)) ** 3
    )


def _kernels(u, a):
    row = 8 * a + 0.55 * sin(4 * u)
    tier = 14 * pi * u + 0.5 * sin(6 * a + 3 * u)
    return (abs(cos(row) * cos(tier))) ** 0.38


def _eyes(u, a):
    return (0.5 + 0.5 * cos(5 * a + 14 * u + 0.16 * sin(11 * a))) * (
        0.5 + 0.5 * cos(8 * a - 16 * u)
    )


def _surface(key, u, a):
    arc = (1 - u * u).clip(0)
    x, y, z = u, 0, 0
    if key == "coconut":
        r = (0.016 + arc**0.44) * (
            1 + 0.053 * cos(3 * a + 0.14 * u) + 0.012 * cos(13 * a + 2 * u) - 0.06 * u
        )
    elif key == "dragon_fruit":
        r = (0.025 + arc**0.53) * (1 - 0.08 * u + 0.033 * cos(7 * a - u))
    elif key == "whole_fish":
        r = 0.014 + arc**0.51 * (1 - 0.34 * u - 0.44 * np.exp(-(((u - 0.84) / 0.17) ** 2)))
        y = 0.055 * sin(4 * u)
    elif key == "sweet_corn":
        r = (1 - 0.11 * u - 0.17 * abs(u) ** 6) * (0.845 + 0.155 * _kernels(u, a))
        r *= 1 - 0.65 * np.maximum(0, u - 0.95) * 18
    elif key == "pineapple":
        r = (0.1 + (1 - u**4) ** 0.31) * (0.91 + 0.09 * _eyes(u, a) ** 0.32)
    elif key in ("broccoli", "cauliflower"):
        branch = np.sin(7 * a + 4 * u) + np.cos(5 * a - 7 * u) + 0.65 * np.cos(14 * a + 11 * u)
        r = 0.03 + arc**0.48 * (0.94 + 0.17 * u + 0.09 * branch + 0.04 * np.sin(19 * a + 24 * u))
        x = x + arc * (0.067 * branch + 0.035 * np.sin(18 * a + 21 * u))
    elif key == "beef_steak":
        r = 0.04 + arc**0.39 * (0.9 - 0.19 * u + 0.09 * cos(6 * u) + 0.045 * sin(13 * u))
        y = 0.16 * sin(3 * u) + r * np.sign(cos(a)) * abs(cos(a)) ** 0.45
        z = (0.06 + arc**0.18) * np.sign(sin(a)) * abs(sin(a)) ** 0.28 + 0.045 * cos(8 * u + 2 * a)
        return x, y, z
    elif key == "croissant":
        r = (0.11 + 0.89 * arc**1.5) * (0.75 + 0.25 * _folds(u, a) ** 0.55)
        r *= 1 + 0.026 * sin(11 * a + 13 * u) + 0.014 * sin(27 * a - 8 * u)
        y = -1.67 * u * u
        z = -0.62 * abs(u) ** 1.65 + 0.04 * sin(12 * u)
    elif key == "baguette":
        r = (1 - abs(u) ** 8) ** 0.45 + 0.04
        r *= 1 + 0.025 * sin(13 * u + 3 * a) + 0.017 * cos(15 * a) + 0.02 * sin(29 * u)
        r += 0.07 * _scores(u + 0.035, a) - 0.14 * _scores(u, a)
        z = 0.04 * sin(6 * u)
    elif key == "banana":
        r = np.interp(
            u,
            [-1, -0.95, -0.77, -0.42, 0.25, 0.67, 0.79, 0.86, 0.97, 1],
            [0.22, 0.61, 0.87, 0.98, 1, 0.88, 0.61, 0.32, 0.25, 0.34],
        )
        r *= 1 + 0.053 * cos(5 * a + u)
        z = 2.16 * u**2 + 0.34 * u + 0.44 * np.maximum(0, u - 0.82)
        y = 0.28 * sin(3 * u)
    elif key == "mango":
        r = 0.025 + arc**0.52 * (1 + 0.18 * u + 0.035 * cos(3 * a + u))
        y = 0.35 * u + 0.09 * cos(u * 4)
        z = -0.07 * cos(5 * u) + 0.12 * u
    elif key == "carrot":
        r = np.interp(
            u,
            [-1, -0.9, -0.64, -0.25, 0.38, 0.78, 0.91, 0.975, 1],
            [0.045, 0.15, 0.37, 0.64, 0.9, 1, 0.99, 0.83, 0.32],
        )
        r *= 1 + 0.032 * cos(6 * a + 2 * u) + 0.012 * cos(109 * u + 3 * sin(a))
        y = 0.13 * sin(5 * u)
    elif key == "cucumber":
        r = 0.095 + (1 - u**8) ** 0.43 * (0.93 + 0.05 * cos(6 * u) + 0.035 * sin(9 * a + 3 * u))
        y = 0.43 * cos(2 * u)
    elif key in ("potato", "sweet_potato"):
        sweet = key == "sweet_potato"
        r = 0.03 + arc ** (0.72 if sweet else 0.41)
        r *= (
            1 + 0.062 * sin(4 * a + 2 * u) + 0.042 * sin(3 * a + 7 * u) + 0.034 * cos(5 * a - 8 * u)
        )
        z = 0.09 * sin(4 * u)
        y = (0.28 if sweet else 0.08) * cos(4 * u)
    elif key == "bell_pepper":
        r = (0.018 + arc**0.26) * (1 + 0.12 * u - 0.19 * ((1 + cos(4 * a + 0.36 * u)) / 2) ** 4)
        x = u * (1 - 0.23 * np.exp(-11 * r * r))
    elif key == "pumpkin":
        r = (0.028 + arc**0.36) * (1 - 0.115 * ((1 + cos(12 * a + 0.23 * u)) / 2) ** 3)
        x = u * (1 - 0.25 * np.exp(-9 * r * r))
    else:
        raise ValueError(key)
    y = y + r * cos(a)
    z = z + r * sin(a)
    if key in ("croissant", "baguette"):
        z = np.where(z < -0.72, -0.72 + 0.27 * (z + 0.72), z)
    if key in (
        "coconut",
        "dragon_fruit",
        "mango",
        "bell_pepper",
        "pumpkin",
        "sweet_corn",
        "pineapple",
        "broccoli",
        "cauliflower",
    ):
        return y, z, x
    return x, y, z


@lru_cache(maxsize=12)
def _skin(key):
    from PIL import Image

    rng = np.random.default_rng(801 + sum(map(ord, key)))
    w, h = 1024, 512
    u = np.linspace(-1, 1, w)[None, :]
    a = np.linspace(2 * pi, 0, h)[:, None]

    def noise(nx, ny):
        # Wrap around the stem axis to avoid a vertical join in the pigment.
        rows = rng.standard_normal((ny, nx)).astype("f")
        return np.asarray(
            Image.fromarray(np.pad(rows, 2, mode="wrap")).resize(
                (w, h), Image.Resampling.BICUBIC, box=(2, 2, nx + 2, ny + 2)
            )
        )

    cloud = noise(11, 9)
    rough = noise(109, 85)
    pore = noise(368, 201)
    fine = noise(w, h)

    def mix(low, high, t):
        return np.array(low) + np.clip(t, 0, 1)[:, :, None] * (np.array(high) - low)

    tint = 0.11 * cloud + 0.07 * rough + 0.06 * pore
    relief = 0.07 * pore + 0.035 * fine
    if key == "coconut":
        fibres = noise(14, 370)
        color = mix([49, 24, 14], [199, 143, 89], 0.4 + tint + 0.2 * fibres + 0.09 * cos(3 * a))
        relief += 0.4 * fibres
    elif key == "dragon_fruit":
        color = mix([142, 6, 47], [255, 70, 131], 0.58 + tint + 0.2 * cos(7 * a - u))
    elif key == "whole_fish":
        scales = np.cos(131 * u + 2 * sin(26 * a)) + 0.62 * cos(52 * a)
        color = mix(
            [40, 58, 64], [242, 236, 221], 0.64 - 0.48 * cos(a) + 0.08 * scales + 0.45 * tint
        )
        relief += 0.15 * scales * np.clip((u + 0.69) * 20, 0, 1)
    elif key == "pineapple":
        eye = _eyes(u, a)
        color = mix([66, 75, 29], [236, 158, 42], 0.2 + 0.82 * eye**0.34 - 0.3 * u + 0.18 * rough)
        color = mix([70, 55, 19], color, 1 - np.clip((eye - 0.64) * 4 + rough * 0.17, 0, 1))
        relief += 0.26 * rough + 0.45 * eye
    elif key == "sweet_corn":
        grains = _kernels(u, a)
        color = mix([154, 88, 9], [255, 207, 53], 0.03 + grains * 1.2 + 0.1 * cloud)
        color += np.clip(0.23 * cloud + 0.07 * rough, 0, 1)[:, :, None] * [6, 31, 73]
        relief = 0.028 * pore + 0.88 * grains
    elif key in ("broccoli", "cauliflower"):
        green = key == "broccoli"
        buds = noise(128, 182)
        color = mix(
            [19, 52, 22] if green else [149, 125, 79],
            [92, 141, 48] if green else [255, 247, 216],
            (0.47 if green else 0.86) + 0.19 * cloud + 0.19 * buds + 0.12 * u + 0.06 * rough,
        )
        relief = 0.52 * buds + 0.17 * pore + 0.21 * rough
    elif key == "beef_steak":
        threads = noise(32, 134)
        line = cos(a) + 0.31 * sin(u * 4) + 0.12 * cloud + 0.03 * rough
        seam = abs(line + 0.34 - 0.18 * u)
        fat = np.clip(1 - (seam - 0.025) * 24, 0, 1)
        fat = np.maximum(fat, np.clip((-cos(a) - 0.87 + 0.08 * cloud + 0.027 * rough) * 22, 0, 1))
        fat = np.maximum(fat, np.clip((threads - 0.9) * 0.49 + 0.075 * rough, 0, 1))
        color = mix([106, 16, 31], [220, 76, 70], 0.42 + tint + 0.09 * threads)
        color = color * (1 - fat[:, :, None]) + fat[:, :, None] * [247, 210, 170]
        relief += 0.11 * threads + 0.28 * fat
    elif key in ("croissant", "baguette"):
        if key == "croissant":
            curl = _folds(u, a)
            layers = sin(260 * u + 8 * sin(a + u) + 3 * rough)
            glaze = 0.18 + 0.66 * curl + 0.06 * layers + 0.15 * sin(a)
            relief += 0.12 * layers + 0.15 * rough
        else:
            glaze = 0.67 - 0.57 * _scores(u, a) + 0.09 * sin(a)
            relief += 0.15 * rough + 0.05 * pore
        color = mix([255, 219, 146], [142, 54, 9], glaze + tint)
        color *= 1 - 0.29 * (pore > 1.83)[:, :, None]
    elif key == "banana":
        fade = np.clip((abs(u) - 0.53) * 2.4, 0, 1)
        color = mix([255, 213, 48], [130, 153, 35], fade + 0.14 * cos(5 * a + u) + tint * 0.57)
        flecks = (pore > 2.18) | (rough > 2.38) | (abs(u) + 0.012 * rough > 0.966)
        color[flecks] = [99, 62, 29]
    elif key == "mango":
        color = mix([112, 142, 44], [249, 176, 48], 0.68 - 0.21 * u + 0.34 * sin(a + u) + tint)
        blush = np.clip(0.15 + 0.42 * u + 0.53 * cos(a - 4.6) + tint * 0.52, 0, 1)
        color = color * (1 - blush[:, :, None]) + blush[:, :, None] * [183, 37, 21]
        color[pore > 2.18] = [240, 211, 126]
    elif key == "carrot":
        crease = noise(115, 10)
        color = mix([253, 118, 18], [177, 59, 11], 0.34 + tint + 0.14 * crease)
        color[crease > 1.88] = [246, 176, 105]
        relief += 0.085 * crease
    elif key == "cucumber":
        rib = 0.18 * cos(9 * a + 3 * u)
        color = mix(
            [33, 71, 22], [143, 169, 43], 0.23 + rib - 0.27 * u + tint + 0.24 * noise(5, 45)
        )
        color[pore > 2.16] = [173, 185, 96]
    elif key in ("bell_pepper", "pumpkin"):
        red = key == "bell_pepper"
        color = mix(
            [108, 8, 6] if red else [155, 47, 4],
            [229, 39, 14] if red else [255, 146, 24],
            0.67 + tint * 0.55 - 0.3 * cos((4 if red else 12) * a + 0.28 * u),
        )
        relief *= 0.32
    else:
        color = mix(
            [109, 48, 34] if key == "sweet_potato" else [126, 82, 44],
            [195, 111, 78] if key == "sweet_potato" else [227, 186, 124],
            0.62 + tint + 0.11 * noise(59, 44),
        )
        eyes = noise(46, 22)
        color[eyes > 2.12] = [85, 51, 28]
        relief -= np.maximum(eyes - 1.5, 0)
    color += fine[:, :, None] * 3

    # Quantise the microstructure to keep the embedded PNGs compact.
    def image(values, step):
        return Image.fromarray(
            (np.clip(np.round(values / step), 0, 255 // step) * step).astype("uint8")
        )

    base = image(color, 5)
    dx, dy = np.gradient(relief)
    normal = image(np.stack([-dy, dx, np.ones_like(dx)], axis=2) * 126 + 128, 8)
    return base, normal


def skin_mesh(shape, part):
    import trimesh as tm

    from .forms import _strip
    from .visual import tiles

    key = shape.data[0]
    count = 192 if key in ("croissant", "baguette") else 96
    sides = 64
    if key in ("broccoli", "cauliflower"):
        count, sides = 36, 48
    if key in ("pineapple", "sweet_corn"):
        count, sides = 168, 112
    u, a = np.meshgrid(
        np.linspace(-1, 1, count + 1), np.arange(sides) * 2 * pi / sides, indexing="ij"
    )
    rings = np.stack(_surface(key, u, a), axis=2)
    vertices, faces = _strip(rings, ends=True)
    vertices -= 0.5 * (vertices.max(axis=0) + vertices.min(axis=0))
    vertices *= np.array(shape.size) * 0.001 / np.ptp(vertices, axis=0)
    mesh = tm.Trimesh(vertices=vertices, faces=faces, process=False)
    uv = np.vstack([np.c_[u.ravel() * 0.5 + 0.5, a.ravel() / (2 * pi)], [0, 0.5], [1, 0.5]])
    edge = uv[faces, 1]
    wrap = (np.ptp(edge, axis=1) > 0.5)[:, None] & (edge < 0.5)
    pairs, inverse = np.unique(np.c_[faces.ravel(), wrap.ravel()], axis=0, return_inverse=True)
    ids = pairs[:, 0]
    uv = uv[ids]
    uv[:, 1] += pairs[:, 1]
    result = tm.Trimesh(
        vertices=vertices[ids],
        faces=inverse.reshape(-1, 3),
        vertex_normals=mesh.vertex_normals[ids],
        process=False,
    )
    base, normal = _skin(key)
    mat = tm.visual.material.PBRMaterial(
        name=key,
        baseColorTexture=base,
        normalTexture=normal,
        metallicRoughnessTexture=tiles("skin")[2],
        metallicFactor=0,
        roughnessFactor=min(1, part.finish.roughness * 1.18),
    )
    return result, mat, uv
