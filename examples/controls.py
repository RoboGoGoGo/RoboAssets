"""Render physical controls, shaft motion and live measurements at 20 frames per second."""

import robographics as rg
from catalog import DOCS, render
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra


def main():
    renderer = rg.Renderer(480, 400, shadow_size=1024)
    floor = rg.box((50, 50, 0.01))
    fan, hob, oven, press = [
        ra.Device(n) for n in ("cooling_fan", "gas_hob", "microwave", "bench_screw_press")
    ]
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 17)
    images = []
    for t in range(61):
        value = 4 if t == 3 else (-4 if t == 43 else 0)
        torque = 2.2 if 5 <= t < 16 else (-1.8 if 30 <= t < 36 else 0)
        f = fan.step({"control": value, "dial": torque}, steps=25)
        h = hob.step({"control": value, "valve": torque}, steps=25)
        p = press.step({"control": value}, steps=25)
        m = oven.step(
            {"press_key_0": 2 if t == 3 else 0, "press_key_11": 2 if t == 9 else 0}, steps=25
        )
        if t == 17:
            assert m["load.current"] > 0 and f["air.flow"] > 0 and h["burner.watts"] > 0
        panel = Image.new("RGB", (842, 798), "#132c40")
        draw = ImageDraw.Draw(panel)
        for i, (device, label, reading) in enumerate(
            [
                (
                    fan,
                    "Fan",
                    f"{f['air.flow'] * 1000:.1f} L/s    {f['target.temperature'] - 273.15:.1f} °C",
                ),
                (
                    hob,
                    "Burner",
                    f"{h['burner.watts']:.0f} W    {h['pan.temperature'] - 273.15:.1f} °C",
                ),
                (oven, "Microwave", f"{m['load.current']:.1f} A    {oven.screen}"),
                (
                    press,
                    "Screw press",
                    f"{p['shaft.q'] / 6.283185:.1f} turns    {1000 * p['ram.q']:.1f} mm",
                ),
            ]
        ):
            image = render(renderer, floor, device.place.asset, device=device)
            x, y = (i % 2) * 422, (i // 2) * 399
            panel.paste(image.resize((420, 350), Image.Resampling.LANCZOS), (x, y))
            draw.text((x + 17, y + 374), label, font=font, fill="#92d3fb", anchor="lm")
            draw.text((x + 402, y + 374), reading, font=font, fill="white", anchor="rm")
        images.append(panel)
    images[0].save(
        DOCS / "controls.webp",
        save_all=True,
        append_images=images[1:],
        duration=[450] + [50] * 59 + [1000],
        quality=88,
        loop=0,
    )


if __name__ == "__main__":
    main()
