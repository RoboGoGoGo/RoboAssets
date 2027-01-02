"""Portable asset packages. The sidecar preserves semantics unavailable in a target."""

import hashlib
import json
from dataclasses import dataclass, replace
from math import atan2, cos, hypot, pi, sin, tan
from pathlib import Path

import numpy as np

from .model import Asset, Part
from .solids import body_frame
from .surface_maps import surface_key
from .surfaces import has_dimples

_FORMATS = {
    ".glb": "glb",
    ".xml": "mjcf",
    ".mjcf": "mjcf",
    ".urdf": "urdf",
    ".sdf": "sdf",
    ".usd": "usd",
    ".usda": "usd",
    ".usdc": "usd",
    ".json": "json",
    ".ggg": "ggg",
}


@dataclass(frozen=True)
class Report:
    format: str
    losses: tuple[str, ...]
    path: Path
    sidecar: Path | None


def _losses(a, kind):
    if kind == "json":
        return
    if kind == "glb":
        yield "Visual geometry only. Dynamics and constraints require a simulator."
        if any(p.bevel or p.finish.pattern != "plain" for p in a.parts):
            yield "Bevels and procedural material patterns are simplified."
    else:
        if a.specimen:
            yield "Produce folds, calyx and skin maps require the visual GLB or native renderer."
        if a.markings:
            yield "Printed regions require the visual GLB or native renderer."
        if any(has_dimples(a.name, p) for p in a.parts):
            yield "Golf ball dimples require the visual GLB or native renderer."
        if any(p.profile or p.bevel or p.finish.pattern != "plain" for p in a.parts):
            yield "Surface details such as bevels and procedural finishes are simplified."
        if kind != "mjcf" and any(p.profile for p in a.parts):
            yield "Revolved surfaces use cylinders or segmented vessel walls."
        if kind != "mjcf" and a.radial and a.radial.contoured:
            yield "Filled contact contours are approximated by stacked cylinders."
        elif kind != "mjcf" and a.radial:
            yield "Radial contact uses a cylindrical base and tangent boxes for hollow walls."
        if kind != "mjcf" and a.compound and a.specimen:
            yield "Elliptical produce sections use a stack of bounding boxes."
        elif kind != "mjcf" and a.compound:
            yield "Compound contact boxes can overlap at seams."
        if kind == "urdf":
            yield "Contact properties require simulator configuration. Joint effort and speed limits are illustrative."
        if kind == "usd" and a.joints:
            yield "Passive joint damping and resistance need engine-specific tuning."
        if kind == "sdf":
            yield "Surface contact settings depend on the Gazebo physics backend."
    if a.sites and kind != "mjcf":
        yield "Action sites are in the sidecar."
    if a.behavior and not (
        kind == "mjcf"
        and a.behavior
        in ("paired", "ejector", "swivel", "infuser", "locking_tongs", "rolling_wheel")
    ):
        yield f"Behavior {a.behavior!r} requires the native runtime or an equivalent controller."


def export(model, path, *, strict=False):
    """Write a model and a checksum-bound sidecar. Reject known losses in strict mode."""
    path = Path(path)
    if not isinstance(model, Asset) or path.suffix.lower() not in _FORMATS:
        raise ValueError("Expected an Asset and .ggg, .json, .glb, .xml, .urdf, .sdf or USD path")
    kind = _FORMATS[path.suffix.lower()]
    if kind == "ggg":
        from .ggg import dumps

        path.write_bytes(dumps(model))
        return Report(kind, (), path, None)
    losses = tuple(_losses(model, kind))
    if strict and losses:
        raise ValueError(" ".join(losses))
    if kind == "json":
        path.write_text(model.dumps(), encoding="utf-8")
        return Report(kind, losses, path, None)
    if kind == "glb":
        data = _glb(model)
    elif kind == "usd":
        from .usd import serialize

        data = serialize(model, path.suffix.lower())
    else:
        from .robot_xml import serialize

        data = serialize(model, kind)
    aux = path.with_name(path.name + ".robo.json")
    meta = {
        "schema": "roboassets/exchange/1",
        "format": kind,
        "sha256": hashlib.sha256(data).hexdigest(),
        "losses": losses,
        "model": json.loads(model.dumps()),
    }
    path.write_bytes(data)
    aux.write_text(json.dumps(meta, sort_keys=True, allow_nan=False), encoding="utf-8")
    return Report(kind, losses, path, aux)


def import_asset(path):
    """Restore native JSON or a paired export. Reject modified foreign geometry."""
    path = Path(path)
    if path.suffix.lower() == ".ggg":
        from .ggg import loads

        return loads(path.read_bytes())
    if path.suffix.lower() == ".json":
        return Asset.loads(path.read_text(encoding="utf-8"))
    aux = path.with_name(path.name + ".robo.json")
    if not aux.exists():
        raise ValueError("Missing RoboAssets sidecar. For external visual files use import_mesh.")
    meta = json.loads(aux.read_text(encoding="utf-8"))
    if (
        meta.get("schema") != "roboassets/exchange/1"
        or meta.get("format") != _FORMATS.get(path.suffix.lower())
        or meta.get("sha256") != hashlib.sha256(path.read_bytes()).hexdigest()
    ):
        raise ValueError("Sidecar and export do not match")
    return Asset.loads(json.dumps(meta["model"]))


def parent_link(model, name):
    """Return the link carrying each joint, including moving pivots on hand tools."""
    if name == "piston" and model.behavior == "garlic_press":
        return "lever"
    if model.behavior == "infuser" and name in ("left_arm", "right_arm"):
        return "coil"
    return "fixed"


def links(model):
    if model.movable:
        yield "body", None, model.parts
    else:
        for name, joint in [("fixed", None), *((j.name, j) for j in model.joints)]:
            yield name, joint, tuple(p for p in model.parts if p.link == name)


def mass_properties(model, parts):
    """Mass, center and inertia about that center in asset axes."""
    moving = [p for p in parts if p.mass]
    mass = sum(p.mass for p in moving)
    if model.movable and (model.compound or model.radial):
        _, solid = body_frame(model)
        return mass, solid.center, solid.axes @ np.diag(solid.inertia * mass) @ solid.axes.T
    com = sum(np.array(p.center) * p.mass for p in moving) / mass
    inertia = np.zeros((3, 3))
    for p in moving:
        d = p.center - com
        squared = (2 * p.half) ** 2
        unit = (
            np.full(3, 0.4 * p.size[0] ** 2) if len(p.size) == 1 else (squared.sum() - squared) / 12
        )
        if model.behavior == "rolling_wheel" and p.link == "wheel":
            radius, thickness = p.size
            planar = radius**2 / 4 + thickness**2 / 12
            unit = np.array([planar, planar, radius**2 / 2])
        inertia += p.mass * (np.diag(unit) + np.eye(3) * (d @ d) - np.outer(d, d))
    return mass, com, inertia


def primitive(p, collision, *, behavior=None):
    """Return shape, full dimensions (or radius and length), and cylinder axis."""
    if len(p.size) == 1:
        return "sphere", p.size, "z"
    if collision and not (behavior == "rolling_wheel" and p.link == "wheel"):
        return "box", tuple(p.half * 2), "z"
    if p.round_axis:
        i = "xyz".index(p.round_axis)
        return "cylinder", (p.size[(i + 1) % 3] / 2, p.size[i]), p.round_axis
    if len(p.size) == 2:
        return "cylinder", p.size, "z"
    return "box", p.size, "z"


def _shell(model, proxy, finish):
    """Approximate annular sections with tilted tangent boxes in a standalone file."""
    spec = model.radial
    x, y, z = proxy.center
    z -= proxy.size[1] / 2
    if spec.contoured:
        # Portable primitive formats approximate the changing diameter with
        # contiguous disks instead of vessel walls around a hollow centre.
        lower, radius = 0, spec.foot
        for i, (upper, r, _) in enumerate(spec.sections):
            yield (
                Part(
                    f"radial_band_{i}",
                    (x, y, z + (upper + lower) / 2),
                    (max(radius, r), upper - lower),
                    finish,
                    friction=proxy.friction,
                ),
                None,
            )
            lower, radius = upper, r
        return
    base, outer, _ = spec.sections[0]
    if spec.foot:
        yield (
            Part(
                "radial_base",
                (x, y, z + base / 2),
                (max(spec.foot, outer), base),
                finish,
                friction=proxy.friction,
            ),
            None,
        )
    half_angle = pi / spec.sides
    for band, (lower, upper) in enumerate(zip(spec.sections[:-1], spec.sections[1:], strict=True)):
        a, ra, ia = lower
        b, rb, ib = upper
        r0, r1 = (ra + ia) / 2, (rb + ib) / 2
        r = (r0 + r1) / 2
        # On through stock preserve the opening even at abrupt outer steps.
        pitch = atan2(r1 - r0, b - a) if spec.foot else 0
        height = hypot(r1 - r0, b - a) if spec.foot else b - a
        thickness = ((ra - ia) + (rb - ib)) / 2 * cos(pitch)
        size = (thickness, 2 * max(ra, rb) * tan(half_angle), height)
        for k in range(spec.sides):
            yaw = (2 * k + (1 if spec.foot else 0)) * half_angle
            center = (x + r * cos(yaw), y + r * sin(yaw), z + (a + b) / 2)
            yield (
                Part(f"radial_wall_{band}_{k}", center, size, finish, friction=proxy.friction),
                (0, pitch, yaw),
            )


def portable_shapes(model, parts):
    """Yield part, physical flag, primitive and optional XYZ angles for URDF, SDF and USD."""
    from . import flatware

    detailed = model.radial is not None or model.compound
    if detailed:
        proxy = next(p for p in parts if p.collision)
    from .collection import tool_contact

    if (
        model.movable
        and model.name in tool_contact.TOOLS
        and (factor := tool_contact.scale(model)) is not None
    ):
        for piece in tool_contact.portable(model, factor):
            yield piece, False, primitive(piece, False), None
            if model.compound:
                yield piece, True, primitive(piece, True), None
        if not model.compound:
            proxy = next(p for p in parts if p.collision)
            yield proxy, True, primitive(proxy, True), None
        return
    if model.compound and model.specimen:
        from .fresh import specimen_info

        spec = specimen_info(model.specimen)
        sections = (
            rings[i : i + 2] for rings, _ in spec.loft.sweeps(spec) for i in range(len(rings) - 1)
        )
        for i, section in enumerate(sections):
            lo, hi = section.min(axis=(0, 1)), section.max(axis=(0, 1))
            piece = Part(
                f"section_{i}",
                (lo + hi) / 2,
                hi - lo,
                proxy.finish,
                friction=proxy.friction,
            )
            for physical in (False, True):
                yield piece, physical, primitive(piece, physical), None
        return
    shell = None
    through = model.radial is not None and model.radial.foot == 0
    if model.radial and len(model.radial.sections) > 1:
        shell = max(
            (p for p in parts if p.profile), key=lambda p: p.size[0 if through else 1], default=None
        )
    for p in parts:
        # Some vessels have a separately finished inner floor that would be
        # coplanar with the top of the generated disk.
        covered = (
            shell is not None
            and len(p.size) == 2
            and not p.profile
            and p.center[:2] == proxy.center[:2]
            and p.size[0] <= model.radial.sections[0][1]
            and abs(p.size[1] - model.radial.sections[0][0]) < 1e-10
            and abs(p.center[2] - p.size[1] / 2 - proxy.center[2] + proxy.size[1] / 2) < 1e-10
        )
        # Through stock can consist of many annuli (e.g. tyre, rim and bearing).
        # Drawing any of them as a primitive cylinder would seal the bore.
        annulus = through and p.profile and p.center[:2] == proxy.center[:2]
        if p.visible and p is not shell and not covered and not annulus:
            # A single bounding box would fill the arch under the handle and
            # leave the entire length of each tine touching the table.
            visuals = flatware.contacts(model.name, p) if model.name in flatware.PRESSED else (p,)
            for piece in visuals:
                yield piece, False, primitive(piece, False), None
        if not detailed and p.collision:
            yield p, True, primitive(p, True, behavior=model.behavior), None
        elif (model.compound and p.visible) or p.name in model.attachments:
            from .collection.contact import contact_parts

            for piece in contact_parts(model.name, p) if model.compound else (p,):
                yield replace(piece, friction=proxy.friction), True, primitive(piece, True), None
    if model.radial:
        finish = shell.finish if shell else proxy.finish
        for piece, angles in _shell(model, proxy, finish):
            geometry = primitive(piece, False)
            if shell:
                yield piece, False, geometry, angles
            yield piece, True, geometry, angles


def _glb(model):
    from . import captures, imported
    from .stock.striking import BUILDERS

    if (
        model.name.startswith("robocasa_")
        and model.name in imported.rows()
        and model == imported.load(model.name)
    ):
        return imported.member(model.name, "glb")
    if model.name in captures.MODELS:
        return captures.visual(model.name)

    import trimesh as tm

    from . import collection, refrigerators, workbench
    from .collection import tool_contact
    from .cooking import LIDS
    from .drinkware import loop
    from .kitchen_knives import KNIVES
    from .printing import surface, texture
    from .robots import robot_design
    from .robots.bodywork import casings, rotation, skin
    from .surfaces import golf_ball, housing, loft, loop_segment, revolved
    from .textured_goods import GOODS as TEXTURED
    from .trim import shells

    source = model.name.removesuffix("_lid")
    recipe_name = source if source in LIDS else model.name
    recipe_shapes = None
    factor = 1.0
    if recipe_name in collection.VISUALS or recipe_name in tool_contact.TOOLS:
        if tool_contact.is_recorded(model):
            recipe_shapes = tool_contact.recorded(recipe_name).shapes
        elif recipe_name in tool_contact.TOOLS:
            from .collection.tool_contact import scale

            factor = scale(model)
            if factor is not None:
                recipe_shapes = collection.recipe(recipe_name).shapes
        else:
            recipe_shapes = collection.recipe(recipe_name).shapes
    details = shells(model)
    scene = tm.Scene()
    parts = {p.name: p for p in model.parts}
    design = robot_design(model.name)
    panels = casings(model.name)

    def surface_mesh(vertices, faces, normals):
        return tm.Trimesh(
            vertices=vertices.copy(),
            faces=faces.copy(),
            vertex_normals=normals.copy(),
            process=False,
        )

    def add(mesh, p, name, material, uv=None):
        mesh.visual = tm.visual.TextureVisuals(uv=uv, material=material)
        # Z-up metres to glTF Y-up. Preserve node-local origins.
        pose = np.eye(4)
        pose[:3, :3] = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
        pose[:3, 3] = pose[:3, :3] @ p.center
        scene.add_geometry(mesh, node_name=name, geom_name=name, transform=pose)

    for p in model.parts:
        if not p.visible:
            continue
        kind, size, axis = primitive(p, False)
        profile = skin(p, panels.get(p.name))
        f = p.finish
        if mapped := surface_key(model, p):
            from .surface_maps import glb_surface

            mesh, material, uv = glb_surface(mapped, p)
            add(mesh, p, p.name, material, uv)
            continue
        if recipe_shapes is not None:
            from .collection.visual import visual

            shape = recipe_shapes[int(p.name.rsplit("_", 1)[1])]
            mesh, material, uv = visual(shape, p)
            if factor != 1.0:
                mesh.apply_scale(factor)
            add(mesh, p, p.name, material, uv)
            continue
        if model.name in KNIVES and p.name in {"blade", "tang", "bolster", "upper", "lower"}:
            from .kitchen_knives import knife_mesh

            mesh, material, uv = knife_mesh(model.name, p)
            add(mesh, p, p.name, material, uv)
            continue
        if (
            model.name in TEXTURED
            and p.profile
            and (
                p.name == TEXTURED[model.name].shell.name
                or p.name in {"acacia_head", "clay_saucer", "stem", "scar"}
            )
        ):
            from .surface_maps import textured_mesh

            add_mesh, material, uv = textured_mesh(p)
            add(add_mesh, p, p.name, material, uv)
            continue
        if p.name in details:
            vertices, faces, normals, f = details[p.name]
            mesh = surface_mesh(vertices, faces, normals)
        elif profile:
            _, dims, axis = profile.primitive()
            if profile.sections:
                mesh = surface_mesh(*loft(profile.sections))
            elif profile.contour:
                mesh = surface_mesh(*revolved(profile.contour))
            else:
                mesh = housing(profile.kind, dims, axis, profile.edge, angles=profile.angles)
            orient = np.eye(4)
            orient[:3, :3] = rotation(profile.angles)
            mesh.apply_transform(orient)
        elif segment := loop(model.name, p.name):
            mesh = surface_mesh(*loop_segment(size, segment))
        elif p.bevel and kind in ("box", "cylinder"):
            mesh = housing(
                kind,
                size,
                axis,
                p.bevel,
                compact=not design,
                sides=128 if model.name in workbench.FINE_TURNING and max(p.size) > 0.08 else None,
            )
        elif p.profile:
            mesh = surface_mesh(
                *revolved(p.profile, sides=128 if model.name in workbench.FINE_TURNING else 48)
            )
        elif kind == "box":
            mesh = tm.creation.box(size)
        elif has_dimples(model.name, p):
            mesh = surface_mesh(*golf_ball(size[0]))
        elif kind == "sphere":
            mesh = tm.creation.icosphere(radius=size[0])
            mesh.vertex_normals = mesh.vertices / size[0]
        else:
            r, h = size[0], size[1] / 2
            mesh = surface_mesh(*revolved(((0, -h), (r, -h), (r, h), (0, h))))
            orient = np.eye(4)
            orient[:3, :3] = np.roll(np.eye(3), "xyz".index(axis) + 1, axis=0)
            mesh.apply_transform(orient)
        if (
            (
                model.name in workbench.MAPPED
                and (
                    f.pattern in ("oak", "oak_cross", "brushed")
                    or p.name in workbench.INDEX[model.name].coated_parts
                )
                and max(p.size) >= 0.02
            )
            or panels
            and model.name.removeprefix("study_").rpartition("_")[0] in BUILDERS
            and f.pattern in ("oak", "oak_cross", "brushed")
            or model.name in refrigerators.DESIGNS
            and (
                p.name.endswith(("_panel", "_wall"))
                or p.name in {"left", "right", "cap"}
                or f.pattern in ("oak", "oak_cross")
                or f.pattern == "brushed"
                and max(p.size) > 0.45
            )
        ):
            mesh, material, uv = refrigerators.finish_mesh(mesh, p)
            if model.name not in refrigerators.DESIGNS and f.pattern in ("oak", "oak_cross"):
                # Finer, close-grained stock on small wooden parts.
                uv *= 4.5
            if model.name in workbench.MAPPED and f.pattern == "plain":
                uv *= 3
            add(mesh, p, p.name, material, uv)
            continue
        if (
            model.name in {"refrigerator", "espresso_machine"}
            or model.name in refrigerators.DESIGNS
            or model.name in workbench.INDEX
        ) and f == refrigerators.GLASS:
            # The cut edges have their own opaque trim and collision support.
            add(
                mesh,
                p,
                p.name,
                tm.visual.material.PBRMaterial(
                    baseColorFactor=[119, 174, 183, 112],
                    alphaMode="BLEND",
                    doubleSided=True,
                    metallicFactor=0.05,
                    roughnessFactor=0.14,
                ),
            )
            continue
        if model.name == "oven" and p.name == "screen" and "temperature_knob" in parts:
            add(
                mesh,
                p,
                p.name,
                tm.visual.material.PBRMaterial(
                    baseColorFactor=[32, 44, 52, 128],
                    alphaMode="BLEND",
                    doubleSided=True,
                    metallicFactor=0.07,
                    roughnessFactor=0.14,
                ),
            )
            continue
        if model.name == "microwave" and p.name in {"window", "screen", "glass_tray"}:
            from PIL import Image

            # Repeat a perforated shield across the tinted window without
            # generating thousands of tiny individual holes.
            uv = image = None
            color = [104, 165, 164, 125] if p.name == "glass_tray" else [22, 35, 46, 166]
            if p.name == "screen":
                y, x = np.indices((32, 32))
                pixels = np.full((32, 32, 4), (9, 15, 20, 255), dtype=np.uint8)
                pixels[(x - 15.5) ** 2 + (y - 15.5) ** 2 < 13**2, 3] = 0
                image = Image.fromarray(pixels)
                uv = mesh.vertices[:, [0, 2]] / 0.0028
                color = [255, 255, 255, 255]
            add(
                mesh,
                p,
                p.name,
                tm.visual.material.PBRMaterial(
                    baseColorFactor=color,
                    baseColorTexture=image,
                    alphaMode="BLEND",
                    doubleSided=p.name != "screen",
                    metallicFactor=0.08,
                    roughnessFactor=0.16,
                ),
                uv,
            )
            continue
        color = np.rint((np.array(f.rgb) / 255) ** 2.2 * 255).astype(np.uint8)
        add(
            mesh,
            p,
            p.name,
            tm.visual.material.PBRMaterial(
                baseColorFactor=color, metallicFactor=f.metal, roughnessFactor=f.roughness
            ),
        )
    for mark in model.markings:
        from PIL import Image

        p = parts[mark.part]
        v, faces, uv, aspect = surface(p, mark)
        uv[:, 1] = 1 - uv[:, 1]
        im = Image.fromarray(texture(mark, aspect))
        add(
            tm.Trimesh(v, faces, process=False),
            p,
            "print." + mark.name,
            tm.visual.material.PBRMaterial(
                baseColorTexture=im, metallicFactor=0.0, roughnessFactor=0.5
            ),
            uv,
        )
    if recipe_name in collection.VISUALS:
        from .collection.visual import optical_materials

        return scene.export(file_type="glb", tree_postprocessor=optical_materials)
    return scene.export(file_type="glb")


@dataclass(frozen=True)
class ImportedMesh:
    """Exact visual skin and explicit simulation proxy, centered with the bottom at zero."""

    asset: Asset
    skin: object


def import_mesh(path, *, name, mass=None, friction=0.55, scale=1.0, up=None):
    """Load a trusted local GLB, glTF, OBJ or STL as one rigid or stationary object."""
    from dataclasses import replace

    import robographics as rg

    from .model import Finish, Part

    skin = rg.load_asset(path, scale=scale, up=up)
    lo, hi = skin.bounds
    offset = (lo + hi) / 2
    offset[2] = lo[2]
    shifted = []
    for piece in skin.parts:
        pose = piece.local.copy()
        pose[:3, 3] -= offset
        shifted.append(replace(piece, local=pose))
    if mass is not None and (not np.isfinite(mass) or mass <= 0):
        raise ValueError("Supply a positive mass in kg or omit it for a fixed body")
    size = hi - lo
    proxy = Part(
        "proxy",
        (0, 0, size[2] / 2),
        tuple(size),
        Finish((163, 169, 173)),
        "fixed" if mass is None else "body",
        mass or 0.0,
        friction,
    )
    return ImportedMesh(
        Asset(name, [proxy]), replace(skin, parts=tuple(shifted), bounds=skin.bounds - offset)
    )
