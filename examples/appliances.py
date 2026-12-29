"""Open and close four fixtures with joint efforts. Requires the optional engines and Pillow."""

from pathlib import Path

import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.catalog import IVORY, RED, STONE, TEAL


def setup():
    oven = ra.Place("range", ra.oven(), (-0.645, 0, 0))
    washer = ra.Place("washer", ra.dishwasher(), (0.645, 0, 0))
    sink = ra.Place("sink", ra.sink())
    microwave = washer.on("top", "micro", ra.microwave())
    return [
        oven,
        washer,
        sink,
        microwave,
        oven.on("tray_0", "dish", ra.item("plate"), offset=(0, -0.06)),
        microwave.on("floor", "mug", ra.item("cup", finish=RED), offset=(-0.056, -0.04)),
        sink.on("basin", "fruit", ra.item("fruit"), gap=0.16),
        washer.on("basket_1", "cup", ra.item("cup", finish=TEAL), offset=(-0.115, -0.12)),
        washer.on("basket_1", "cup2", ra.item("cup", finish=RED), offset=(0.015, -0.12)),
        washer.on("basket_0", "plate", ra.item("plate"), offset=(-0.115, 0.073)),
    ]


def frames():
    places = setup()
    world = ra.make_world(places, iterations=12)
    visuals = ra.Visuals(places, light=rg.Light((-0.32, -0.85, 1), (0, -0.14, 0.6), 1.64, 3.6))
    for center, size, finish in [
        ((0, 0, -0.02), (10, 10, 0.04), STONE),
        ((0, 0.39, 2), (10, 0.08, 4), IVORY),
    ]:
        visuals.scene.add(
            rg.box(size),
            rg.Material(finish.rgb, finish.roughness, finish.metal, finish.pattern),
            rg.pose(center),
            instance=1000,
        )
    camera = rg.Camera((1.23, -3.89, 2.22), (0, -0.275, 0.48), fovy=25, near=0.1)
    renderer = rg.Renderer(1920, 1280, shadow_size=2048)
    for i in range(85):
        if i:
            sign = 1 if i <= 57 else -1
            forces = {
                "range.door": 11 if sign == 1 else -23,
                "washer.door": 10 if sign == 1 else -24,
                "washer.upper_rack": 4.5 if 27 < i <= 42 else -5.7 if 42 < i <= 57 else 0,
                "micro.door": 1.16 * sign,
                "sink.spout": 0.17 * sign,
            }
            state = world.step({world.key(k, "effort"): v for k, v in forces.items()}, steps=10)
            visuals.update(world, state)
        image = renderer.rgb(visuals.scene, camera)
        yield Image.fromarray(image).resize((960, 640), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs"
    path.mkdir(exist_ok=True)
    images = list(frames())
    images[42].save(path / "appliances.jpg", quality=96)
    images[0].save(
        path / "appliances.webp",
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=[600] + [80] * 41 + [950] + [80] * 41 + [600],
        quality=85,
    )
