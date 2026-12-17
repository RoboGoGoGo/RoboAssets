"""Render three poses of a screw cap with changing rotation and height."""

from pathlib import Path

import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra


def main():
    c = ra.ScrewCap(ra.reference("water_bottle"))
    renderer = rg.Renderer(640, 520, shadow_size=1024)
    sheet = Image.new("RGB", (1920, 600), (250, 250, 249))
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    draw = ImageDraw.Draw(sheet)
    target = (0, 0, c.seat + 0.012)
    camera = rg.Camera((0.11, -0.2, c.seat + 0.152), target, near=0.01, far=2, ortho_height=0.104)
    light = rg.Light((-0.6, -0.4, 1), target, 0.14, 3.1)
    for i, (steps, lift, title) in enumerate(
        ((0, 0, "Seated"), (105, 0, "Turning"), (600, 0.018, "Released and lifted"))
    ):
        if steps:
            c.step(0.4, steps=steps)
        view = ra.Visuals(c.placements(lift=lift), light=light)
        view.scene.add(
            rg.box((6, 6, 0.01)),
            rg.Material((200, 206, 211), 0.72),
            rg.pose((0, 0, -0.005)),
            instance=1000,
        )
        frame = renderer.render(view.scene, camera)
        sheet.paste(Image.fromarray(frame.rgb), (640 * i, 0))
        draw.text((640 * i + 320, 560), title, anchor="mm", font=font, fill="#17333e")
        print(title, c.angle, c.rise)
    sheet.resize((1200, 375), Image.Resampling.LANCZOS).save(
        Path(__file__).resolve().parents[1] / "docs" / "screw-cap.jpg", quality=95
    )


if __name__ == "__main__":
    main()
