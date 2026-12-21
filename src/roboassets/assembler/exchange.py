"""RoboPhysics records and optional standalone GLB meshes share the same poses."""

from io import BytesIO

import numpy as np

from ..exchange import _glb
from .plan import rgb

# The plan is right-handed XYZ with Z up. Only the export boundary uses glTF Y up.
GLTF = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])


def physics(scene):
    bodies = []
    for obj in scene.objects.values():
        row = obj.row
        default_mass = 0.0
        if scene.plan.get("schema") != "robovision/assembly/1" and obj.asset.movable:
            default_mass = sum(p.mass for p in obj.asset.parts)
        if "attached_to" in row:
            default_mass = 0
        mass = float(row.get("mass", default_mass))
        if mass and row.get("decor"):
            raise ValueError(f"Dynamic decoration {obj.name} cannot omit contacts")
        bodies.append(
            {
                "name": obj.name,
                "category": row.get("asset") or row["panel"],
                "role": "dynamic" if mass else "fixed",
                "mass_kg": mass,
                "friction": float(row.get("friction", 0.55)),
                "position": (GLTF @ obj.center).tolist(),
                "rotation": (GLTF @ obj.rotation @ GLTF.T).tolist(),
                "cutaway": row.get("cutaway", False),
                "decor": row.get("decor", False),
                "on": row.get("on"),
                "boxes": [
                    {"center": (GLTF @ c).tolist(), "size": (abs(GLTF) @ size).tolist()}
                    for c, size in obj.boxes
                ],
            }
        )
    # Keep every render node, but give attached geometry only one physical owner.
    by_name = {b["name"]: b for b in bodies}
    for obj in scene.objects.values():
        if "attached_to" not in obj.row:
            continue
        parent = scene.objects[obj.row["attached_to"]]
        child = by_name[obj.name]
        child["attached_to"] = parent.name
        if child["decor"]:
            continue
        axes = parent.rotation.T @ obj.rotation
        if not np.allclose(axes, np.rint(axes), atol=1e-7, rtol=0):
            raise ValueError(f"{obj.name}: collision boxes must align with {parent.name}")
        offset = parent.rotation.T @ (obj.center - parent.center)
        for center, size in obj.boxes:
            by_name[parent.name]["boxes"].append(
                {
                    "center": (GLTF @ (offset + axes @ center)).tolist(),
                    "size": (abs(GLTF @ axes) @ size).tolist(),
                }
            )
        child["decor"] = True
    spec = {
        "schema": "robovision/segmented-physics/1",
        "units": "metres",
        "up": "Y",
        "gravity": [0, -9.81, 0],
        "title": scene.plan.get("title", "Room"),
        "bodies": bodies,
        "lights": scene.plan.get("lights", []),
    }
    if "camera" in scene.plan:
        spec["camera"] = scene.plan["camera"]
    return spec


def catalog_parts(asset):
    import trimesh as tm

    scene = tm.load_scene(BytesIO(_glb(asset)), file_type="glb", process=False)
    result = {}
    for part in asset.parts:
        if not part.visible:
            continue
        pose, geom = scene.graph[part.name]
        mesh = scene.geometry[geom].copy()
        mesh.apply_transform(pose)
        mesh.apply_transform(tm.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        result[part.name] = mesh
    return result


def furniture(obj, parts):
    import trimesh as tm

    origin, scale = obj.origin, obj.scale
    meshes, colors = [], []
    for part in obj.asset.parts:
        if part.name not in obj.parts:
            continue
        mesh = parts[part.name]
        meshes.append(mesh)
        colors.append(np.tile((np.asarray(part.finish.rgb) / 255) ** 2.2, (len(mesh.vertices), 1)))
    # Pack a single selectable mesh per instance, including multipart furniture.
    triangles = []
    start = 0
    for m in meshes:
        triangles.append(m.faces + start)
        start += len(m.vertices)
    mesh = tm.Trimesh(
        (np.vstack([m.vertices for m in meshes]) - origin) * scale,
        np.vstack(triangles),
        process=False,
    )
    normals = np.vstack([m.vertex_normals for m in meshes]) / scale
    mesh.vertex_normals = normals / np.maximum(
        np.linalg.norm(normals, axis=1, keepdims=True), 1e-10
    )
    mesh.visual.vertex_colors = np.rint(np.vstack(colors) * 255).astype(np.uint8)
    return mesh


def texture(style, color):
    """Small seamless material swatches. No source photograph is projected onto the room."""
    from PIL import Image

    y, x = np.mgrid[:256, :256] / 256
    rng = np.random.default_rng(17)
    if style == "oak":
        grain = (
            2
            * np.pi
            * (38 * y + 0.4 * np.sin(2 * np.pi * x) + 0.23 * np.cos(6 * np.pi * x + 18 * np.pi * y))
        )
        value = 1 + 0.034 * np.sin(grain) + 0.016 * np.sin(3 * grain) + 0.03 * np.cos(2 * np.pi * y)
    elif style == "cloth":
        value = 1 + 0.05 * np.sin(2 * np.pi * x * 48) * np.sin(2 * np.pi * y * 48)
    elif style == "rug":
        r = abs(x - 0.5) + abs(y - 0.5)
        value = np.where((abs(r - 0.28) < 0.028) | (abs(r - 0.72) < 0.028) | (r < 0.08), 1.72, 0.93)
    else:
        raise ValueError(f"Unknown panel material {style}")
    value += rng.normal(0, 0.023, x.shape)
    return Image.fromarray(
        np.clip(255 * color ** (1 / 2.2) * value[:, :, None], 0, 255).astype("uint8")
    )


def panel(row):
    import trimesh as tm

    size = np.asarray(row["size"])
    color = (np.asarray(rgb(row["color"])) / 255) ** 2.2
    mesh = tm.creation.box(size)
    style = row["panel"]
    kwargs = {}
    uv = None
    if style == "paint":
        kwargs["baseColorFactor"] = np.r_[color, 1.0]
    else:
        mesh.unmerge_vertices()
        uv = np.zeros((len(mesh.vertices), 2))
        for face, n in zip(mesh.faces, mesh.face_normals, strict=True):
            axes = np.delete(np.arange(3), np.argmax(abs(n)))
            if row.get("grain") == "vertical":
                axes = axes[::-1]
            uv[face] = mesh.vertices[face][:, axes] / (0.21 if style == "rug" else 0.55)
        kwargs["baseColorTexture"] = texture(style, color)
    material = tm.visual.material.PBRMaterial(
        **kwargs,
        metallicFactor=0.0,
        roughnessFactor=0.83,
        emissiveFactor=color * row.get("glow", 0),
    )
    mesh.visual = tm.visual.TextureVisuals(uv=uv, material=material)
    return mesh


def glb_scene(scene):
    import trimesh as tm

    result = tm.Scene()
    library = {}
    for obj in scene.objects.values():
        key = obj.row.get("asset")
        if key:
            if key not in library:
                library[key] = catalog_parts(obj.asset)
            mesh = furniture(obj, library[key])
        else:
            mesh = panel(obj.row)
        transform = np.eye(4)
        transform[:3, :3] = GLTF @ obj.rotation @ GLTF.T
        transform[:3, 3] = GLTF @ obj.center
        mesh.apply_transform(tm.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        result.add_geometry(mesh, node_name=obj.name, geom_name=obj.name, transform=transform)
    return result
