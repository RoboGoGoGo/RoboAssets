"""Build the public catalog index from the actual registered models on a GPU."""

import argparse
from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra

DOCS = Path(__file__).resolve().parents[1] / "docs"
GALLERY = DOCS / "catalog"


def render(renderer, floor, model):
    center = model.bounds.mean(axis=0)
    span = np.ptp(model.bounds, axis=0)
    scale = max(span)
    light = rg.Light((-0.42, -0.6, 1), tuple(center), scale * 1.4, 3.6)
    view = ra.Visuals([ra.Place("sample", model)], light=light)
    view.scene.add(
        floor, rg.Material((222, 224, 219), 0.64), rg.pose((0, 0, -0.005)), instance=1000
    )
    z = 1.85 if span[2] < scale * 0.56 else 0.81
    eye = center + np.array([0.96, -2.32, z]) * scale * 2
    cam = rg.Camera(
        tuple(eye), tuple(center), near=scale, far=scale * 12, ortho_height=scale * 1.52
    )
    frame = renderer.render(view.scene, cam)
    mask = (frame.instance > 0) & (frame.instance != 1000)
    if not mask.any() or mask[[0, -1]].any() or mask[:, [0, -1]].any():
        raise ValueError(f"Missing or clipped object {model.name}")
    return Image.fromarray(frame.rgb)


def sheet(tiles, columns=5):
    rows = (len(tiles) + columns - 1) // columns
    result = Image.new("RGB", (columns * 480, rows * 466), (246, 246, 243))
    draw = ImageDraw.Draw(result)
    font = ImageFont.load_default(size=28)
    for i, (name, image) in enumerate(tiles):
        x, y = i % columns * 480, i // columns * 466
        result.paste(image, (x, y))
        width = draw.textlength(name, font=font)
        label = font if width <= 454 else ImageFont.load_default(size=int(28 * 454 / width))
        draw.text((x + 240, y + 433), name, fill=(28, 44, 48), anchor="mm", font=label)
    return result.resize((columns * 240, rows * 233), Image.Resampling.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reuse", action="store_true", help="Reuse existing family images when adding new families"
    )
    reuse = parser.parse_args().reuse
    GALLERY.mkdir(exist_ok=True, parents=True)
    renderer = rg.Renderer(480, 400, shadow_size=1024)
    floor = rg.box((50, 50, 0.01))
    families = tuple(dict.fromkeys(e.family for e in ra.search()))
    lines = [
        "# Asset catalog",
        "",
        f"{len(ra.search()):,} named models. Each preview is scaled separately. Dimensions include trim and handles at rest.",
        "",
        "Load a model with `ra.load(name)`. Sizes are in millimetres. Mass is an estimate for free objects. See the [usage guide](../README.md).",
        "",
        "A size suffix such as `_220mm` gives the X dimension, or the diameter for a round item. Try `ra.search(width_mm=220)`.",
        "",
        " · ".join(f"[{f}](#{f})" for f in families),
    ]
    highlights = (
        "claw_hammer",
        "lab_tube_rack",
        "parallel_gripper",
        "toy_train",
        "bridge_jig",
        "sectional_sofa",
        "bus_shelter",
        "bunk_bed",
        "reading_armchair",
        "wash_basin",
        "arbor_press",
        "ball_valve",
        "forklift_mast",
        "safety_gate",
        "footswitch",
        "xylophone",
        "walking_frame",
        "wire_tote",
        "hand_truck",
        "garden_rake",
        "studio_monitor",
        "binoculars",
        "chess_king",
        "spark_plug",
        "ab_wheel",
    )
    tasks = {}
    selected = []
    components = {}
    sample_names = (
        "basket_skimmer_loop",
        "dough_docker_raised",
        "fondant_roller_eye",
        "julienne_palm",
        "cultivator_tee",
        "leaf_rake_reach",
        "squeegee_guard",
        "heel_file_offset",
        "trim_brush_eye",
        "corner_trowel_raised",
        "deep_socket_tee",
        "header_comb_palm",
        "hem_roller_offset",
        "wax_seal_palm",
        "rasp_guard",
        "tent_puller_loop",
        "staple_fork_raised",
        "coil_brush_reach",
        "dough_scraper_eye",
        "y_peeler_palm",
    )
    for family in families:
        draw = not reuse or not (GALLERY / f"{family}.jpg").exists()
        rows = []
        tiles = []
        for e in ra.search(family=family):
            model = ra.load(e.name)
            if draw or e.name in sample_names or e.name in highlights:
                tiles.append((e.name, render(renderer, floor, model)))
            if e.name in sample_names:
                components[e.name] = tiles[-1]
            if e.name in highlights:
                tasks[e.name] = tiles[-1]
            size = " × ".join(f"{x:.0f}" for x in np.ptp(model.bounds, axis=0) * 1000)
            mass = str(round(sum(p.mass for p in model.parts) * 1000)) if model.movable else "—"
            joints = ", ".join(j.name for j in model.joints) or "—"
            row = f"| `{e.name}` | {size} | {mass} | {e.motion} | {joints} |"
            if e.environment:
                row += f" {e.environment} | {', '.join(e.interactions)} | {e.behavior or '—'} |"
            rows.append(row)
        if draw:
            sheet(tiles).save(GALLERY / f"{family}.jpg", quality=92)
        if not reuse:
            selected.append(tiles[2] if len(tiles) == 50 else tiles[min(1, len(tiles) - 1)])
        header = "| Asset | X × Y × Z (mm) | Mass (g) | Motion | Joints |"
        rule = "| --- | --- | --- | --- | --- |"
        if ra.search(family=family)[0].environment:
            header += " Environment | Task tags | L2 behavior |"
            rule += " --- | --- | --- |"
        lines.extend(
            [
                "",
                f"## {family}",
                "",
                f"![{family}](catalog/{family}.jpg)",
                "",
                header,
                rule,
                *rows,
            ]
        )
        print(family, len(tiles), flush=True)
    (DOCS / "catalog.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sheet([components[n] for n in sample_names]).save(DOCS / "modular-tools.jpg", quality=93)
    if reuse:
        return
    sheet([tasks[name] for name in highlights]).save(DOCS / "interactions.jpg", quality=94)
    sheet(selected).save(DOCS / "catalog.jpg", quality=94)
    preview = dict(zip(families, selected, strict=True))
    featured = (
        "mixing_bowls",
        "lenses",
        "mallets",
        "cameras",
        "lift_lids",
        "press_buttons",
        "brushes",
        "baskets",
        "levels",
        "radios",
        "tiered_stands",
        "toolboxes",
        "flasks",
        "bar_clamps",
        "sliding_panels",
    )
    sheet([preview[f] for f in featured]).save(DOCS / "collection.jpg", quality=94)


if __name__ == "__main__":
    main()
