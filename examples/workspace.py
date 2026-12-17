"""Five effort-driven joints and loose equipment on a sliding tray."""

from pathlib import Path

import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.catalog import INK, IVORY, RED, STONE, TEAL


def setup():
    desk = ra.Place("desk", ra.desk(width=1.85, depth=0.84))
    box = desk.on("top", "case", ra.chest(), offset=(0.629, 0.018))
    return [
        desk,
        box,
        box.on("bottom", "sponge", ra.item("sponge"), offset=(0.104, 0.061)),
        box.on("bottom", "lunch", ra.item("lunchbox", finish=RED), offset=(-0.062, 0.035)),
        desk.on("tray", "keys", ra.item("keyboard", finish=IVORY), offset=(-0.073, -0.044)),
        desk.on("tray", "mouse", ra.item("mouse", finish=TEAL), offset=(0.218, -0.044)),
        desk.on("top", "screen", ra.monitor(), offset=(0.046, 0.174)),
        desk.on("top", "notebook", ra.laptop(), offset=(-0.427, -0.119), yaw=0.135),
        desk.on("top", "lamp", ra.lamp(finish=RED), offset=(-0.778, 0.22)),
        desk.on("top", "vase", ra.item("vase", finish=TEAL), offset=(-0.253, 0.297)),
        desk.on("top", "book", ra.item("book", finish=RED), offset=(-0.744, -0.232), yaw=-0.15),
        desk.on("top", "drink", ra.item("thermos", finish=IVORY), offset=(0.336, -0.227)),
        ra.Place("chair", ra.chair(), (1.265, -0.463, 0), yaw=-0.54),
    ]


def frames():
    places = setup()
    world = ra.make_world(places, iterations=12)
    visuals = ra.Visuals(places, light=rg.Light((-0.42, -0.76, 1), (0, -0.08, 0.69), 1.86, 3.2))
    for size, center, finish in [
        ((10, 10, 0.02), (0, 0, -0.01), STONE),
        ((10, 0.08, 4), (0, 0.67, 2), IVORY),
        ((10, 0.024, 0.085), (0, 0.619, 0.0425), INK),
    ]:
        visuals.scene.add(
            rg.box(size),
            rg.Material(finish.rgb, finish.roughness, finish.metal, finish.pattern),
            rg.pose(center),
            instance=1000,
        )
    camera = rg.Camera((1.83, -4.12, 3.36), (0.252, -0.215, 0.56), fovy=22.5, near=0.1)
    renderer = rg.Renderer(2048, 1280, shadow_size=2048)
    for i in range(51):
        if i:
            opening = i <= 25
            effort = {
                "screen.swivel": 0.42,
                "lamp.arm": 0.19,
                "notebook.lid": 1.05 if opening else 0.57,
                "case.lid": 1.75 if opening else 0.94,
                "desk.slide": 5.0 if (i - 1) % 25 < 20 else 0.0,
            }
            state = world.step(
                {world.key(k, "effort"): v if opening else -v for k, v in effort.items()}, steps=10
            )
            visuals.update(world, state)
        yield Image.fromarray(renderer.rgb(visuals.scene, camera)).resize(
            (1024, 640), Image.Resampling.LANCZOS
        )


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs"
    path.mkdir(exist_ok=True)
    images = list(frames())
    images[25].save(path / "workspace.jpg", quality=96)
    images[0].save(
        path / "workspace.webp",
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=[600] + [80] * 24 + [950] + [80] * 24 + [600],
        quality=85,
    )
