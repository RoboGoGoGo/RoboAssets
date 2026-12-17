"""Exploded view followed by effort-driven motion of the assembled asset."""

from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.catalog import OAK


def frames():
    frame, *parts = ra.elements.sideboard_parts(finish=OAK)
    offsets = {
        "drawer": (0, -0.82, 0),
        "shelf": (0, -0.44, 0.12),
        "left_door": (-0.65, -0.35, 0.11),
        "right_door": (0.65, -0.35, 0.11),
    }
    unit = ra.Place("unit", ra.assemble("sideboard", [frame, *parts]))
    world = ra.make_world([unit])
    camera = rg.Camera((1.15, -4.66, 2.37), (0, -0.39, 0.43), fovy=22, near=0.1)
    renderer = rg.Renderer(1920, 1152, shadow_size=2048)
    light = rg.Light((-0.36, -0.77, 1), (0, -0.36, 0.4), 1.77, 3.4)

    floor = rg.box((32, 32, 0.02))

    def preview(places):
        v = ra.Visuals(places, light=light)
        v.scene.add(
            floor,
            rg.Material((208, 210, 207), 0.62, 0, "stone"),
            rg.pose((0, 0, -0.01)),
            instance=1000,
        )
        return v

    def capture(v):
        return Image.fromarray(renderer.rgb(v.scene, camera)).resize(
            (960, 576), Image.Resampling.LANCZOS
        )

    for t in np.linspace(1, 0, 22, endpoint=False):
        gap = t * t * (3 - 2 * t)
        positions = [ra.Place("frame", frame)]
        for p in parts:
            positions.append(ra.Place(p.name, p.asset, p.center + gap * np.array(offsets[p.name])))
        yield capture(preview(positions))
    visuals = preview([unit])
    for i in range(45):
        if i:
            sign = 1 if i <= 22 else -1
            world.step(
                {
                    world.key("unit." + j.name, "effort"): sign * (15 if j.pivot is None else 4.1)
                    for j in unit.asset.joints
                },
                steps=11,
            )
        visuals.update(world)
        yield capture(visuals)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs"
    path.mkdir(exist_ok=True)
    images = list(frames())
    images[0].save(path / "assembly.jpg", quality=96)
    images[0].save(
        path / "assembly.webp",
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=[750] + [65] * 21 + [550] + [65] * 21 + [800] + [65] * 21 + [450],
        quality=86,
    )
