"""Turn the valve, collect the jet and close the tap. Render actual particle poses."""

from pathlib import Path

import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra


def main():
    tap = ra.FaucetScene()
    view = tap.visuals(light=rg.Light((-0.25, -0.55, 1), (0, -0.1, 0.14), 0.55, 3.4))
    view.scene.add(
        rg.box((3, 3, 0.05)),
        rg.Material((204, 212, 215), 0.48, 0, "stone"),
        rg.pose((0, 0, -0.025)),
        instance=3000,
    )
    camera = rg.Camera((0.52, -0.54, 0.36), (0, -0.092, 0.142), near=0.015, ortho_height=0.39)
    renderer = rg.Renderer(1440, 900, shadow_size=2048)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 19)
    frames = []
    for i in range(57):
        if i:
            torque = 4 if i <= 6 else (-4 if 35 <= i <= 42 else 0)
            tap.step(torque, steps=10)
        view.update()
        data = tap.volumes()
        frame = renderer.render(view.scene, camera)
        if i == 25:
            assert (frame.instance == view.labels["water"]).sum() > 50
        panel = Image.new("RGB", (800, 562), "#132c40")
        panel.paste(Image.fromarray(frame.rgb).resize((800, 500), Image.Resampling.LANCZOS))
        draw = ImageDraw.Draw(panel)
        for x, label, val in (
            (24, "Flow", f"{tap.flow * 1e6:.1f} mL/s"),
            (315, "Cup", f"{data['vessels']['cup'] * 1e6:.1f} mL"),
            (535, "Outside", f"{data['outside'] * 1e6:.1f} mL"),
        ):
            draw.text((x, 530), label, font=font, fill="#92d3fb", anchor="lm")
            draw.text(
                (x + draw.textlength(label, font=font) + 12, 530),
                val,
                font=font,
                fill="white",
                anchor="lm",
            )
        frames.append(panel)
    dest = Path(__file__).resolve().parents[1] / "docs" / "faucet.webp"
    frames[0].save(
        dest,
        save_all=True,
        append_images=frames[1:],
        duration=[600] + [50] * 55 + [1300],
        quality=88,
        loop=0,
    )
    print(tap.volumes(), tap.dilation_corrections, tap.liquid.corrections)


if __name__ == "__main__":
    main()
