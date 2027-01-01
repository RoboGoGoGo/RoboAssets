"""Deterministic colour, roughness and tangent-space normal maps for GLB export."""

from functools import lru_cache

import numpy as np

from . import glassware
from .surfaces import revolved


def unwrap(profile, sides=96):
    """Cut one meridian, and one cross-section for a bore, preserving smooth normals."""
    vertices, faces, normals = revolved(profile, sides)
    bore = profile[0][0] > 0
    count = len(vertices) // sides
    rings = np.arange(count * sides).reshape(count, sides)
    if bore:
        rings = np.vstack((rings, rings[0]))
    path = vertices[rings[:, 0]][:, (0, 2)]
    if not bore:
        path = np.vstack((vertices[-2, [0, 2]], path, vertices[-1, [0, 2]]))
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    distance /= distance[-1]
    # Duplicate only vertices that need a second UV. Each polar triangle gets
    # its own tip so the triangular fan does not span the texture seam.
    ids = np.column_stack((rings, rings[:, 0])).ravel()
    u = np.tile(np.linspace(0, 1, sides + 1), len(rings))
    v = np.repeat(distance if bore else distance[1:-1], sides + 1)
    grid = np.arange(len(ids)).reshape(len(rings), sides + 1)
    a, b = grid[:-1, :-1], grid[:-1, 1:]
    c, d = grid[1:, :-1], grid[1:, 1:]
    triangles = np.stack((a, b, c, c, b, d), axis=-1).reshape(-1, 3)
    if not bore:
        tip = len(ids) + np.arange(sides)
        triangles = np.vstack(
            (
                triangles,
                np.c_[grid[0, :-1], tip, grid[0, 1:]],
                np.c_[grid[-1, :-1], grid[-1, 1:], tip + sides],
            )
        )
        ids = np.r_[ids, np.repeat([len(vertices) - 2, len(vertices) - 1], sides)]
        u = np.r_[u, np.tile((np.arange(sides) + 0.5) / sides, 2)]
        v = np.r_[v, np.repeat([0, 1], sides)]
    assert len(triangles) == len(faces)
    return vertices[ids], triangles, normals[ids], np.c_[u, v], distance, path


def _pixels(values):
    from PIL import Image

    return Image.fromarray(np.uint8(np.clip(values, 0, 255)))


@lru_cache(maxsize=8)
def maps(kind, color, path, distance):
    """Evaluate surface materials along the actual turned contour, including interiors."""
    from PIL import Image

    w, h = 512, 384
    rng = np.random.default_rng(731)
    v, u = np.mgrid[0:h, 0:w]
    u, v = (u + 0.5) / w, 1 - (v + 0.5) / h
    r, z = np.array(path).T
    rho = np.interp(v, distance, r) / max(r)
    level = (np.interp(v, distance, z) - min(z)) / np.ptp(z)
    theta = 2 * np.pi * u
    x, y = rho * np.cos(theta), rho * np.sin(theta)

    def noise(nx, ny=None):
        # Resize the central period with neighbours on both sides for cubic filtering.
        ny = ny or nx
        field = rng.normal(size=(ny, nx)).astype("f")
        padded = Image.fromarray(np.pad(field, 2, mode="wrap"))
        return np.asarray(
            padded.resize((w, h), Image.Resampling.BICUBIC, box=(2, 2, nx + 2, ny + 2))
        )

    cloud, fleck, fine = noise(13, 9), noise(69, 47), noise(247, 172)
    grain = rng.normal(size=(h, w))
    shade = 1 + 0.04 * cloud + 0.03 * fleck + 0.035 * fine
    height = 0.04 * fine + 0.022 * grain
    gloss = 0.035 * fleck + 0.03 * fine
    tint = np.zeros((h, w, 3))
    if kind in {"apple", "pear", "squash", "striped_rind"}:
        veins = noise(116, 6)
        shade += 0.05 * veins
        if kind == "striped_rind":
            bands = np.sin(10 * theta + 0.55 * cloud + 0.36 * fleck + 0.28 * fine)
            shade *= 0.48 + 0.61 * np.clip(2 * bands + 0.6, 0, 1)
            tint[:, :, 0] -= 21 * (bands < 0)
        elif kind == "pear":
            russet = np.clip(cloud * 0.46 + fleck * 0.43 + fine * 0.23 + 2 * level**6, 0, 1)
            tint = russet[..., None] * [-24, -69, -28]
            height += russet * 0.15
        elif kind == "apple":
            shade *= 1 - 0.57 * np.exp(-rho * 9)
            tint[:, :, 0] += 16 * np.sin(theta + 1.5) + 9 * cloud
        else:
            shade += 0.09 * np.cos(theta * 9) + 0.05 * noise(78, 3)
        shade += 0.35 * (fine > 1.92) - 0.38 * (grain > 2.75)
    elif kind in {"avocado", "netted_rind", "cork"}:
        # Irregular cell boundaries give raised melon netting, avocado pebbles or cork chips.
        px, py = 58 * u, 44 * v
        jitter = rng.random((44, 58, 2))
        first = second = np.full_like(u, 10)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                ix, iy = px.astype(int) + i, py.astype(int) + j
                dx, dy = np.moveaxis(jitter[iy % 44, ix % 58], -1, 0)
                d = np.hypot(px - ix - dx, py - iy - dy)
                second = np.minimum(second, np.maximum(first, d))
                first = np.minimum(first, d)
        edge = np.exp(-9 * (second - first))
        if kind == "avocado":
            shade += 0.21 * cloud - 0.43 * edge + 0.12 * fleck
            height += 0.67 * np.exp(-3 * first**2) - 0.19 * edge
        elif kind == "netted_rind":
            shade += 0.31 * edge - 0.1 - 0.18 * np.cos(10 * theta) ** 16
            height += 0.37 * edge + 0.06 * grain
        else:
            shade += 0.14 * fleck + 0.1 * fine - 0.27 * edge - 0.45 * (fine < -1.65)
            height += 0.12 * fine - 0.11 * edge
    elif kind in {"bamboo", "acacia", "acacia_head"}:
        if kind == "bamboo":
            t = 42 * y + 0.32 * cloud + 0.08 * fleck
            shade += 0.06 * np.sin(2 * np.pi * t) + 0.12 * np.sin(np.floor(6 * y) * 7.7)
            shade -= 0.15 * (np.mod(6 * y, 1) < 0.04)
        else:
            t = 19 * np.hypot(x + 0.62, y + 0.16) + 0.8 * np.sin(5 * level) + 0.24 * cloud
            shade += 0.12 * noise(11, 2) + 0.08 * noise(148, 5)
        rings = (0.5 + 0.5 * np.cos(2 * np.pi * t)) ** 5
        shade -= 0.21 * rings
        height -= 0.037 * rings
    elif kind in {"knit", "fibre", "jute"}:
        warp = {"knit": 56, "fibre": 88, "jute": 48}[kind]
        a, b = theta * warp + 0.2 * cloud, 2 * np.pi * v * 54 + 0.25 * fleck
        if kind == "knit":
            thread = np.cos(b + 2.7 * np.abs(np.sin(a / 2)))
            valley = (0.5 + 0.5 * np.cos(a)) ** 4
        elif kind == "jute":
            thread = np.cos(b + 4 * theta + 4 * np.sin(3 * theta))
            valley = (0.5 + 0.5 * np.cos(1.1 * b - 5 * theta)) ** 6
        else:
            thread = np.cos(b + 1.2 * np.sin(a))
            valley = (0.5 + 0.5 * np.cos(a + np.pi * np.floor(v * 54))) ** 5
        shade += 0.11 * thread - 0.23 * valley + 0.065 * grain
        height += 0.29 * thread - 0.26 * valley + 0.07 * grain
    elif kind in {"speckle", "celadon", "clay", "clay_saucer"}:
        specks = (fine > 1.98) | (grain > 2.6)
        if kind in {"clay", "clay_saucer"}:
            shade += 0.032 * noise(5, 130) + 0.055 * grain
            height += 0.065 * grain
        else:
            shade -= (0.54 if kind == "speckle" else 0.22) * specks
            shade += 0.05 * noise(5, 133)
            tint += (level > 0.973)[..., None] * [0, -33, -54]
            height *= 0.22
    elif kind in {"stem", "scar"}:
        fibres = noise(48, 6)
        shade += 0.16 * fibres + 0.09 * grain
        height += 0.11 * fibres
    elif kind in {"copper", "brass"}:
        strokes = noise(4, 312)
        gloss += 0.19 * strokes + 0.105 * cloud
        shade += 0.036 * strokes + 0.08 * noise(5, 7)
        height = 0.012 * strokes + 0.005 * grain
    elif kind in {"cast_iron", "abrasive"}:
        height += 0.14 * grain
        shade += 0.11 * grain
        if kind == "cast_iron":
            shade += 0.5 * (fine > 1.8) * (rho > 0.95)
    else:
        raise ValueError(f"No surface recipe for {kind}")
    # Attenuate relief where the texture contracts into the end of a spindle.
    du = 0.5 * (np.roll(height, -1, 1) - np.roll(height, 1, 1))
    dv = np.gradient(height, axis=0)
    scale = np.minimum(1, rho * 5)
    normal = np.stack((-du * scale, dv * scale, np.ones_like(du)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    rough = np.clip(0.81 + gloss, 0.3, 1)
    return (
        _pixels(shade[..., None] * color + tint),
        _pixels((1 + normal) * 127.5),
        _pixels(np.stack((np.ones_like(rough), rough, np.ones_like(rough)), axis=-1) * 255),
    )


# Number of longitudinal lobes, depth and change in phase up the skin.
_FLUTES = {
    "apple": (5, 0.048, 0.3),
    "pear": (4, 0.027, 1.1),
    "avocado": (3, 0.039, 1.4),
    "squash": (9, 0.044, 0.5),
    "netted_rind": (10, 0.022, 0),
    "striped_rind": (10, 0.009, 0.2),
}


def _shape(kind, points, normals):
    """Vary the outline while keeping the grasp diameter and height fixed."""
    if kind not in _FLUTES and kind != "stem":
        return
    half = np.ptp(points[:, 2]) / 2
    radius = np.hypot(*points[:, :2].T).max()

    def bend(xyz):
        x, y, z = xyz.T
        t = (z / half + 1) / 2
        if kind == "stem":
            return np.column_stack((x + 0.24 * half * t**2, y + 0.08 * half * t, z))
        count, depth, twist = _FLUTES[kind]
        a = np.arctan2(y, x)
        r = np.hypot(x, y) / radius
        wave = 0.5 + 0.5 * np.cos(count * a + twist * t)
        # Leave the four axial support points untouched at the widest ring.
        factor = 1 - depth * wave * np.minimum(1, 5 * (1 - r) + np.sin(2 * a) ** 2)
        return np.column_stack((x * factor, y * factor, z))

    deform(points, normals, bend, radius)


def deform(points, normals, bend, radius):
    # Transform the smooth lathe normals by the inverse transpose. This also
    # keeps duplicated meridian vertices identically shaded at the UV seam.
    eps = 1e-5 * radius
    jacobian = np.stack(
        [(bend(points + d) - bend(points - d)) / (2 * eps) for d in eps * np.eye(3)], axis=1
    )
    normals[:] = np.linalg.solve(jacobian, normals[..., None])[..., 0]
    normals[:] /= np.linalg.norm(normals, axis=1, keepdims=True)
    points[:] = bend(points)


def textured_mesh(part):
    import trimesh as tm

    points, faces, normals, uv, distance, path = unwrap(part.profile)
    _shape(part.name, points, normals)
    base, normal, roughness = maps(
        part.name, part.finish.rgb, tuple(map(tuple, path)), tuple(distance)
    )
    material = tm.visual.material.PBRMaterial(
        name=part.name,
        baseColorTexture=base,
        normalTexture=normal,
        metallicRoughnessTexture=roughness,
        metallicFactor=part.finish.metal,
        roughnessFactor=min(1, part.finish.roughness / 0.81),
    )
    mesh = tm.Trimesh(vertices=points, faces=faces, vertex_normals=normals, process=False)
    return mesh, material, uv


def surface_key(asset, part):
    """Mapped surfaces use identical geometry and base colour for GLB and RGB-D."""
    if asset.specimen and part.visible:
        return asset.specimen
    if (
        (glass := glassware.PICARDIE.get(asset.name))
        and part.finish == glass.finish
        and glassware.fluted(part)
    ):
        return asset.name
    if asset.name == "cutting_board" and part.name == "slab":
        from .finishes import MAPLE

        if part.finish == MAPLE:
            return "cutting_board"
    return None


def _surface(key, part, coarse=False):
    if key in glassware.PICARDIE:
        return glassware.surface(part, glassware.PICARDIE[key].grey)
    if key == "cutting_board":
        from .prep_board import surface

        return surface(part)
    from .fruit_surface import surface

    return surface(key, part, coarse)


def glb_surface(key, part):
    import trimesh as tm
    from PIL import Image

    p, f, n, uv, (base, normal, roughness) = _surface(key, part)
    material = tm.visual.material.PBRMaterial(
        name=f"{key}_{part.name}",
        baseColorTexture=Image.fromarray(base),
        normalTexture=None if normal is None else Image.fromarray(normal),
        metallicRoughnessTexture=None if roughness is None else Image.fromarray(roughness),
        metallicFactor=0,
        roughnessFactor=part.finish.roughness / (0.8 if roughness is not None else 1),
    )
    if key in glassware.PICARDIE:
        material.alphaMode = "BLEND"
    return tm.Trimesh(vertices=p.copy(), faces=f, vertex_normals=n, process=False), material, uv


@lru_cache(maxsize=96)
def camera_surface(key, part, coarse):
    import robographics as rg

    p, f, n, uv, (base, normal, roughness) = _surface(key, part, coarse)
    coords = np.column_stack((uv[:, 0], 1 - uv[:, 1]))
    maps = {"texture": base, "metallic_roughness": roughness}
    translucent = key in glassware.PICARDIE
    if translucent and not hasattr(rg.Material, "blend_texture"):
        maps["texture"] = base[:, :, :3]
    # Keep the color and roughness path available to earlier camera runtimes.
    if normal is not None and getattr(rg.Mesh, "supports_normal_maps", False):
        maps["normal_map"] = normal
    mesh = rg.Mesh(p, f, n, uv=coords, **maps)
    gloss = part.finish.roughness / (0.8 if roughness is not None else 1)
    if translucent and hasattr(rg.Material, "blend_texture"):
        return mesh, rg.Material((255, 255, 255), gloss, blend_texture=True)
    return mesh, rg.Material((255, 255, 255), gloss)
