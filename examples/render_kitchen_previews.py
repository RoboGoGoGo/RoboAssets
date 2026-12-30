"""Build a batch of floor-plan gallery images using the local Blender executable."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    from generate_kitchens import scene_glb

    from roboassets.kitchen_design import ORDER, kitchen, plan_seed

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--rooms", action="store_true", help="Render the fixed room gallery")
    modes.add_argument("--homes", action="store_true", help="Render the residential gallery")
    parser.add_argument("--blender", default="blender")
    parser.add_argument(
        "--output",
        type=Path,
    )
    parser.add_argument(
        "plans", nargs="*", type=int, help="Zero-based plan indices. Defaults to all plans."
    )
    args = parser.parse_args()
    if args.rooms:
        from roboassets import ENVIRONMENTS as ORDER
        from roboassets import place_environment
    elif args.homes:
        from roboassets.residential import ORDER, residential
    if args.output is None:
        args.output = (
            Path(__file__).resolve().parents[1]
            / "studio/public"
            / (
                "room-previews"
                if args.rooms
                else "home-previews"
                if args.homes
                else "kitchen-previews"
            )
        )
    args.output.mkdir(parents=True, exist_ok=True)
    # Reuse shared appliance and pantry geometry across this gallery.
    meshes = {}
    plans = args.plans or list(range(len(ORDER)))
    for start in range(0, len(plans), 6):
        with TemporaryDirectory() as work:
            batch = plans[start : start + 6]
            for i in batch:
                if args.rooms:
                    places = place_environment(ORDER[i])
                else:
                    room = residential(i) if args.homes else kitchen(plan_seed(i), produce=True)
                    places = [
                        p for p in room.places if p.name not in {"ceiling", "kitchen_enclosure"}
                    ]
                if not args.homes and not args.rooms:
                    from roboassets.cooking import cooking_setup

                    places = cooking_setup(places)
                (Path(work) / f"{i}.glb").write_bytes(scene_glb(places, meshes=meshes))
            subprocess.run(
                [
                    args.blender,
                    "-b",
                    "--factory-startup",
                    "--python-exit-code",
                    "1",
                    "--python",
                    str(Path(__file__).resolve()),
                    "--",
                    "render",
                    work,
                    str(args.output.resolve()),
                    *map(str, batch),
                ],
                check=True,
            )
            if args.rooms:
                for i in batch:
                    (args.output / f"{i}.webp").replace(args.output / f"{ORDER[i]}.webp")


def render(source, output):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 864
    scene.render.resolution_y = 576
    scene.world = bpy.data.worlds.new("world")
    scene.world.color = (0.72, 0.75, 0.8)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = {o.name: o for o in scene.objects if o.type == "MESH"}
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start = 0.0001
    lights = []
    for pos in [(0.45, -0.65, 1.4), (-1, -0.2, 1.2)]:
        bpy.ops.object.light_add(type="AREA")
        lights.append((bpy.context.object, Vector(pos)))
    angle = (0.29, -1.25, 1.03)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in meshes.values() for v in o.bound_box]
    cam.rotation_euler = (-Vector(angle)).to_track_quat("-Z", "Y").to_euler()
    rotation = cam.rotation_euler.to_matrix()
    coords = [rotation.transposed() @ p for p in pts]
    lo, hi = [Vector(f(p[k] for p in coords) for k in range(3)) for f in (min, max)]
    target = rotation @ ((lo + hi) / 2)
    span = max((hi - lo).x, 1.5 * (hi - lo).y)
    cam.location = target + Vector(angle) * span * 3
    cam.data.ortho_scale = span * 1.055
    for k, (light, pos) in enumerate(lights):
        light.location = target + pos * span
        light.data.energy = [35, 14][k] * span**2
        light.data.shape = "DISK"
        light.data.size = 1.3 * span
        light.rotation_euler = (-pos).to_track_quat("-Z", "Y").to_euler()
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 93
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1 :][:1] == ["render"]:
        folder, out, *ids = sys.argv[sys.argv.index("--") + 2 :]
        for number in ids:
            render(Path(folder) / f"{number}.glb", Path(out) / f"{number}.webp")
    else:
        main()
