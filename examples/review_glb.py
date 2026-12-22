"""Render multiple views of downloaded GLBs in an isolated Blender Python process."""

import argparse
from pathlib import Path

import bpy
from mathutils import Vector

VIEWS = {
    "front": (0.4, -1, 0.7),
    "back": (-0.55, 1, 0.35),
    "top": (0, -0.05, 1),
    "underside": (0.2, -0.3, -1),
}


def review(path, output, samples, size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.world = bpy.data.worlds.new("Soft grey")
    scene.world.color = (0.32, 0.33, 0.35)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()
    corners = [
        obj.matrix_world @ Vector(corner)
        for obj in scene.objects
        if obj.type == "MESH"
        for corner in obj.bound_box
    ]
    if not corners:
        raise ValueError(f"No geometry in {path}")
    low, high = (Vector(fn(axis) for axis in zip(*corners, strict=True)) for fn in (min, max))
    center = (low + high) / 2
    span = (high - low).length
    if not span:
        raise ValueError(f"Empty bounds for {path}")
    # Fixed highlights make defects visible as the view crosses the surface.
    for location, width, height, power in (
        ((-0.8, 0.55, 1.5), 1.45, 0.55, 52),
        ((0.85, -0.6, 0.8), 0.28, 1.6, 24),
        ((-0.2, -1, -1), 1.4, 0.5, 38),
    ):
        offset = span * Vector(location)
        bpy.ops.object.light_add(type="AREA", location=center + offset)
        light = bpy.context.object
        light.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        light.data.shape = "RECTANGLE"
        light.data.size, light.data.size_y = width * span, height * span
        light.data.energy = power * span**2
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.clip_start, camera.data.clip_end = span / 100, span * 10
    for label, view in VIEWS.items():
        direction = Vector(view).normalized()
        camera.location = center + direction * span * 2
        rotation = (-direction).to_track_quat("-Z", "Y")
        camera.rotation_euler = rotation.to_euler()
        local = [rotation.inverted() @ (corner - center) for corner in corners]
        camera.data.ortho_scale = 2.15 * max(max(abs(p.x), abs(p.y)) for p in local)
        scene.render.filepath = str(output.resolve() / f"{path.stem}-{label}.png")
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, default=Path("build/review"))
    parser.add_argument("--samples", type=int, default=24)
    parser.add_argument("--size", type=int, default=1200)
    args = parser.parse_args()
    if bpy.app.background is False:
        parser.error("Use a separate Python process with bpy installed.")
    if args.size < 64 or args.samples < 1:
        parser.error("Use at least 64 pixels and one sample.")
    args.output.mkdir(exist_ok=True, parents=True)
    for path in args.files:
        review(path, args.output, args.samples, args.size)


if __name__ == "__main__":
    main()
