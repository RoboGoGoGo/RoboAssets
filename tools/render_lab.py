"""Render a RoboPhysics Studio frame with Blender 4.5 Cycles (CPU)."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def finish(spec):
    color, metal, rough, pattern, water, fabric = spec
    mat = bpy.data.materials.new("RoboAssets finish")
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    base = np.array(color) ** 2.2
    shader.inputs["Base Color"].default_value = (*base, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    if water:
        shader.inputs["Transmission Weight"].default_value = 0.86
        shader.inputs["IOR"].default_value = 1.333
        shader.inputs["Roughness"].default_value = 0.045
        shader.inputs["Base Color"].default_value = (0.48, 0.84, 0.99, 1)
        return mat
    if fabric:
        shader.inputs["Sheen Weight"].default_value = 0.38
    elif metal < 0.3 and pattern != 5:
        shader.inputs["Coat Weight"].default_value = 0.18
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    link(coord.outputs["Object"], mapping.inputs["Vector"])
    scale = {2: (1, 20, 40), 3: (30, 1, 16), 4: (1, 40, 32)}.get(pattern, (1, 1, 1))
    mapping.inputs["Scale"].default_value = scale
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
    link(ramp.outputs["Color"], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.00012 if fabric or pattern == 5 else 0.000035
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def geometry(group):
    mat = finish(group["finish"])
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


def render(source, target):
    if target.exists():
        raise FileExistsError(target)
    data = json.loads(source.read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1200, 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world = bpy.data.worlds.new("Soft daylight")
    scene.world.color = (0.37, 0.41, 0.48)
    for group in data["groups"]:
        geometry(group)
    bpy.context.view_layer.update()
    corners = np.array(
        [obj.matrix_world @ Vector(p) for obj in scene.objects for p in obj.bound_box]
    )
    center = Vector((corners.max(axis=0) + corners.min(axis=0)) / 2)
    width = float(np.linalg.norm(np.ptp(corners, axis=0)))
    bpy.ops.mesh.primitive_plane_add(
        size=width * 100, location=(*center.xy, min(corners[:, 2]) - width * 0.001)
    )
    bpy.context.object.data.materials.append(
        finish([[0.73, 0.74, 0.76], 0.12, 0.58, 0, False, False])
    )
    bpy.ops.object.camera_add(location=center + Vector(data["eye"]) * (2.3 * width))
    camera = scene.camera = bpy.context.object
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.clip_start = width / 100
    camera.data.clip_end = width * 200
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view

    uv = np.array([world_to_camera_view(scene, camera, Vector(p)) for p in corners])
    camera.data.lens *= 0.432 / np.max(np.abs(uv[:, :2] - 0.5))
    for direction, power, size, tint in [
        ((-1.0, -1.1, 1.65), 78, 1.4, (1, 0.91, 0.82)),
        ((1.3, -0.25, 0.7), 24, 0.65, (0.75, 0.87, 1)),
        ((0.3, 1.3, 1.2), 64, 0.55, (1, 1, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=center + Vector(direction) * width)
        lamp = bpy.context.object
        lamp.rotation_euler = (center - lamp.location).to_track_quat("-Z", "Y").to_euler()
        lamp.data.shape = "RECTANGLE"
        lamp.data.size = width * size
        lamp.data.size_y = width * 1.3
        lamp.data.energy = power * width**2
        lamp.data.color = tint
    scene.render.filepath = str(target.resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    render(*map(Path, sys.argv[sys.argv.index("--") + 1 :]))
