"""Render a stocked rack and drawer from simulated poses."""

from pathlib import Path

import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.catalog import INK, IVORY, OAK, RED, STONE, TEAL


def stock():
    rack = ra.Place("rack", ra.rack(width=0.94, depth=0.46, height=0.96, levels=3), (-0.33, 0, 0))
    tray = rack.on("shelf_1", "tray", ra.organizer(height=0.062), offset=(0.14, -0.025))
    bank = ra.Place("bank", ra.storage(drawers=4, finish=OAK), (0.47, 0, 0))
    places = [rack, tray, bank]
    for i, finish in enumerate((RED, IVORY, TEAL)):
        places.append(tray.on(f"cell_{i}", f"jar_{i}", ra.item("jar", finish=finish)))
        places.append(
            rack.on(
                "shelf_0",
                f"carton_{i}",
                ra.item("carton", finish=finish),
                offset=(-0.32 + 0.095 * i, -0.035),
            )
        )
        places.append(
            bank.on(
                "drawer_3_bottom",
                f"spice_{i}",
                ra.item("jar", finish=finish),
                offset=(0.14 * (i - 1), -0.025),
            )
        )
    places.extend(
        [
            rack.on(
                "shelf_0",
                "bin",
                ra.organizer(width=0.42, height=0.17, cells=1, finish=IVORY),
                offset=(0.18, -0.018),
            ),
            rack.on("shelf_1", "drink", ra.item("bottle"), offset=(-0.29, -0.017)),
            rack.on("shelf_1", "milk", ra.item("bottle", finish=IVORY), offset=(-0.175, -0.063)),
            rack.on(
                "shelf_2",
                "fruit_bin",
                ra.organizer(width=0.35, depth=0.24, height=0.057, finish=RED),
                offset=(-0.145, 0.002),
            ),
        ]
    )
    basket = places[-1]
    for i in range(3):
        places.append(basket.on(f"cell_{i}", f"orange_{i}", ra.item("fruit"), gap=0.08 + i * 0.048))
    places.extend(
        [
            bank.on("cap", "cup", ra.item("cup", finish=TEAL), offset=(-0.12, -0.045)),
            bank.on("cap", "dish", ra.item("plate", finish=TEAL), offset=(0.085, 0.02)),
        ]
    )
    return places


def frames():
    places = stock()
    world = ra.make_world(places, iterations=12)
    visuals = ra.Visuals(places, light=rg.Light((-0.45, -0.6, 1), (0, -0.08, 0.5), 1.4, 3.2))
    for size, center, finish in [
        ((12, 12, 0.024), (0, 0, -0.012), STONE),
        ((12, 0.08, 5), (0, 0.45, 2.45), IVORY),
        ((12, 0.03, 0.095), (0, 0.395, 0.0475), INK),
    ]:
        visuals.scene.add(
            rg.box(size),
            rg.Material(finish.rgb, finish.roughness, finish.metal, finish.pattern),
            rg.pose(center),
            instance=1000,
        )
    camera = rg.Camera((-1.32, -3.4, 2.32), (-0.014, -0.13, 0.56), fovy=21.5)
    renderer = rg.Renderer(1920, 1280, shadow_size=2048)
    effort = world.key("bank.drawer_3", "effort")
    for i in range(61):
        if i:
            # Slow the drawer ahead of each stop to avoid throwing its contents.
            force = 6.2 if i <= 23 else 0 if i <= 30 else -6.2 if i <= 53 else 0
            world.step({effort: force}, steps=10)
        visuals.update(world)
        rgb = renderer.rgb(visuals.scene, camera)
        yield Image.fromarray(rgb).resize((960, 640), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs"
    path.mkdir(exist_ok=True)
    images = list(frames())
    images[30].save(path / "stocked.jpg", quality=96)
    images[0].save(
        path / "stocked.webp",
        save_all=True,
        append_images=images[1:],
        loop=0,
        duration=[90] * 30 + [850] + [90] * 29 + [600],
        quality=85,
    )
