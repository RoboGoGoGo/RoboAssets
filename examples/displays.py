"""Build the product collection preview, keeping relative dimensions within each family."""

from pathlib import Path

import robographics as rg
from everyday import render
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra

GROUPS = (
    "bakery_counter",
    "seating",
    "model_trucks",
    "electric_motors",
    "network_hardware",
    "girder_mounts",
    "travel_luggage",
    "artists_tools",
    "service_carts",
    "portable_lighting",
    "studio_audio",
    "plant_propagation",
)


def gallery(groups, place, columns, filename):
    renderer = rg.Renderer(960, 720, shadow_size=1024)
    sheet = Image.new(
        "RGB",
        (20 + 980 * columns, ((len(groups) + columns - 1) // columns) * 720 + 20),
        (248, 247, 243),
    )
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=44)
    for i, key in enumerate(groups):
        image = render(renderer, place(key))
        x, y = 20 + 980 * (i % columns), 20 + 720 * (i // columns)
        sheet.paste(image.crop((0, 50, 960, 670)), (x, y))
        draw.text(
            (x + 480, y + 661),
            key.replace("_", " ").title(),
            font=font,
            anchor="mm",
            fill=(30, 51, 56),
        )
    sheet.thumbnail((1776, 1750), Image.Resampling.LANCZOS)
    sheet.save(Path(__file__).resolve().parents[1] / "docs" / filename, quality=94)


if __name__ == "__main__":
    gallery(GROUPS, ra.place_set, 3, "displays.jpg")
    gallery(ra.ENVIRONMENTS, ra.place_environment, 6, "environments.jpg")
