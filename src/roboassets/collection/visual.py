"""Mesh sweeps and seamless, scale-aware material tiles for the studio collection."""

from functools import lru_cache

import numpy as np

from ..surfaces import housing, revolved
from .parts import plane, stock


def _tube(points, radii, closed, sides):
    # Parallel transport avoids twisting a section as the centreline bends.
    tangent = np.roll(points, -1, axis=0) - np.roll(points, 1, axis=0)
    if not closed:
        tangent[0] = points[1] - points[0]
        tangent[-1] = points[-1] - points[-2]
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    u = np.eye(3)[np.argmin(abs(tangent[0]))]
    basis = []
    for t in tangent:
        if abs(t @ u) > 0.9999:
            u = np.eye(3)[np.argmin(abs(t))]
        u = u - t * (t @ u)
        u /= np.linalg.norm(u)
        basis.append(u)
    theta = np.arange(sides) * 2 * np.pi / sides
    normals = (
        np.array(basis)[:, None] * np.cos(theta)[:, None]
        + np.cross(tangent, basis)[:, None] * np.sin(theta)[:, None]
    )
    vertices = points[:, None] + normals * radii[:, None, None]
    grid = np.arange(len(points) * sides).reshape(-1, sides)
    a = grid if closed else grid[:-1]
    b = np.roll(a, -1, axis=1)
    c = (a + sides) % grid.size
    d = (b + sides) % grid.size
    faces = np.stack((a, b, c, c, b, d), axis=-1).reshape(-1, 3)
    vertices = vertices.reshape(-1, 3)
    normals = normals.reshape(-1, 3)
    if not closed:
        for i, sign in ((0, -1), (-1, 1)):
            ids = grid[i]
            cap = np.column_stack((ids, np.roll(ids, -1), np.full(sides, len(vertices))))
            faces = np.vstack((faces, cap if sign == 1 else cap[:, ::-1]))
            vertices = np.vstack((vertices, points[i]))
            normals = np.vstack((normals, sign * tangent[i]))
    return vertices, faces, normals


def _geometry(shape):
    import trimesh as tm

    size = np.array(shape.size)
    if shape.kind == "box":
        return housing("box", tuple(size / 1000), "z", shape.data[0] / 1000, compact=True)
    if shape.kind == "wedge":
        # Rounded outer rind and triangular sides.
        angles = np.linspace(-0.3, 0.3, 25)
        rim = np.array([[0, 0], *[(np.cos(a), np.sin(a)) for a in angles]])
        ring = np.column_stack((rim, np.zeros(len(rim))))
        n = len(rim)
        outline = np.arange(n)
        following = np.roll(outline, -1)
        side = np.stack(
            (outline, following, outline + n, following, following + n, outline + n), axis=-1
        )
        a = np.arange(1, n - 1)
        end = np.stack((a * 0, a, a + 1), axis=-1)
        vertices = np.vstack((ring, ring + [0, 0, 1]))
        faces = np.vstack((side.reshape(-1, 3), end[:, ::-1], end + n))
        normals = None
    elif shape.kind == "tube":
        vertices, faces, normals = _tube(*shape.data)
    elif shape.kind == "oval":
        lobes, depth, tilt = shape.data
        mesh = tm.creation.icosphere(subdivisions=3 if max(size) > 30 or lobes else 2)
        vertices = mesh.vertices.copy()
        x, y, z = vertices.T
        if lobes:
            wave = np.cos(lobes * np.arctan2(y, x) + 0.26 * np.sin(3 * z))
            vertices[:, :2] *= (1 + depth * (1 - z * z) * wave)[:, None]
            z += depth * 0.35 * (np.sin(4 * x + 2 * y) + np.cos(y * 7))
        x += tilt * z
        vertices *= size
        faces = mesh.faces
        normals = None
    else:
        if shape.kind == "cylinder":
            axis, sides = shape.data
            h, r = size["xyz".index(axis)], size[("xyz".index(axis) + 1) % 3] / 2
            e = min(r * 0.075, h * 0.14)
            profile = (
                (0, 0),
                (r - e, 0),
                (r, 0.65 * e),
                (r, h - e),
                (r - 0.35 * e, h - 0.27 * e),
                (r - e, h),
                (0, h),
            )
            teeth = 0
        else:
            profile, axis, sides, teeth = shape.data
        path = tuple((r / 1000, z / 1000) for r, z in profile)
        vertices, faces, normals = revolved(path, sides)
        vertices = vertices.copy()
        if teeth:
            theta = np.arctan2(vertices[:, 1], vertices[:, 0])
            external = np.hypot(vertices[:, 0], vertices[:, 1]) > max(r for r, z in path) * 0.93
            shift = np.clip(0.5 + np.sin(teeth * theta), 0, 1)
            vertices[external, :2] *= (1 - shift[external] * min(0.14, 2 / teeth))[:, None]
        vertices = plane(vertices, axis)
        normals = plane(normals, axis) if sides > 12 and not teeth else None
    # Fit every local visual to its native envelope, including the two tube caps.
    stretch = (size / 1000) / np.ptp(vertices, axis=0)
    vertices = (vertices - (vertices.max(axis=0) + vertices.min(axis=0)) / 2) * stretch
    if normals is not None:
        normals = normals / stretch
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    result = tm.Trimesh(vertices=vertices, faces=faces, vertex_normals=normals, process=False)
    if shape.kind in ("turn", "cylinder") and sides <= 12:
        result.unmerge_vertices()
        result.vertex_normals = np.repeat(result.face_normals, 3, axis=0)
    return result


@lru_cache(maxsize=24)
def tiles(kind):
    from PIL import Image

    rng = np.random.default_rng(2026)
    n = 256
    y, x = np.mgrid[0:n, 0:n] * 2 * np.pi / n

    def noise(w, h):
        field = rng.normal(size=(h, w)).astype("f")
        return np.asarray(
            Image.fromarray(np.pad(field, 2, mode="wrap")).resize(
                (n, n), Image.Resampling.BICUBIC, box=(2, 2, w + 2, h + 2)
            )
        )

    cloud = noise(6, 7)
    grit = noise(87, 95)
    fine = noise(n, n)
    height = 0.06 * grit
    shade = 0.03 * cloud + 0.025 * fine
    if kind == "wood":
        veins = y * 17 + 1.5 * noise(4, 8) + 0.6 * np.sin(x * 2)
        grain = noise(5, 137)
        shade = 0.13 * grain + 0.09 * cloud - 0.17 * np.maximum(0, np.sin(veins)) ** 8
        height = 0.17 * grain
    elif kind == "brush":
        grain = noise(5, 233)
        shade = 0.03 * grain + 0.012 * fine
        height = 0.024 * grain
    elif kind in ("weave", "mesh"):
        warp = np.sin(x * 32) * np.cos(y * 32)
        height = 0.28 * warp + 0.16 * np.sin(x * 64) + 0.12 * np.cos(64 * y) + 0.06 * fine
        shade = 0.4 * height - 0.48 * ((warp < -0.48) & (kind == "mesh"))
    elif kind == "marble":
        vein = np.exp(-8 * abs(cloud + 0.35 * noise(20, 20) + 0.09 * grit))
        shade = -0.44 * vein + 0.075 * cloud + 0.03 * fine
        height *= 0.35
    elif kind in ("bread", "skin", "leather", "cast", "glaze"):
        shade = 0.1 * cloud + 0.055 * noise(27, 24) + 0.05 * grit - 0.36 * (grit > 1.8)
        height = 0.18 * grit + 0.05 * fine - 0.18 * (grit > 1.9)
        if kind in ("leather", "cast"):
            shade *= 0.42
            height *= 0.72
        if kind == "glaze":
            shade = 0.02 * cloud - 0.33 * (grit > 2.6)
            height *= 0.1
        if kind == "bread":
            shade += 0.08 * noise(40, 40) - 0.16 * (fine < -1.65)
            height += 0.15 * fine
    elif kind == "veins":
        lines = np.sin(y * 14 + 4 * np.abs(np.sin(x))) ** 16
        shade = 0.15 * lines + 0.10 * cloud
        height += 0.22 * lines
    elif kind == "scales":
        scales = np.cos(17 * x + np.cos(22 * y) * 2)
        shade = 0.18 * scales + 0.07 * grit
        height = 0.25 * scales
    else:
        height *= 0.32
        shade *= 0.4

    # Quantise just the tiny surface fluctuations, preserving the sRGB colour in the factor.
    def rgb(v):
        return Image.fromarray(np.clip(np.rint(v), 0, 255).astype("uint8"))

    base = rgb(4 * np.round(56 + 48 * shade)).convert("RGB")
    rough = rgb(
        np.stack(
            (
                np.full_like(x, 255),
                8 * np.round(26 + 12 * shade + 3 * height),
                np.full_like(x, 255),
            ),
            axis=-1,
        )
    )

    def diff(axis):
        return np.roll(height, 1, axis) - np.roll(height, -1, axis)

    vec = np.stack((diff(1), -diff(0), np.ones_like(x)), axis=-1)
    vec /= np.linalg.norm(vec, axis=-1, keepdims=True)
    normal = rgb(127.5 + np.round(16 * vec) * 8)
    return base, normal, rough


def _ball_material(mesh):
    """Partition a unit sphere at the faces of a truncated icosahedron."""
    import trimesh as tm
    from PIL import Image

    # Atlas longitude starts at the negative X axis. Repeat U once across the cut.
    unit = mesh.vertices / np.linalg.norm(mesh.vertices, axis=1, keepdims=True)
    coords = np.c_[
        np.arctan2(unit[:, 1], unit[:, 0]) / (2 * np.pi) + 0.5, np.arcsin(unit[:, 2]) / np.pi + 0.5
    ]
    corners = coords[mesh.faces]
    wrap = (np.ptp(corners[:, :, 0], axis=1) > 0.5)[:, None] & (corners[:, :, 0] < 0.5)
    pairs = np.column_stack((mesh.faces.ravel(), wrap.ravel()))
    keys, faces = np.unique(pairs, axis=0, return_inverse=True)
    ids = keys[:, 0]
    uv = coords[ids]
    uv[:, 0] += keys[:, 1]
    result = tm.Trimesh(
        vertices=mesh.vertices[ids],
        faces=faces.reshape(-1, 3),
        vertex_normals=unit[ids],
        process=False,
    )
    ico = tm.creation.icosphere(subdivisions=0)
    # Truncating each edge at one third gives the two supporting plane distances.
    vertex, adjacent = ico.vertices[ico.edges[0]]
    scale = (2 + vertex @ adjacent) / 3
    hex_distance = ico.triangles_center[0] @ ico.face_normals[0]
    planes = np.vstack((ico.vertices / scale, ico.face_normals / hex_distance))
    image = np.empty((512, 1024), dtype="uint8")
    for row in range(0, 512, 32):
        v, u = np.mgrid[row : row + 32, 0:1024]
        a, b = (u + 0.5) * np.pi / 512 - np.pi, np.pi / 2 - (v + 0.5) * np.pi / 512
        point = np.stack((np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)), axis=-1)
        score = point @ planes.T
        color = np.where(score.argmax(axis=2) < 12, 36, 238)
        edges = np.partition(score, -2, axis=2)
        gap = edges[:, :, -1] - edges[:, :, -2]
        image[row : row + 32] = color * (0.5 + 0.5 * np.clip(gap / 0.008, 0, 1))
    _, normal, rough = tiles("leather")
    return (
        result,
        tm.visual.material.PBRMaterial(
            name="stitched",
            baseColorTexture=Image.fromarray(image).convert("RGB"),
            normalTexture=normal,
            metallicRoughnessTexture=rough,
            metallicFactor=0,
            roughnessFactor=0.62,
        ),
        uv,
    )


def visual(shape, part):
    import trimesh as tm

    mesh = _geometry(shape)
    if shape.material == "football":
        return _ball_material(mesh)
    kind, pitch = stock(shape.material)[3:]
    base, normal, rough = tiles(kind)
    # Split only the projection seams, retaining smooth shading on curved surfaces.
    dominant = np.argmax(abs(mesh.face_normals), axis=1)
    pairs = np.stack((mesh.faces.ravel(), np.repeat(dominant, 3)), axis=-1)
    keys, indices = np.unique(pairs, axis=0, return_inverse=True)
    ids, axis = keys.T
    p = mesh.vertices[ids]
    uv = np.take_along_axis(p, np.array(((1, 2), (0, 2), (0, 1)))[axis], axis=1)
    uv = uv * 1000 / pitch + 0.5
    mesh = tm.Trimesh(
        vertices=p,
        faces=indices.reshape(-1, 3),
        vertex_normals=mesh.vertex_normals[ids],
        process=False,
    )
    f = part.finish
    material = tm.visual.material.PBRMaterial(
        name=shape.material,
        baseColorTexture=base,
        normalTexture=normal,
        metallicRoughnessTexture=rough,
        baseColorFactor=np.minimum(1, (np.array(f.rgb) / 225) ** 2.2),
        metallicFactor=f.metal,
        roughnessFactor=min(1, f.roughness / 0.81),
    )
    return mesh, material, uv
