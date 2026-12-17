"""Render three independent contact experiments with RoboGraphics and Pillow."""

from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra
from roboassets.solids import body_frame

DOCS = Path(__file__).resolve().parents[1] / "docs"


def experiment(renderer, angle):
    if angle is None:
        unit = ra.Place("unit", ra.load("parallel_gripper", fidelity="L2"))
        pin = ra.Place("pin", ra.load("square_dowel", fidelity="L1"), (0, 0, 0.038))
        target = (0, 0, 0.076)
        span = 0.208
    else:
        unit = ra.Place("unit", ra.load("fork_receiver"))
        pin = ra.Place("pin", ra.load("fork_pin", fidelity="L1"), (0, 0, 0.103), angle)
        target = (0.036, 0, 0.083)
        span = 0.264
    world = ra.make_world([unit, pin], dt=0.002)
    light = rg.Light((-0.45, -0.6, 1), target, span * 1.4, 3.6)
    view = ra.Visuals([unit, pin], light=light)
    view.scene.add(
        rg.box((5, 5, 0.01)),
        rg.Material((227, 230, 225), 0.64),
        rg.pose((0, 0, -0.005)),
        instance=100,
    )
    camera = rg.Camera((0.33, -0.93, 0.69), target, near=0.3, far=2, ortho_height=span)
    local, _ = body_frame(pin.asset)
    state = world.observe()
    for t in range(51):
        if t:
            forces = {} if angle is not None else {world.key("unit.left", "effort"): 2.5}
            state = world.step(forces, steps=2)
        view.update(world, state)
        image = Image.fromarray(renderer.render(view.scene, camera).rgb)
        if angle is None:
            gap = 0.09 - sum(state[world.key("unit." + s, "q")] for s in ("left", "right"))
            label = f"Jaw gap  {1000 * gap:.0f} mm"
        else:
            z = state[world.key("pin.body", "position")][2] - local[2, 3]
            label = f"Insertion  {max(0, 0.062 - z) * 1000:.0f} mm"
        yield image, label


def main():
    renderer = rg.Renderer(760, 632, shadow_size=1024)
    clips = [experiment(renderer, angle) for angle in (0, np.pi / 4, None)]
    titles = ["Aligned fork pin", "Pin turned 45°", "Paired jaws"]
    frames = []
    heading = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    value = ImageFont.truetype("DejaVuSans.ttf", 19)
    for panels in zip(*clips, strict=True):
        frame = Image.new("RGB", (1144, 405), (19, 40, 48))
        draw = ImageDraw.Draw(frame)
        for i, (image, label) in enumerate(panels):
            x = 382 * i
            frame.paste(image.resize((380, 316), Image.Resampling.LANCZOS), (x, 46))
            draw.text((x + 190, 23), titles[i], font=heading, anchor="mm", fill="white")
            draw.text((x + 190, 382), label, font=value, anchor="mm", fill=(142, 226, 201))
        frames.append(frame)
    print([label for image, label in panels])
    frames[0].save(
        DOCS / "contact.webp",
        save_all=True,
        append_images=frames[1:],
        duration=[640] + [56] * (len(frames) - 2) + [1450],
        loop=0,
        quality=91,
        method=5,
    )


if __name__ == "__main__":
    main()
