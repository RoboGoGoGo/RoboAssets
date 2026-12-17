"""Render simulated particles. Requires RoboGraphics, Pillow and DejaVu Sans."""

from pathlib import Path

import robographics as rg
from PIL import Image, ImageDraw, ImageFont
from pour import pour

import roboassets as ra


def frames():
    images = []
    renderer = rg.Renderer(1920, 1152, shadow_size=2048)
    camera = rg.Camera((0.20, -0.54, 0.51), (-0.016, 0, 0.095), fovy=24, near=0.02)
    text = ImageFont.truetype("DejaVuSans.ttf", 18)
    number = ImageFont.truetype("DejaVuSans-Bold.ttf", 21)
    visuals = None
    markers = []

    def record(sim, t):
        nonlocal visuals
        if visuals is None:
            visuals = ra.Visuals(
                sim.places, light=rg.Light((-0.48, -0.43, 1), (0, 0, 0.075), 0.36, 3.2)
            )
            visuals.scene.add(
                rg.box((6, 6, 0.04)),
                rg.Material((207, 196, 179), 0.8, 0, "stone"),
                rg.pose((0, 0, -0.02)),
                instance=11,
            )
            drop = rg.sphere(0.0028, 14)
            water = rg.Material((15, 135, 215), 0.22, 0.12)
            markers.extend(visuals.scene.add(drop, water, instance=12) for _ in sim.water.x)
        for marker, point in zip(markers, sim.water.x + sim.origin, strict=True):
            marker[:3, 3] = point
        # Convert principal frames to placement frames for the visual meshes.
        for place, body in zip(sim.places, sim.bodies, strict=True):
            rotation = body.rotation @ body.solid.axes.T
            position = body.position - rotation @ body.solid.center
            visuals._move(place.name + ".body", rg.pose(position, rotation))
        image = Image.fromarray(renderer.rgb(visuals.scene, camera)).resize(
            (960, 576), Image.Resampling.LANCZOS
        )
        canvas = Image.new("RGB", (960, 640), "#13283a")
        canvas.paste(image)
        draw = ImageDraw.Draw(canvas)
        held, outside = sim.volumes()
        for x, name, value in (
            (26, "Time", f"{t:.2f} s"),
            (217, "Cup", f"{held['source'] * 1e6:.1f} mL"),
            (451, "Bowl", f"{held['target'] * 1e6:.1f} mL"),
            (702, "Outside", f"{outside * 1e6:.1f} mL"),
        ):
            draw.text((x, 607), name, font=text, fill="#b7d5e6", anchor="lm")
            draw.text(
                (x + draw.textlength(name, font=text) + 14, 607),
                value,
                font=number,
                fill="white",
                anchor="lm",
            )
        images.append(canvas)

    pour(record)
    return images


if __name__ == "__main__":
    images = frames()
    dest = Path(__file__).resolve().parents[1] / "docs" / "pour.webp"
    images[0].save(
        dest,
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=[650] + [55] * (len(images) - 2) + [1400],
        quality=90,
    )
