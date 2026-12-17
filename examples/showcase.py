"""Generate the gallery from joint efforts, gravity and contact."""

from pathlib import Path

import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.catalog import OAK, RED


def example():
    places = [
        ra.Place("case", ra.storage(width=0.66), (-0.34, 0, 0)),
        ra.Place("bank", ra.storage(width=0.66, drawers=3, finish=OAK), (0.34, 0, 0)),
        ra.Place("drink", ra.item("bottle"), (0.14, 0.04, 0.9)),
        ra.Place("milk", ra.item("carton", finish=RED), (0.30, 0.06, 0.9), -0.25),
        ra.Place("snack", ra.item("fruit"), (0.47, -0.08, 1.06)),
        ra.Place("cup", ra.item("cup", finish=RED), (-0.42, -0.04, 0.491)),
        ra.Place("can", ra.item("can"), (-0.25, -0.04, 0.491)),
    ]
    world = ra.make_world(places)
    visuals = ra.Visuals(places, light=rg.Light((-0.55, -0.62, 1), (0, 0, 0.45), 1.45, 3.2))
    visuals.scene.add(
        rg.box((100, 100, 0.02)),
        rg.Material((156, 159, 153), 0.6, 0, "stone"),
        rg.pose((0, 0, -0.01)),
        instance=1000,
    )
    camera = rg.Camera((1.3, -2.95, 1.55), (-0.02, -0.15, 0.51), fovy=25)
    renderer = rg.Renderer(1600, 1000, shadow_size=2048)
    for i in range(48):
        effort = 1 if i < 24 else -1
        state = world.step(
            {
                world.key("case.door", "effort"): 3.5 * effort,
                world.key("bank.drawer_1", "effort"): 11.0 * effort,
            },
            steps=8,
        )
        visuals.update(world, state)
        rgb = renderer.rgb(visuals.scene, camera)
        yield Image.fromarray(rgb).resize((800, 500), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    frames = list(example())
    path = Path(__file__).resolve().parents[1] / "docs"
    path.mkdir(exist_ok=True)
    frames[23].save(path / "open.jpg", quality=95)
    frames[0].save(
        path / "storage.webp",
        save_all=True,
        append_images=frames[1:],
        loop=0,
        duration=[80] * 23 + [640] + [80] * 23 + [640],
        quality=85,
    )
