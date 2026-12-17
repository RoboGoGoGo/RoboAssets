"""Two independent simulations. Rebuild the visible triangles from each solver's nodes."""

from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra


def render(renderer, body, groups, scale, center, eye, pins=False):
    scene = rg.Scene(rg.Light((-0.4, -0.6, 1), center, 1.35 * scale, 3.2))
    scene.add(
        rg.box((4, 4, 0.01)),
        rg.Material((204, 213, 218), 0.65),
        rg.pose((0, 0, -0.005)),
        instance=10,
    )
    for finish, faces in groups.items():
        if pins:
            # Both sides of the fabric are visible when a sleeve folds over.
            a, b, c = body.x[faces].transpose(1, 0, 2)
            back = (np.cross(b - a, c - a) * (np.subtract(eye, center))).sum(axis=1) < 0
            faces = faces.copy()
            faces[back] = faces[back, ::-1]
        scene.add(rg.Mesh(body.x, faces), rg.Material(finish.rgb, finish.roughness), instance=1)
    if pins:
        for point in body.x[body.pinned]:
            scene.add(rg.sphere(0.018), rg.Material((240, 160, 65)), rg.pose(point), instance=2)
    else:
        scene.add(
            rg.cylinder(0.029, 0.004, 0.0006),
            rg.Material((49, 79, 93), 0.28, 0.55),
            rg.pose((0, 0, body.targets[body.pinned, 2].max() + 0.002)),
            instance=2,
        )
    camera = rg.Camera(eye, center, near=0.01, ortho_height=scale)
    frame = renderer.render(scene, camera)
    mask = frame.instance == 1
    assert mask.any() and not mask[[0, -1]].any() and not mask[:, [0, -1]].any()
    return Image.fromarray(frame.rgb).resize((480, 410), Image.Resampling.LANCZOS)


def main():
    renderer = rg.Renderer(960, 820, shadow_size=1536)
    flan, layers = ra.deformable(ra.Place("food", ra.reference("custard_flan")), with_surfaces=True)
    height = flan.x[:, 2].max()
    flan.pinned[:] = flan.x[:, 2] == height
    shirt, fabric = ra.deformable(
        ra.Place("tee", ra.reference("striped_tee")), resolution=7, with_surfaces=True
    )
    for sign in [-1, 1]:
        index = np.argmin(np.linalg.norm(shirt.x[:, :2] - (0.205 * sign, 0.33), axis=1))
        shirt.pinned[index] = True
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 19)
    images = []
    for i in range(61):
        if i:
            for j in range(12):
                phase = (i - 1 + (j + 1) / 12) / 60
                flan.targets[flan.pinned, 2] = height * (1 - 0.26 * np.sin(phase * np.pi) ** 2)
                flan.step(flan.max_dt * 0.7, floor=0)
                lift = 0.5 - 0.5 * np.cos(np.pi * min(1, phase * 1.34))
                shirt.targets[shirt.pinned, 2] = 0.0015 + 0.76 * lift
                shirt.targets[shirt.pinned, 1] = 0.33 - 0.35 * lift
                shirt.step(0.002, floor=0)
        panel = Image.new("RGB", (962, 474), "#132c40")
        panel.paste(render(renderer, flan, layers, 0.092, (0, 0, 0.019), (0.1, -0.29, 0.115)))
        panel.paste(
            render(renderer, shirt, fabric, 1.14, (0, 0, 0.33), (0.3, -2, 1.42), True), (482, 0)
        )
        draw = ImageDraw.Draw(panel)
        draw.text(
            (24, 441),
            f"Custard   /   {flan.x[:, 2].max() * 1000:.1f} mm high",
            font=font,
            fill="white",
            anchor="lm",
        )
        draw.text(
            (507, 441),
            f"T-shirt   /   {shirt.x[:, 2].max() * 100:.1f} cm lift",
            font=font,
            fill="white",
            anchor="lm",
        )
        images.append(panel)
    images[0].save(
        Path(__file__).resolve().parents[1] / "docs" / "deformable.webp",
        save_all=True,
        append_images=images[1:],
        duration=[600] + [50] * 59 + [1300],
        quality=88,
        loop=0,
    )


if __name__ == "__main__":
    main()
