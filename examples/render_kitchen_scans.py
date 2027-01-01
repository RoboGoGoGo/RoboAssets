"""Render the same dining nook twice using the kitchen camera meshes."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import robographics as rg
from check_kitchen_surfaces import LIGHT
from PIL import Image

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]


def dining():
    recipe = json.loads((ROOT / "examples/townhouse-market.json").read_text())
    renderer = rg.Renderer(1380, 700, shadow_size=2048)
    sheet = Image.new("RGB", (1380, 1404), "white")
    for y, choice in [(0, recipe), (704, ra.sample_scans(recipe))]:
        room = ra.kitchen(**choice)
        table = next(p for p in room.places if p.name == "table")
        x, y0, _ = table.center
        places = [
            p
            for p in room.places
            if p is table
            or (
                abs(p.center[0] - x) < 0.55 and abs(p.center[1] - y0) < 0.38 and p.center[2] == 0.76
            )
        ]
        view = ra.Visuals(places, light=LIGHT, kitchen_detail=True)
        view.scene.add(
            rg.box((4, 4, 0.02)),
            rg.Material((220, 212, 196), 0.75),
            rg.pose((x, y0, -0.01)),
            instance=99,
        )
        camera = rg.Camera(
            (x + 0.45, y0 - 1.2, 1.84), (x, y0, 0.8), ortho_height=0.69, exposure=1.13
        )
        result = 0
        for i in range(16):
            angle = i * np.pi * (3 - np.sqrt(5))
            r = 0.6 * np.sqrt((i + 0.5) / 16)
            view.scene.light = replace(
                LIGHT, direction=(-0.53 + r * np.cos(angle), -0.62 + r * np.sin(angle), 1)
            )
            image = renderer.render(view.scene, camera)
            if not i:
                assert set(view.labels.values()) <= set(np.unique(image.instance))
            result += (image.rgb / 255.0) ** 2.2
        sheet.paste(
            Image.fromarray(np.rint(255 * (result / 16) ** (1 / 2.2)).astype(np.uint8)), (0, y)
        )
    sheet.save(ROOT / "docs/kitchen-scans.webp", quality=96)


if __name__ == "__main__":
    dining()
