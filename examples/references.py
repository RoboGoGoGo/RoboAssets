"""Render the reference collection and camera-visible print annotations."""

import json
from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra
from roboassets.reference import SHOWCASE

DOCS = Path(__file__).resolve().parents[1] / "docs"


def capture(renderer, name, eye=(0.56, -1, 0.43), *, opened=False, **options):
    device = None
    if name == "microwave":
        device = ra.Device(name)
        for k in ("2", "0", "GO"):
            device.press(k)
        model = device.snapshot().asset
    else:
        model = ra.reference(name, **options)
    place = ra.Place("example", model)
    center = model.bounds.mean(axis=0)
    scale = max(np.ptp(model.bounds, axis=0))
    if opened and name == "laptop":
        center[2] = 0.105
    light = rg.Light((-0.45, -0.6, 1), tuple(center), scale * 1.6, 3.4)
    view = ra.Visuals([place], light=light, label_resolution=1024 if name == "milk_carton" else 256)
    view.scene.add(
        rg.box((100 * scale, 100 * scale, 0.008)),
        rg.Material((219, 222, 219), 0.78),
        rg.pose((0, 0, -0.004)),
        instance=3000,
    )
    if opened:
        world = ra.make_world([place])
        if name == "scissors":
            world.step({world.key("example.blade", "effort"): 0.18}, steps=30)
        elif name == "laptop":
            world.step({world.key("example.lid", "effort"): 3.0}, steps=65)
        view.update(world)
    cam = rg.Camera(
        tuple(center + np.array(eye) * scale * 2),
        tuple(center),
        near=0.25 * scale,
        far=scale * 25,
        ortho_height=scale * 1.33,
    )
    frame = renderer.render(view.scene, cam)
    return Image.fromarray(frame.rgb), view.annotations(frame)


def main():
    renderer = rg.Renderer(800, 800, shadow_size=1024)
    sheet = Image.new("RGB", (1600, 1456), (248, 248, 246))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 18)
    details = Image.new("RGB", (1600, 800))
    for i, name in enumerate(SHOWCASE):
        eye = (0.49, -1, 0.35)
        if name in (
            "hammer",
            "screwdriver",
            "scissors",
            "wrench",
            "smartphone",
            "keyboard",
            "power_plug",
            "towel",
            "sponge",
            "frying_pan",
        ):
            eye = (0.21, -1, 2.76)
        image, labels = capture(renderer, name, eye, opened=name in ("laptop", "scissors"))
        if name == "milk_carton":
            image.save(DOCS / "carton.png")
            (DOCS / "carton.json").write_text(json.dumps(labels, indent=2) + "\n")
        x, y = 320 * (i % 5), 364 * (i // 5)
        sheet.paste(image.resize((320, 320), Image.Resampling.LANCZOS), (x, y))
        draw.text(
            (x + 160, y + 341),
            name.replace("_", " ").title(),
            font=font,
            fill="#162e36",
            anchor="mm",
        )
        print(name, len(labels))
    image, visible = capture(renderer, "milk_carton", (0, 1, 0))
    assert set(visible) == {"example.print.code"}
    image.save(DOCS / "qr.png")
    for i, kwargs in enumerate(
        ({}, {"texts": {"label": "LAIT ENTIER\n1 L   /   3,5 %\nLOT 718"}, "language": "fr"})
    ):
        image, _ = capture(renderer, "milk_carton", (0.53 if i == 0 else -0.39, -1, 0.24), **kwargs)
        details.paste(image, (800 * i, 0))
    sheet.save(DOCS / "references.jpg", quality=94)
    details.resize((1100, 550), Image.Resampling.LANCZOS).save(DOCS / "packaging.jpg", quality=94)


if __name__ == "__main__":
    main()
