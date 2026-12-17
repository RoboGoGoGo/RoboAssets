"""Render a contact sheet with one orthographic close-up per movable object."""

from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra
from roboassets.catalog import BRASS, INK, IVORY, OAK, RED, TEAL

GOODS = [
    ("bowl", TEAL),
    ("vase", RED),
    ("planter", IVORY),
    ("carafe", TEAL),
    ("thermos", RED),
    ("mill", OAK),
    ("soap", IVORY),
    ("tumbler", TEAL),
    ("lunchbox", RED),
    ("sponge", TEAL),
    ("book", TEAL),
    ("phone", BRASS),
    ("remote", INK),
    ("parcel", TEAL),
    ("cutting_board", INK),
]


def gallery():
    sheet = Image.new("RGB", (3000, 1890), (244, 244, 242))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=32)
    renderer = rg.Renderer(600, 540, shadow_size=1024)
    for index, (kind, material) in enumerate(GOODS):
        asset = ra.item(kind, finish=material)
        center = asset.bounds.mean(axis=0)
        extent = np.ptp(asset.bounds, axis=0)
        scale = max(extent)
        light = rg.Light((-0.45, -0.55, 1), tuple(center), scale, 3.6)
        visuals = ra.Visuals([ra.Place("sample", asset)], light=light)
        visuals.scene.add(
            rg.box((5, 5, 0.02)),
            rg.Material((223, 222, 213), 0.65),
            rg.pose((0, 0, -0.01)),
            instance=100,
        )
        elevation = 1.9 if extent[2] < 0.6 * scale else 0.67
        camera = rg.Camera(
            (0.75, -1.55, elevation), tuple(center), near=0.1, ortho_height=1.42 * scale
        )
        image = Image.fromarray(renderer.rgb(visuals.scene, camera))
        x, y = index % 5 * 600, index // 5 * 630
        sheet.paste(image, (x, y))
        draw.text((x + 300, y + 585), kind, fill=(34, 50, 54), font=font, anchor="mm")
    return sheet.resize((1500, 945), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    gallery().save(Path(__file__).resolve().parents[1] / "docs" / "goods.jpg", quality=94)
