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
            # Split the two end discs from the curved sides. Interpolating the
            # side normals over a flat cap made the cut ends look hollow.
            ids = np.arange(sides) + len(vertices)
            vertices = np.vstack((vertices, vertices[grid[i]]))
            normals = np.vstack((normals, np.tile(sign * tangent[i], (sides, 1))))
            cap = np.column_stack((ids, np.roll(ids, -1), np.full(sides, len(vertices))))
            faces = np.vstack((faces, cap if sign == 1 else cap[:, ::-1]))
            vertices = np.vstack((vertices, points[i]))
            normals = np.vstack((normals, sign * tangent[i]))
    return vertices, faces, normals


def _crease_normals(mesh):
    # Split shading across sharp cuts without splitting a broad flat face into
    # triangular highlights. Weight each incident face by its angle at the corner.
    import trimesh as tm

    vertices = mesh.faces.ravel()
    order = np.argsort(vertices)
    counts = np.bincount(vertices)
    offset = np.cumsum(counts) - counts
    faces = np.repeat(mesh.face_normals, 3, axis=0)
    weights = mesh.face_angles.ravel()
    normals = np.zeros_like(faces)
    for i in range(counts.max()):
        active = np.flatnonzero(counts[vertices] > i)
        other = order[offset[vertices[active]] + i]
        smooth = np.einsum("ij,ij->i", faces[active], faces[other]) > 0.84
        normals[active[smooth]] += faces[other[smooth]] * weights[other[smooth], None]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    keys, index, inverse = np.unique(
        np.c_[vertices, normals.round(6)], axis=0, return_index=True, return_inverse=True
    )
    return tm.Trimesh(
        vertices=mesh.vertices[vertices[index]],
        faces=inverse.reshape(-1, 3),
        vertex_normals=normals[index],
        process=False,
    )


_PRIMITIVES = ("wedge", "tube", "oval", "cylinder", "turn", "pour")


def surface_arrays(shape):
    """Use the authored local geometry for both GLB export and native scenes."""
    size = np.array(shape.size)
    if shape.kind not in _PRIMITIVES:
        from .forms import geometry

        vertices, faces, normals = geometry(shape)
    elif shape.kind == "wedge":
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
        import trimesh as tm

        lobes, depth, tilt = shape.data
        level = 3 if max(size) > 30 or lobes else 2
        if shape.material in ("football", "basketball", "baseball", "felt"):
            level = 5
        mesh = tm.creation.icosphere(subdivisions=level)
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
            axis, sides = shape.data[:2]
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
        if shape.kind == "pour":
            # Draw out both faces of the pouring lip, including the rolled edge.
            theta = np.arctan2(vertices[:, 1], -vertices[:, 0])
            height = vertices[:, 2] / max(z for r, z in path)
            lip = np.exp(-((theta / 0.245) ** 2)) * np.clip((height - 0.78) / 0.22, 0, 1) ** 2
            vertices[:, 0] -= 0.016 * lip
            vertices[:, 2] += 0.003 * lip
        vertices = plane(vertices, axis)
        normals = plane(normals, axis) if sides > 12 and not teeth else None
    # Fit every local visual to its native envelope, including the two tube caps.
    stretch = (size / 1000) / np.ptp(vertices, axis=0)
    vertices = (vertices - (vertices.max(axis=0) + vertices.min(axis=0)) / 2) * stretch
    if normals is not None:
        normals = normals / stretch
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return vertices, faces, normals


def _geometry(shape):
    import trimesh as tm

    if shape.kind == "box":
        return housing(
            "box", tuple(np.array(shape.size) / 1000), "z", shape.data[0] / 1000, compact=True
        )
    vertices, faces, normals = surface_arrays(shape)
    result = tm.Trimesh(vertices=vertices, faces=faces, vertex_normals=normals, process=False)
    if shape.kind == "cushion":
        # Use finite differences around each continuous row of the cover.
        grid = vertices[:-2].reshape(-1, 64, 3)
        du = np.roll(grid, -1, axis=1) - np.roll(grid, 1, axis=1)
        dv = np.gradient(grid, axis=0)
        normals = np.cross(du, dv).reshape(-1, 3)
        cap = np.eye(3)[shape.data[0]]
        normals = np.vstack([normals, -cap, cap])
        result.vertex_normals = normals / np.linalg.norm(normals, axis=1, keepdims=True)
        return result
    if shape.kind == "towel":
        return result
    if shape.kind not in _PRIMITIVES or shape.kind == "pour":
        return _crease_normals(result)
    if (shape.kind == "turn" and shape.data[2] <= 12) or (
        shape.kind == "cylinder" and shape.data[1] <= 12
    ):
        result.unmerge_vertices()
        result.vertex_normals = np.repeat(result.face_normals, 3, axis=0)
    return result


@lru_cache(maxsize=24)
def tiles(kind):
    from PIL import Image

    rng = np.random.default_rng(2026 + sum((i + 1) * ord(c) for i, c in enumerate(kind)))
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
        shade = 0.063 * grain + 0.065 * cloud - 0.11 * np.maximum(0, np.sin(veins)) ** 8
        height = 0.055 * grain
    elif kind == "beech":
        # Small, elongated rays and close longitudinal grain on the turned grip.
        flecks = np.clip((noise(86, 164) - 1.57) * 2.6, 0, 1)
        fiber = noise(8, 214)
        band = noise(4, 22)
        shade = 0.046 * fiber + 0.037 * band + 0.016 * cloud + 0.018 * fine - 0.37 * flecks
        height = 0.026 * fiber + 0.01 * grit - 0.07 * flecks
    elif kind in ("veneer", "softwood", "heartwood"):
        # Gently bend the annual rings along the cut, then layer finer fibers
        # across them. Periodic fields keep adjacent UV tiles continuous.
        warp = 0.55 * noise(3, 6) + 0.41 * np.sin(x + y * 3)
        growth = y * 31 + 2.2 * warp + 0.42 * noise(4, 31)
        ring = np.maximum(0, np.sin(growth)) ** 6
        fibers = noise(9, 182)
        fleck = noise(54, 170)
        band = noise(3, 21)
        density = {"veneer": 0.084, "softwood": 0.13, "heartwood": 0.1}[kind]
        shade = 0.03 + 0.04 * band + 0.014 * cloud + 0.052 * fibers + 0.024 * fleck - density * ring
        height = 0.043 * fibers + 0.024 * fleck - 0.042 * ring
    elif kind == "honed":
        # Circular polishing lines on both faces. The final grinding pass
        # leaves a narrower, glossier band at the cutting edge.
        r = np.hypot(x - np.pi, y - np.pi) / np.pi
        turns = r * (2 * np.pi)
        rings = (np.sin(23 * turns) + np.sin(41 * turns + grit * 0.12)) / 2
        rim = np.clip((r - 0.925) / 0.009, 0, 1)
        shade = 0.023 * rings + 0.014 * fine + 0.006 * cloud + 0.088 * rim
        height = 0.022 * rings + 0.011 * grit
    elif kind == "brush":
        grain = noise(5, 233)
        shade = 0.012 * grain + 0.005 * fine
        height = 0.009 * grain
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
        if kind == "leather":
            # Fine pits along grain boundaries, with wider worn patches.
            pebble = np.clip(0.54 + grit, 0.05, 1)
            height = 0.135 * pebble + 0.032 * fine
            shade = 0.055 * pebble + 0.033 * cloud + 0.012 * fine - 0.053
        if kind == "cast":
            shade = 0.024 * cloud + 0.023 * grit + 0.014 * fine
            height = 0.066 * grit + 0.032 * fine
        if kind == "glaze":
            shade = 0.02 * cloud - 0.33 * (grit > 2.6)
            height *= 0.1
        if kind == "bread":
            shade += 0.08 * noise(40, 40) - 0.16 * (fine < -1.65)
            height += 0.15 * fine
    elif kind == "molded_abs":
        # Fine isotropic stipple on the grip with no directional brush marks.
        height = 0.036 * fine + 0.017 * grit
        shade = 0.013 * fine + 0.006 * grit
    elif kind == "polished_abs":
        height = 0.004 * grit
        shade = 0.005 * fine + 0.003 * cloud
    elif kind == "speckle":
        fleck = (grit > 1.95) | (fine > 2.32)
        shade = 0.053 * cloud + 0.031 * noise(26, 20) - 0.44 * fleck
        height = 0.018 * grit - 0.053 * fleck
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

    if kind == "honed":
        channels = np.array(rough)
        channels[:, :, 1] = np.rint(channels[:, :, 1] * (1 - 0.49 * rim))
        rough = Image.fromarray(channels)

    def diff(axis):
        return np.roll(height, 1, axis) - np.roll(height, -1, axis)

    vec = np.stack((diff(1), -diff(0), np.ones_like(x)), axis=-1)
    vec /= np.linalg.norm(vec, axis=-1, keepdims=True)
    normal = rgb(127.5 + np.round(16 * vec) * 8)
    return base, normal, rough


def _ball_material(mesh, kind):
    """Register the material, channels and grain on a common spherical atlas."""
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
    if kind != "football":
        return result, _court_ball(kind), uv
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
    normal = Image.fromarray(np.tile(np.asarray(normal), (2, 4, 1)))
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

    if shape.kind == "produce":
        from .produce import skin_mesh

        return skin_mesh(shape, part)
    mesh = _geometry(shape)
    if (
        shape.kind in ("box", "cylinder")
        and isinstance(shape.data[-1], tuple)
        and shape.data[-1][0] == "sleeve"
    ):
        from .legends import sleeve

        return sleeve(shape, mesh)
    if shape.legend is not None or (shape.kind == "box" and len(shape.data) > 1):
        from .legends import printed

        return printed(shape, mesh, part)
    if shape.material == "graduations":
        return _graduations(mesh)
    if shape.material in ("football", "felt", "baseball", "basketball"):
        return _ball_material(mesh, shape.material)
    kind, pitch = stock(shape.material)[3:]
    base, normal, rough = tiles(kind)
    # Split only the projection seams, retaining smooth shading on curved surfaces.
    dominant = np.argmax(abs(mesh.face_normals), axis=1)
    pairs = np.stack((mesh.faces.ravel(), np.repeat(dominant, 3)), axis=-1)
    keys, indices = np.unique(pairs, axis=0, return_inverse=True)
    ids, axis = keys.T
    p = mesh.vertices[ids]
    uv = np.take_along_axis(p, np.array(((1, 2), (0, 2), (0, 1)))[axis], axis=1)
    if kind in ("wood", "veneer", "softwood", "heartwood", "beech"):
        # Run the grain down the long axis of rails, legs and handles.
        axes = np.array(((1, 2), (0, 2), (0, 1)))[axis]
        along = np.argmax(shape.size)
        flip = axes[:, 1] == along
        uv[flip] = uv[flip, ::-1]
        if kind != "wood":
            # Long rails and panel faces cover different regions of one log.
            uv[:, 0] *= 0.31
    # Neighbouring boards and cushions should not repeat the same patch.
    offset = np.dot(part.center, (1.13, 2.41, 3.37))
    if kind == "honed":
        # Center the polish on the axle. Keep the boundary of the honed
        # band on the physical bevel for each wheel diameter.
        xy = p[:, :2]
        r = np.linalg.norm(xy, axis=1, keepdims=True)
        radius = r.max()
        scale = np.interp(r, [0, radius - 0.0017, radius], [0, 0.928, 0.976])
        uv = 0.5 + (xy / r) * 0.5 * scale
    else:
        uv = uv * 1000 / pitch + 0.5 + np.array([offset, 0.73 * offset])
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
    if shape.material in ("glass", "smoke"):
        # Keep the clear coating neutral under multiple overlapping glass walls.
        material.baseColorTexture = base.point(lambda v: 242 + v // 20)
        material.doubleSided = True
        material.baseColorFactor = (
            [237, 250, 250, 255] if shape.material == "glass" else [26, 46, 38, 255]
        )
    if shape.material in ("tea", "oliveglass"):
        material.doubleSided = True
    if shape.material == "dotware":
        from PIL import Image, ImageDraw

        image = Image.new("RGB", (1024, 256), "#f8f5ec")
        draw = ImageDraw.Draw(image)
        for j in range(10):
            for v in (107, 174):
                x = round((j + 0.5) * 102.4)
                draw.ellipse((x - 26, v - 26, x + 26, v + 26), fill="#23262a")
        material.baseColorTexture = image
        x, y, z = p.T
        uv = np.column_stack((np.arctan2(y, x) / (2 * np.pi) + 0.5, z / 0.128 + 0.5))
        # Duplicate only the vertices shared across the cylindrical seam.
        u = uv[mesh.faces, 0]
        wrap = (np.ptp(u, axis=1) > 0.5)[:, None] & (u < 0.5)
        ids, faces = np.unique(mesh.faces + len(p) * wrap, return_inverse=True)
        uv = uv[ids % len(p)]
        uv[:, 0] += ids // len(p)
        mesh = tm.Trimesh(
            vertices=p[ids % len(p)],
            faces=faces.reshape(-1, 3),
            vertex_normals=mesh.vertex_normals[ids % len(p)],
            process=False,
        )
    return mesh, material, uv


def _shapes(name, recorded):
    from . import recipe, tool_contact
    from .pans import recorded_pan

    if not recorded:
        return recipe(name).shapes
    if name in tool_contact.TOOLS:
        return tool_contact.recorded(name).shapes
    return recorded_pan(name)[1]


def kitchen_surfaces(asset):
    """Resolve unmodified, part-local kitchen geometry, including separate lids."""
    if asset.specimen:
        return {}  # Specimen skins take precedence over the stock recipe for this ID.

    from ..cooking import LIDS
    from . import DESIGNS, tool_contact
    from .pans import PANS, recorded_pan

    name = asset.name.removesuffix("_lid")
    if name not in LIDS:
        name = asset.name
    design = DESIGNS.get(name)
    if name not in tool_contact.TOOLS and (
        design is None
        or (
            design[1] != "kitchen"
            and name
            not in (
                "pbr_camping_mug",
                "pbr_stamling_dish_rack",
                "pbr_svampig_sponge",
                "pbr_yamazaki_paper_towel_dispenser_steel_wood",
            )
        )
    ):
        return {}
    recorded = tool_contact.is_recorded(asset) or (
        name in PANS and not asset.radial and asset.parts == recorded_pan(name)[0]
    )
    shapes = _shapes(name, recorded)
    factor = 1.0
    if name in tool_contact.TOOLS and not recorded:
        from .tool_contact import scale

        factor = scale(asset)
        if factor is None:
            return {}
    result = {}
    for part in asset.parts:
        if not part.visible:
            continue
        # A saved custom definition may reuse an ID with different dimensions.
        # Avoid stretching the authored shape or mixing editions of a model.
        kind, _, index = part.name.rpartition("_")
        if not index.isdecimal() or int(index) >= len(shapes):
            return {}
        shape = shapes[int(index)]
        if (
            kind != shape.kind
            or len(part.size) != 3
            or any(
                abs(mm * factor / 1000 - metres) > 1e-7
                for mm, metres in zip(shape.size, part.size, strict=True)
            )
        ):
            return {}
        result[part.name] = (name, int(index), recorded)
    return result


@lru_cache(maxsize=384)
def camera_primitive(name, index, recorded, part):
    """Use exactly the same part mesh, material and UVs as the GLB exporter."""
    import robographics as rg
    import trimesh as tm

    from . import tool_contact

    shape = _shapes(name, recorded)[index]
    mesh, material, uv = visual(shape, part)
    if name in tool_contact.TOOLS and not recorded:
        mesh.apply_scale(part.size[0] * 1000 / shape.size[0])
    mesh.visual = tm.visual.TextureVisuals(uv=uv, material=material)
    return rg.mesh_from_trimesh(mesh)


def optical_materials(tree):
    """Transmit light through the glass while leaving LCDs and prints opaque."""
    for material in tree.get("materials", []):
        name = material.get("name")
        if name == "opal":
            material["emissiveFactor"] = [0.16, 0.13, 0.09]
        if name not in ("glass", "smoke", "tea", "oliveglass"):
            continue
        key = "KHR_materials_transmission"
        material.setdefault("extensions", {})[key] = {
            "transmissionFactor": 0.96 if name == "glass" else 0.78
        }
        used = tree.setdefault("extensionsUsed", [])
        if key not in used:
            used.append(key)


def _graduations(mesh):
    import trimesh as tm
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGBA", (2048, 512), (174, 17, 24, 0))
    draw = ImageDraw.Draw(image)
    ink = (177, 21, 26, 255)
    font = ImageFont.load_default(37)
    # Volume of the tapered interior, measured up from the glass floor.
    z = np.linspace(5, 89.7, 900)
    radii = np.interp(z, [5, 6, 8, 89.7], [46, 49, 50, 56])
    volume = np.cumsum(np.pi * radii**2 * (z[1] - z[0])) * 0.001
    for center, step, n, unit in [(580, 50, 10, "mL"), (1604, 29.57353, 16, "fl oz")]:
        for j in range(1, n + 1):
            y = 512 * (89.7 - np.interp(j * step, volume, z)) / 85.7
            long = j % 2 == 0
            draw.rectangle((center - (91 if long else 46), y - 3, center + 91, y + 3), fill=ink)
            if long:
                draw.text(
                    (center - 108, y),
                    str(round(j * step) if unit == "mL" else j),
                    fill=ink,
                    font=font,
                    anchor="rm",
                )
        draw.text((center, 52), unit, fill=ink, font=font, anchor="mm")
    x, y, z = mesh.vertices.T
    uv = np.column_stack((np.arctan2(y, x) / (2 * np.pi) + 0.5, z / 0.0857 + 0.5))
    # Keep the wrap on the unprinted side, including triangles across the cut.
    corners = uv[mesh.faces]
    wrap = (np.ptp(corners[:, :, 0], axis=1) > 0.5)[:, None] & (corners[:, :, 0] < 0.5)
    verts = mesh.faces.ravel()
    uv = uv[verts]
    uv[:, 0] += wrap.ravel()
    mesh.unmerge_vertices()
    return (
        mesh,
        tm.visual.material.PBRMaterial(
            name="graduations",
            baseColorTexture=image,
            alphaMode="MASK",
            alphaCutoff=0.45,
            metallicFactor=0,
            roughnessFactor=0.38,
        ),
        uv,
    )


def _court_ball(kind):
    import trimesh as tm
    from PIL import Image

    v, u = np.mgrid[:512, :1024]
    a = (u + 0.5) * np.pi / 512 - np.pi
    b = np.pi / 2 - (v + 0.5) * np.pi / 512
    x, y, z = np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)
    rng = np.random.default_rng(247)
    noise = rng.standard_normal(v.shape)
    if kind == "basketball":
        angle = np.arctan2(z, y)
        curve = abs(abs(np.arcsin(x)) - 0.47 - 0.23 * np.cos(2 * angle))
        dist = np.minimum(curve, np.minimum(abs(z), abs(y)))
        width = 0.016
        ink = [28, 24, 18]
        pebble = np.sin(1.36 * u + 0.31 * noise + 1.5 * np.cos(v * 1.35)) + np.cos(v * 1.35)
        texture = 0.19 * pebble
    else:
        dist = abs(b - 0.91 * np.sin(2 * a)) / np.sqrt(
            1 + (1.82 * np.cos(2 * a) / np.maximum(0.58, np.cos(b))) ** 2
        )
        width = 0.044 if kind == "felt" else 0.014
        ink = [235, 234, 209] if kind == "felt" else [114, 70, 50]
        texture = noise * (0.17 if kind == "felt" else 0.055)
    seam = np.clip((width - dist) * 350 + 0.5, 0, 1)
    pigment = stock(kind)[0]
    base = np.array(tuple(bytes.fromhex(pigment)))
    image = base + (ink - base) * seam[:, :, None] + (3 * noise + texture * 22)[:, :, None]
    depth = texture * (1 - seam) - 0.52 * np.exp(-((dist / width) ** 2))
    dy, dx = np.gradient(depth)
    normals = np.stack([-dx, dy, np.ones_like(x)], axis=2)
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)

    def pixels(arr):
        return Image.fromarray(np.clip(8 * np.round(arr / 8), 0, 255).astype("uint8"))

    return tm.visual.material.PBRMaterial(
        name=kind,
        baseColorTexture=pixels(image),
        normalTexture=pixels(127.5 + 127.5 * normals),
        metallicRoughnessTexture=tiles("leather")[2],
        metallicFactor=0,
        roughnessFactor=min(1, stock(kind)[1] * 1.2),
    )
