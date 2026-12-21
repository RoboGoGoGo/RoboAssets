"""Render a RoboPhysics Studio frame with Blender 4.5 Cycles (CPU)."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def weave(nodes, link, uv, base, shader):
    """Thread stripes and a double hem in the moving cloth's grid coordinates."""
    def math(op, x, y):
        node = nodes.new("ShaderNodeMath")
        node.operation = op
        for socket, value in zip(node.inputs, (x, y)):
            if isinstance(value, (float, int)):
                socket.default_value = value
            else:
                link(value, socket)
        return node.outputs[0]

    split = nodes.new("ShaderNodeSeparateXYZ")
    link(uv, split.inputs[0])
    stripes, edges = [], []
    for axis, length in zip(split.outputs, (16, 12)):
        edge = math("MINIMUM", axis, math("SUBTRACT", length, axis))
        edges.append(edge)
        stripe = math("PINGPONG", axis, 1.0)
        stripes.append(math("LESS_THAN", stripe, .075))
    seam = math("MINIMUM", *edges)
    hem = math("LESS_THAN", math("ABSOLUTE", math("SUBTRACT", seam, .29), 0), .07)
    pattern = math("MAXIMUM", hem, math("MULTIPLY", .54, math("MAXIMUM", *stripes)))
    mix = nodes.new("ShaderNodeMixRGB")
    link(pattern, mix.inputs[0])
    link(base, mix.inputs[1])
    mix.inputs[2].default_value = (.84, .78, .63, 1)
    link(mix.outputs[0], shader.inputs["Base Color"])


def finish(spec, *, tracer=False):
    color, metal, rough, pattern, water, fabric = spec
    mat = bpy.data.materials.new("RoboAssets finish")
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    base = np.array(color) ** 2.2
    shader.inputs["Base Color"].default_value = (*base, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    if pattern == 6:
        shader.inputs["Transmission Weight"].default_value = 1
        shader.inputs["IOR"].default_value = 1.49
        shader.inputs["Base Color"].default_value = (.94, .99, 1, 1)
        return mat
    if water:
        shader.inputs["Transmission Weight"].default_value = 0.67 if tracer else 0.86
        shader.inputs["IOR"].default_value = 1.333
        shader.inputs["Roughness"].default_value = 0.045
        # A blue tracer makes the small free jets visible through the tank.
        tint = (.085, .54, .93) if tracer else (.48, .84, .99)
        shader.inputs["Base Color"].default_value = (*tint, 1)
        return mat
    if fabric:
        shader.inputs["Sheen Weight"].default_value = .24
        shader.inputs["Roughness"].default_value = .81
        shader.inputs["Metallic"].default_value = 0
    elif metal < 0.3 and pattern != 5:
        shader.inputs["Coat Weight"].default_value = 0.18
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    link(coord.outputs["UV" if fabric else "Object"], mapping.inputs["Vector"])
    scale = {2: (1, 20, 40), 3: (30, 1, 16), 4: (1, 40, 32)}.get(pattern, (1, 1, 1))
    mapping.inputs["Scale"].default_value = (.02, .02, .02) if fabric else scale
    noise = nodes.new("ShaderNodeTexNoise")
    link(mapping.outputs["Vector"], noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = {2: 28, 3: 28, 4: 87}.get(pattern, 1750)
    noise.inputs["Detail"].default_value = 3
    ramp = nodes.new("ShaderNodeValToRGB")
    contrast = 0.49 if pattern in (2, 3) else 0.14
    for stop, direction in zip(ramp.color_ramp.elements, [-1, 1], strict=True):
        stop.position = 0.5 + direction * 0.24
        stop.color = (*np.minimum(1, base * (1 + contrast * direction)), 1)
    link(noise.outputs["Fac"], ramp.inputs["Fac"])
    if fabric:
        weave(nodes, link, coord.outputs["UV"], ramp.outputs["Color"], shader)
    else:
        link(ramp.outputs["Color"], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.00012 if fabric or pattern == 5 else 0.000035
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def geometry(group, tracer):
    mat = finish(group["finish"], tracer=tracer)
    xyz = np.asarray(group["xyz"])
    if len(xyz):
        coords = xyz.reshape(-1, 3, 3)
        normals = np.asarray(group["normals"]).reshape(-1, 3, 3)
        faces = np.arange(len(xyz)).reshape(-1, 3)
        cross = np.cross(coords[:, 1] - coords[:, 0], coords[:, 2] - coords[:, 0])
        reverse = (cross * normals.mean(axis=1)).sum(axis=1) < 0
        faces[reverse] = faces[reverse, ::-1]
        mesh = bpy.data.meshes.new("Surface")
        mesh.from_pydata(xyz.tolist(), [], faces.tolist())
        mesh.update()
        if group["finish"][5]:
            # Studio splits each of the 16 by 12 quads in recorded order.
            # Index through faces after any winding corrections.
            corners = np.array([(0, 0), (1, 0), (0, 1), (0, 1), (1, 0), (1, 1)])
            cells = np.indices((16, 12)).reshape(2, -1).T
            uv = (cells[:, None, :] + corners).reshape(-1, 2)
            if len(uv) != len(xyz):
                raise ValueError("Expected the recorded Studio fabric grid")
            layer = mesh.uv_layers.new(name="Weave")
            layer.data.foreach_set("uv", uv[faces].astype("f").ravel())
        mesh.shade_smooth()
        mesh.normals_split_custom_set_from_vertices(group["normals"])
        mesh.materials.append(mat)
        bpy.context.collection.objects.link(bpy.data.objects.new("Assembly", mesh))
    template = None
    for x, y, z, radius in group["spheres"]:
        if template is None:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3)
            template = obj = bpy.context.object
            obj.data.shade_smooth()
            obj.data.materials.append(mat)
        else:
            obj = template.copy()
            bpy.context.collection.objects.link(obj)
        obj.location = (x, y, z)
        obj.scale = (radius,) * 3


def workbench(center, width, level):
    """Brushed optical table. The sockets are entirely below the rig."""
    bpy.ops.mesh.primitive_plane_add(size=width * 100, location=(*center.xy, level))
    table = bpy.context.object
    table.data.materials.append(finish([[.56, .57, .57], .52, .48, 4, False, False]))
    # Machine the counterbores as a single mesh. Limit the patterned area to
    # the camera footprint, and use a coarser pitch on full-sized installations.
    pitch = .05 if width <= .85 else .10 if width <= 1.7 else .20
    r = pitch * .058
    n = min(32, int(np.ceil(1.9 * width / pitch)))
    vertices, faces = [], []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            k = len(vertices)
            for a in range(16):
                x, y = np.cos(a * np.pi / 8), np.sin(a * np.pi / 8)
                for f, z in [(1.24, .015), (1, .11), (.86, .01)]:
                    vertices.append((pitch * i + f * r * x, pitch * j + f * r * y, r * z))
                u, v = k + 3 * a, k + 3 * ((a + 1) % 16)
                for d in (0, 1):
                    faces.append((u + d, v + d, v + d + 1, u + d + 1))
            faces.append(tuple(range(k + 2, k + 48, 3)))
    mesh = bpy.data.meshes.new("Socket rims and dark inserts")
    mesh.from_pydata(vertices, [], faces)
    for grey in (.66, .22, .085):
        mesh.materials.append(finish([[grey] * 3, .65, .39, 0, False, False]))
    mesh.polygons.foreach_set("material_index", np.tile([0, 1] * 16 + [2], (2 * n + 1)**2).astype("i"))
    sockets = bpy.data.objects.new("Bench sockets", mesh)
    bpy.context.collection.objects.link(sockets)
    sockets.location = table.location


def render(source, target, gallery=False):
    if target.exists():
        raise FileExistsError(target)
    data = json.loads(source.read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10 if gallery else 32
    scene.cycles.use_denoising = True
    scene.cycles.transmission_bounces = 12
    scene.cycles.max_bounces = 16
    scene.render.resolution_x, scene.render.resolution_y = (640, 400) if gallery else (1440, 960)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Soft daylight")
    scene.world.color = (0.15, 0.17, 0.21)
    scene.view_settings.look = "AgX - Medium High Contrast"
    tracer = data["example"] in {"touchjet", "twistflow", "liftfilm", "jetspin", "shield", "waterbrake"}
    for group in data["groups"]:
        geometry(group, tracer)
    bpy.context.view_layer.update()
    corners = np.array(
        [obj.matrix_world @ Vector(p) for obj in scene.objects for p in obj.bound_box]
    )
    center = Vector((corners.max(axis=0) + corners.min(axis=0)) / 2)
    width = float(np.linalg.norm(np.ptp(corners, axis=0)))
    workbench(center, width, min(corners[:, 2]) - width * .001)
    bpy.ops.object.camera_add(location=center + Vector(data["eye"]) * (2.3 * width))
    camera = scene.camera = bpy.context.object
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.clip_start = width / 100
    camera.data.clip_end = width * 200
    bpy.context.view_layer.update()
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = (camera.location - center).length
    camera.data.dof.aperture_fstop = max(1.4, 11 / width)
    from bpy_extras.object_utils import world_to_camera_view

    uv = np.array([world_to_camera_view(scene, camera, Vector(p)) for p in corners])
    if data["example"] == "servo":
        # Bounding boxes include empty corners around both circular scales.
        # Fit the actual projected vertices to keep the graduations legible.
        points = np.concatenate([np.asarray(g["xyz"]) for g in data["groups"]])
        local = (points - np.array(camera.location)) @ np.array(camera.matrix_world)[:3, :3]
        proj = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),
                                         x=scene.render.resolution_x, y=scene.render.resolution_y)
        uv = .5 - .5 * np.diag(proj)[:2] * local[:, :2] / local[:, 2:]
        offset = (uv[:, 1].min() + uv[:, 1].max()) * .5 - .5
        uv[:, 1] -= offset
        camera.data.shift_y = (offset * .432 / np.max(np.abs(uv - .5))
                               * scene.render.resolution_y / scene.render.resolution_x)
    camera.data.lens *= 0.432 / np.max(np.abs(uv[:, :2] - 0.5))
    if gallery and data.get("focus"):
        # A closer camera includes both the axle and the goal on the large grid.
        focus = np.asarray(data["focus"])
        span = float(np.linalg.norm(np.ptp(focus, axis=0)))
        camera.location += Vector(focus.mean(axis=0)) - center
        camera.data.lens *= min(2.6, .55 * width / (.22 + span))
    for direction, power, size, tint in [
        ((-1.0, -1.1, 1.65), 90, 1.05, (1, 0.91, 0.82)),
        ((1.3, -0.25, 0.7), 19, 0.47, (0.75, 0.87, 1)),
        ((0.3, 1.3, 1.2), 85, 0.32, (1, 1, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=center + Vector(direction) * width)
        lamp = bpy.context.object
        lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z", "Y").to_euler()
        lamp.data.shape = "RECTANGLE"
        lamp.data.size = width * size
        lamp.data.size_y = width * 1.3
        # Keep the rear strip light out of the brushed plate reflections.
        if data["example"] in {"servo", "gears", "gantry", "heatprobe", "impact"} and direction[1] > 0:
            power *= .24
        lamp.data.energy = power * width**2
        lamp.data.color = tint
    if gallery:
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 95
    scene.render.filepath = str(target.resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--gallery", action="store_true", help="Render a 640 x 400 JPEG")
    render(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])))
