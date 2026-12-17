"""Render the complete shelf sets using the same placements as the simulator."""

from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra


def render(renderer, places):
    low, high = np.stack([p.bounds for p in places]).transpose(1, 0, 2)
    low, high = low.min(0), high.max(0)
    center = (high + low) / 2
    scale = max(high - low)
    light = rg.Light((-0.52, -0.59, 1), tuple(center), scale * 1.4, 3.6)
    view = ra.Visuals(places, light=light)
    view.scene.add(
        rg.box((max(5, 6 * scale), max(5, 6 * scale), 0.01)),
        rg.Material((225, 220, 207), 0.8),
        rg.pose((0, 0, min(0, low[2]) - 0.005)),
        instance=1000,
    )
    eye = center + np.array([1.1, -2.6, 3 if high[2] < 0.3 * scale else 1.9]) * scale * 2
    image = None
    for factor in (1.7, 1.45, 1.25, 1.1, 1, 0.9, 0.8, 0.7):
        camera = rg.Camera(
            tuple(eye), tuple(center), near=scale, far=scale * 15, ortho_height=scale * factor
        )
        frame = renderer.render(view.scene, camera)
        mask = (frame.instance > 0) & (frame.instance != 1000)
        if (
            not mask.any()
            or mask[:75].any()
            or mask[-75:].any()
            or mask[:, :35].any()
            or mask[:, -35:].any()
        ):
            break
        image = Image.fromarray(frame.rgb)
    if image is None:
        raise ValueError("Missing or clipped set")
    return image


def main():
    renderer = rg.Renderer(960, 720, shadow_size=1024)
    kitchen = (
        *ra.place_set("butter_service", (-0.145, -0.12, 0)),
        *ra.place_set("bento", (0.12, -0.12, 0)),
        *ra.place_set("steamer", (0, 0.09, 0)),
    )
    groups = {"Kitchen": kitchen}
    for name in (
        "entryway",
        "home_media",
        "oral_care",
        "writing_supplies",
        "cordless_tools",
        "laundry_day",
        "wooden_railway",
        "pet_supplies",
    ):
        groups[name.replace("_", " ").title()] = ra.place_set(name)
    gallery = Image.new("RGB", (3 * 980 + 20, 3 * 827 + 20), (248, 247, 243))
    draw = ImageDraw.Draw(gallery)
    font = ImageFont.load_default(size=44)
    for i, (label, places) in enumerate(groups.items()):
        x, y = 20 + i % 3 * 980, 20 + i // 3 * 827
        gallery.paste(render(renderer, places), (x, y))
        draw.text((x + 480, y + 767), label, anchor="mm", font=font, fill=(30, 51, 56))
    gallery.thumbnail((1764, 1500), Image.Resampling.LANCZOS)
    gallery.save(Path(__file__).resolve().parents[1] / "docs" / "everyday.jpg", quality=94)


if __name__ == "__main__":
    main()
