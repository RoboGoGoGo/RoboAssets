"""Render the actual downloadable GLBs and verify their registered camera masks."""

import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image

import roboassets as ra
from roboassets.fresh import _ITEMS

DIRECTORY = Path(__file__).resolve().parents[1] / "studio/public/produce"


def backdrop(scene, depth=1.0):
    scene.add(
        rg.box((1.0, depth, 0.01)),
        rg.Material((218, 216, 206), 0.68),
        rg.pose((0, 0, -0.005)),
        instance=99,
    )


def render(renderer, spec, destination=DIRECTORY, *, review_dir=None):
    asset = spec.build()
    model = rg.load_asset(destination / f"{spec.key}.glb")
    np.testing.assert_allclose(model.bounds, asset.bounds, atol=1e-6)
    light = rg.Light(
        direction=(-0.47, -0.63, 1),
        radius=0.14,
        intensity=2.7,
        softness=2.4,
        fill=(0.21, 0.24, 0.27),
        reflection=1.12,
    )
    height = spec.size_mm[2] / 1000
    center = np.array([0, 0, height * 0.47])
    scale = max(spec.size_mm) / 1000
    # Use the width of the landscape thumbnail for long produce. Studio
    # compares the thumbnails at a common scale within each family.
    if all(s.size_mm[0] > 2.25 * max(s.size_mm[1:]) for s in ra.alternatives(spec.food)):
        scale *= 0.78

    def check_views(directory, light, views, *, floor, distance, margin):
        scene = rg.Scene(light)
        for piece in model.parts:
            scene.add(piece.mesh, piece.material, piece.local, instance=1)
        native = ra.Visuals([ra.Place("food", asset)], light=light)
        if floor:
            for stage in (native.scene, scene):
                backdrop(stage)
        for suffix, eye in views:
            camera = rg.Camera(
                tuple(center + np.array(eye) * distance),
                tuple(center),
                ortho_height=scale * margin,
                exposure=1.15,
            )
            frame = renderer.render(scene, camera)
            reference = renderer.render(native.scene, camera)
            mask = frame.instance == 1
            expected = reference.instance == native.labels["food.body"]
            if not mask.any() or (mask ^ expected).sum() > 0.002 * mask.sum():
                raise ValueError(f"Registered silhouette mismatch: {spec.key}{suffix}")
            if np.abs(frame.rgb[mask].astype(float) - reference.rgb[mask]).mean() > 1.5:
                raise ValueError(f"Camera material mismatch: {spec.key}{suffix}")
            rgba = np.dstack((frame.rgb, mask.astype(np.uint8) * 255))
            Image.fromarray(rgba).save(directory / f"{spec.key}{suffix}.webp", quality=94)

    check_views(
        destination,
        light,
        (("", (-0.53, -1, 0.92) if spec.food=="ginger" else (0.57, -1, 0.51)), ("-top", (-0.56, 0.38, 1.35))),
        floor=True,
        distance=0.29,
        margin=1.34,
    )
    if review_dir is not None:
        # The support plane would hide the root, cap or fruit scar from below.
        underside = rg.Light(
            direction=(0.5, 0.73, -1),
            radius=0.12,
            intensity=2.8,
            softness=2.2,
            fill=(0.23, 0.23, 0.28),
            reflection=1.05,
        )
        review_dir.mkdir(parents=True, exist_ok=True)
        check_views(
            review_dir,
            underside,
            (("-under", (0.08, 0.25, -1)), ("-back", (-0.9, 0.82, -0.38))),
            floor=False,
            distance=0.33,
            margin=1.24,
        )


def area_view(renderer, native, camera):
    """Average a disk of lighting directions for softer, contact-dependent shadows."""
    light = native.scene.light
    x, y, z = light.direction
    samples = 36
    result = 0
    for index in range(samples):
        angle = index * np.pi * (3 - np.sqrt(5))
        r = 0.64 * np.sqrt((index + 0.5) / samples)
        direction = (x + r * np.cos(angle), y + r * np.sin(angle), z)
        native.scene.light = replace(light, direction=direction)
        image = renderer.render(native.scene, camera)
        if not index:
            assert set(native.labels.values()) <= set(np.unique(image.instance))
        result = result + (image.rgb.astype(np.float32) / 255.0) ** 2.2
    native.scene.light = light
    return Image.fromarray(np.rint(255 * (result / samples) ** (1 / 2.2)).astype(np.uint8))


def comparison():
    """Photograph the twelve tomato choices in a single metric camera frame."""
    ids = (
        ("cherry", "grape", "honey", "campari", "cocoa", "baby_roma", "roma"),
        ("vine", "salad", "fluted", "sunrise", "beefsteak"),
    )
    food = []
    for i, row in enumerate(ids):
        items = [ra.specimen_info(key) for key in row]
        gap = (0.403 - sum(s.diameter_mm / 1000 for s in items)) / (len(items) - 1)
        x = -0.403 / 2
        for j, item in enumerate(items):
            r = item.diameter_mm / 2000
            pos = (x + r, -0.066 + i * 0.130 + 0.004 * np.cos(j * 4), 0)
            food.append(ra.Place(item.key, item.build(), pos, yaw=0.71 * j))
            x += 2 * r + gap
    native = ra.Visuals(
        food,
        light=rg.Light(
            direction=(-0.61, -0.34, 1),
            intensity=2.3,
            radius=0.18,
            softness=1.7,
            fill=(0.16, 0.195, 0.23),
            reflection=0.95,
        ),
    )
    backdrop(native.scene)
    camera = rg.Camera((0, -0.52, 0.70), (0, 0, 0.028), ortho_height=0.233, exposure=1.22)
    image = area_view(rg.Renderer(1600, 800, shadow_size=2048), native, camera)
    image.save(DIRECTORY.parents[2] / "docs/fresh.webp", quality=95)


def family_comparison(food):
    """Frame a short row of full-size alternatives under one camera and light."""
    choices = ra.alternatives(food)
    if not 2 <= len(choices) <= 5:
        raise ValueError("Choose a family with two to five varieties")
    widths = np.array([s.size_mm[0] for s in choices], dtype=float) / 1000
    gap = max(widths) * 0.17
    span = sum(widths) + gap * (len(widths) - 1)
    left = -span / 2
    items = []
    for i, (choice, width) in enumerate(zip(choices, widths, strict=True)):
        # Keep long produce broadside. A large yaw would shorten its
        # apparent length and could crop the tips of a carrot or cucumber.
        angle = 0.06 * (-1) ** i if choice.loft and choice.loft.axis == "x" else 0.44 * i
        items.append(ra.Place(choice.key, choice.build(), (left + width / 2, 0, 0), angle))
        left += width + gap
    native = ra.Visuals(
        items,
        light=rg.Light(
            direction=(-0.53, -0.46, 1),
            intensity=2.25,
            radius=0.16,
            softness=1.8,
            fill=(0.20, 0.23, 0.27),
            reflection=1.0,
        ),
    )
    height = max(s.size_mm[2] for s in choices) / 1000
    frame = height * 1.40 + max(widths) * 0.16
    aspect = max(1.15, (span + 1.6 * gap) / frame)
    # The uppermost orthographic ray must still hit the backdrop behind
    # tall produce. Project half the frame and the camera target onto it.
    distance, rise = 0.82, 0.38
    depth = (height * distance + frame * np.hypot(distance, rise)) / rise
    backdrop(native.scene, depth=max(1.0, depth + 0.02))
    camera = rg.Camera(
        (0, -distance, rise + height / 2), (0, 0, height / 2), ortho_height=frame, exposure=1.18
    )
    renderer = rg.Renderer(1440, 2 * round(720 / aspect), shadow_size=2048)
    image = area_view(renderer, native, camera)
    if not np.asarray(image).any(axis=(1, 2)).all():
        raise ValueError(f"Family comparison has uncovered rows: {food}")
    image.save(DIRECTORY.parents[2] / "docs/reviews" / f"{food}.webp", quality=95)


def catalog_comparison():
    """Compare installed objects with compatible replacements at matching scale."""
    keys = ("vine", "gala", "bartlett", "eureka", "persian", "ruby_plum", "hass")
    items = []
    for index, key in enumerate(keys):
        spec = ra.specimen_info(key)
        original = ra.load(spec.food, fidelity="L1")
        x = (index - 3) * 0.098
        items.append(ra.Place(spec.food, original, (x, 0.096, 0)))
        items.append(ra.Place(key, spec.build(), (x, -0.096, 0)))
    native = ra.Visuals(
        items,
        light=rg.Light(
            direction=(-0.34, -0.32, 1),
            intensity=2.3,
            radius=0.45,
            softness=1.7,
            fill=(0.16, 0.195, 0.23),
            reflection=0.95,
        ),
    )
    backdrop(native.scene)
    renderer = rg.Renderer(1540, 740, shadow_size=2048)
    for suffix, elevation in (("", 0.6), ("-top", 5)):
        camera = rg.Camera((0, -0.67, elevation), (0, 0, 0.047), ortho_height=0.336, exposure=1.22)
        view = area_view(renderer, native, camera)
        view.save(DIRECTORY.parents[2] / f"docs/fresh-comparison{suffix}.webp", quality=95)


def bulbs_comparison():
    """Keep the crop alternatives and original grocery models in one metric view."""
    family = ("garlic", "red_onion", "shallot")
    places = [
        ra.Place(food, ra.load(food, fidelity="L1"), (x, 0.085, 0))
        for food, x in zip(family, (-0.157, 0, 0.145), strict=True)
    ]
    items = [s for s in _ITEMS if s.bulb]
    gap = (0.43 - sum(s.diameter_mm / 1000 for s in items)) / (len(items) - 1)
    x = -0.215
    for i, s in enumerate(items):
        r = s.diameter_mm / 2000
        places.append(ra.Place(s.key, s.build(), (x + r, -0.066, 0), yaw=i * 0.57))
        x += 2 * r + gap
    native = ra.Visuals(
        places,
        light=rg.Light(
            direction=(-0.48, -0.32, 1),
            intensity=2.4,
            radius=0.32,
            softness=1.5,
            fill=(0.14, 0.19, 0.22),
            reflection=1.05,
        ),
    )
    backdrop(native.scene)
    camera = rg.Camera((0, -0.53, 0.456), (0, 0.003, 0.037), ortho_height=0.215, exposure=1.13)
    view = area_view(rg.Renderer(1600, 720, shadow_size=2048), native, camera)
    view.save(DIRECTORY.parents[2] / "docs/bulbs.webp", quality=95)


def market_comparison(food=None):
    """Compare both replacements with the installed item in one metric view."""
    groups = {
        "citrus": ("juicing_orange", "satsuma", "white_grapefruit", "cantaloupe", "pomegranate"),
        "fruit": ("apricot", "peach", "fig", "passion_fruit", "kiwi", "persimmon"),
        "roots": ("radish", "beetroot", "kohlrabi", "chestnut_mushroom"),
        "squash": ("eggplant", "butternut_squash"),
    }
    for label, names in groups.items():
        if food is not None and food not in names:
            continue
        # Align each variety with its original. The two tall groups need the
        # full side profile, so stand those side by side in a single row.
        items = []
        single = label == "squash"
        row_gap = 0.194 if label == "citrus" else 0.139
        dx, gap, height = 0, 0.019, 0
        for name in names:
            original = ra.load(name, fidelity="L1")
            models = [original, *(s.build() for s in _ITEMS if s.food == name)]
            sizes = np.array([np.ptp(m.bounds, axis=0) for m in models])
            height = max(height, max(sizes[:, 2]))
            for i, model in enumerate(models):
                width = sizes[i, 0] if single else max(sizes[:, 0])
                y = 0 if single else (1 - i) * row_gap
                x = dx + width / 2
                items.append(ra.Place(model.specimen or name, model, (x, y, 0)))
                if single or i == len(models) - 1:
                    dx += width + gap
            if single:
                dx += gap
        midpoint = (dx - gap * (1 + single)) / 2
        items = [replace(p, center=(p.center[0] - midpoint, *p.center[1:])) for p in items]
        native = ra.Visuals(
            items,
            light=rg.Light(
                direction=(-0.38, -0.34, 1),
                intensity=2.4,
                radius=0.31,
                softness=1.6,
                fill=(0.17, 0.20, 0.22),
                reflection=1.03,
            ),
        )
        backdrop(native.scene, depth=3.0 if single else 1.0)
        center = height * 0.47
        extent = 0.272 if single else 1.68 * row_gap + max(0.125, height * 1.32)
        camera = rg.Camera(
            (0, -0.58, center + (0.148 if single else 0.657)),
            (0, 0, center),
            ortho_height=extent,
            exposure=1.14,
        )
        renderer = rg.Renderer(1600, round(1600 * extent / (2 * midpoint + 0.05)), shadow_size=2048)
        view = area_view(renderer, native, camera)
        view.save(DIRECTORY.parents[2] / f"docs/market-{label}.webp", quality=95)


def prep_scene():
    """Show three specimens on the same kitchen support plane, at full scale."""
    board = ra.load("cutting_board", fidelity="L1")
    top = float(board.bounds[1, 2])
    food = [ra.Place("board", board)]
    for key, x, y in (
        ("vine", 0.085, 0.017),
        ("ruby_plum", -0.086, -0.009),
        ("bartlett", -0.009, 0.034),
    ):
        food.append(ra.Place(key, ra.specimen_info(key).build(), (x, y, top)))
    scene = ra.Visuals(
        food,
        light=rg.Light(
            direction=(-0.6, -0.52, 1),
            radius=0.22,
            intensity=2.38,
            softness=1.6,
            fill=(0.21, 0.24, 0.27),
            reflection=1.1,
        ),
    )
    scene.scene.add(
        rg.box((1, 1, 0.01)),
        rg.Material((140, 148, 139), 0.68),
        rg.pose((0, 0, -0.005)),
        instance=99,
    )
    camera = rg.Camera((0.185, -0.52, 0.37), (0, 0, 0.041), ortho_height=0.285, exposure=1.13)
    view = area_view(rg.Renderer(1296, 912, shadow_size=2048), scene, camera)
    view.save(DIRECTORY.parents[2] / "docs/produce-board.webp", quality=95)


if __name__ == "__main__":
    foods = list(dict.fromkeys(s.food for s in _ITEMS))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--food", choices=sorted(foods))
    parser.add_argument("--review-dir", type=Path, help="Check and save rear and underside views")
    args = parser.parse_args()
    selected = [args.food] if args.food else foods
    renderer = rg.Renderer(480, 400)
    for sample in _ITEMS:
        if sample.food in selected:
            render(renderer, sample, review_dir=args.review_dir)
            print(sample.key)
    for food in selected:
        if food == "tomato":
            comparison()
        else:
            family_comparison(food)
    if set(selected).intersection(("tomato", "pear", "plum")):
        prep_scene()
    if set(selected).intersection(("garlic", "red_onion", "shallot")):
        bulbs_comparison()
    if set(selected).intersection(("tomato", "apple", "pear", "lemon", "lime", "plum", "avocado")):
        catalog_comparison()
    market_comparison(args.food)
