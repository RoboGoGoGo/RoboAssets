"""Render staged meshes from two directions with Blender in background mode."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

folder = Path.cwd() / "build/kitchen"


def render(stem, reference):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6 if reference else 14
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 320 if reference else 640
    scene.render.resolution_y = 230 if reference else 460
    scene.world = bpy.data.worlds.new("world")
    scene.world.color = (0.72, 0.75, 0.8)
    key = stem + ("-ref" if reference else "")
    bpy.ops.import_scene.gltf(filepath=str(folder / (key + ".glb")))
    meshes = {o.name: o for o in scene.objects if o.type == "MESH"}
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start = 0.0001
    lights = []
    for pos in [(-1, -1, 1.8), (1, 0.8, 1.2)]:
        bpy.ops.object.light_add(type="AREA")
        lights.append((bpy.context.object, Vector(pos)))
    working = (
        (-0.55, -0.6, 0.48)
        if not reference and stem in ("scripta", "ribbon", "garnet")
        else (-0.42, 0.68, 0.55)
    )
    for i, angle in enumerate([(0.39, -0.7, 0.53), working]):
        if i and not reference:
            for j in json.loads((folder / (stem + ".json")).read_text())["joints"]:
                amount = j["travel"]
                if j["pivot"]:
                    t = Matrix.Translation(Vector(j["pivot"]))
                    transform = (
                        t
                        @ Matrix.Rotation(amount if amount < 3 else 2.2, 4, Vector(j["axis"]))
                        @ t.inverted()
                    )
                else:
                    transform = Matrix.Translation(Vector(j["axis"]) * amount)
                for member in j["members"]:
                    meshes[member].matrix_world = transform @ meshes[member].matrix_world
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(v) for o in meshes.values() for v in o.bound_box]
        cam.rotation_euler = (-Vector(angle)).to_track_quat("-Z", "Y").to_euler()
        rotation = cam.rotation_euler.to_matrix()
        coords = [rotation.transposed() @ p for p in pts]
        lo, hi = [Vector(f(p[k] for p in coords) for k in range(3)) for f in (min, max)]
        target = rotation @ ((lo + hi) / 2)
        span = max((hi - lo).x, 1.4 * (hi - lo).y)
        cam.location = target + Vector(angle) * span * 3
        cam.data.ortho_scale = span * 1.12
        for k, (light, pos) in enumerate(lights):
            light.location = target + pos * span
            light.data.energy = [49, 25][k] * span**2
            light.data.shape = "DISK"
            light.data.size = 1.3 * span
            light.rotation_euler = (-pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.image_settings.file_format = "WEBP"
        scene.render.image_settings.quality = 93
        scene.render.filepath = str(folder / (key + str(i) + ".webp"))
        bpy.ops.render.render(write_still=True)


for name in sys.argv[sys.argv.index("--") + 1 :]:
    render(name, False)
    render(name, True)
