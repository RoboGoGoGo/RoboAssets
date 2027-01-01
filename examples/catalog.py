"""Build the public catalog index from the actual registered models on a GPU."""

import argparse
from pathlib import Path

import numpy as np
import robographics as rg
from PIL import Image, ImageDraw, ImageFont

import roboassets as ra
from roboassets.consumer import CONSUMER
from roboassets.series import MODULES, RECIPES

DOCS = Path(__file__).resolve().parents[1] / "docs"
GALLERY = DOCS / "catalog"


def render(renderer, floor, model, *, opened=False, device=None, fit=False):
    sample = device.snapshot() if device else ra.Place("sample", model)
    bounds = sample.swept_bounds if opened else sample.bounds
    center = bounds.mean(axis=0)
    span = np.ptp(bounds, axis=0)
    scale = max(span)
    light = rg.Light((-0.42, -0.6, 1), tuple(center), scale * 1.4, 3.6)
    view = ra.Visuals([sample], light=light)
    if device:
        view.update(device.world)
    if opened:
        for j in model.joints:
            view.set_joint("sample", j.name, j.travel)
    if scale > 10:
        floor = rg.box((scale * 6, scale * 6, 0.01))
    view.scene.add(
        floor, rg.Material((222, 224, 219), 0.64), rg.pose((0, 0, -0.005)), instance=1000
    )
    z = 1.85 if span[2] < scale * 0.56 else 0.81
    if opened:
        z = 0.96 if model.name.startswith("refrigerator_") else 3.7
    direction = np.array([0.96, -2.32, z])
    if model.name.startswith("refrigerator_"):
        direction[0] = 0.16 if opened else 0.88
        fit = True
    height = scale * 1.52
    if fit:
        # Show the flanks of vehicles and the working ends of long tools.
        if span[1] > 1.64 * span[0] and not opened and not model.markings:
            direction = np.array([2.06, -1.43, 1.03 if span[2] > 0.21 * scale else z])
        right = np.array([-direction[1], direction[0], 0])
        right /= np.linalg.norm(right)
        up = np.cross(direction / np.linalg.norm(direction), right)
        width = np.abs(right) @ span
        height = min(height, 1.19 * max(width * 400 / 480, np.abs(up) @ span))
    eye = center + direction * scale * 2
    cam = rg.Camera(tuple(eye), tuple(center), near=scale, far=scale * 12, ortho_height=height)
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
    parser.add_argument(
        "--refresh", nargs="+", default=[], help="Redraw named families even with --reuse"
    )
    args = parser.parse_args()
    reuse = args.reuse
    GALLERY.mkdir(exist_ok=True, parents=True)
    renderer = rg.Renderer(480, 400, shadow_size=1024)
    floor = rg.box((50, 50, 0.01))
    designs = {t.default_id: t for t in ra.designs()}
    families = tuple(dict.fromkeys(t.family for t in designs.values()))
    lines = [
        "# Asset catalog",
        "",
        f"{len(designs):,} designs across {len(families)} families. Each design appears once at its default size. Previews are scaled separately.",
        "",
        "Load the listed ID with `ra.load(name)`. Dimensions include trim and handles at rest. Mass is an estimate for free objects. See the [usage guide](../README.md).",
        "",
        "Adjustable designs accept any whole millimetre from the first to the last listed width. Width is the X dimension or the diameter of a round item.",
        "",
        'Try `ra.designs(width_mm=191)` and `ra.create("toy_castles/sandstone_citadel", width_mm=191)` when building a scene.',
        "",
        f"Use `ra.search()` for all {len(ra.search()):,} preset IDs or `ra.search(width_mm=203)` for a stocked width.",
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
    stock = (
        "jack_hand_plane_67mm",
        "tomato_punnet_148mm",
        "heritage_tram_55mm",
        "channel_selector_dial_147mm",
        "report_binder_230mm",
        "milk_saucepan_184mm",
        "accounting_calculator_107mm",
        "garden_hopper_162mm",
        "assembly_vise_212mm",
        "coastal_feeder_73mm",
        "alto_kalimba_121mm",
        "shipping_bench_1220mm",
        "drill_hardcase_286mm",
        "sencha_cup_82mm",
        "classroom_projector_168mm",
    )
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
    case_names = (
        "cutlery_feet_hatch",
        "spools_trestle_wings",
        "sock_sorter_pedestal_fold",
        "pick_bins_sled_bypass",
        "pen_tray_arch_pullout",
        "spice_jars_rack_pullout",
        "tea_caddy_skirt_hatch",
        "socket_rail_pallet_fold",
        "cable_rack_arch_wings",
        "fasteners_feet_bypass",
    )
    for family in families:
        draw = family in args.refresh or not reuse or not (GALLERY / f"{family}.jpg").exists()
        rows = []
        tiles = []
        entries = [e for e in ra.search(family=family) if e.name in designs]
        adjustable = any(designs[e.name].widths_mm for e in entries)
        tasks_visible = any(e.environment for e in entries)
        show_products = any(e.product for e in entries)
        for e in entries:
            model = ra.load(e.name)
            if (
                draw
                or e.name in sample_names
                or e.name in highlights
                or e.name in case_names
                or e.name in stock
            ):
                tiles.append(
                    (
                        e.name,
                        render(
                            renderer,
                            floor,
                            model,
                            opened=e.family.endswith("_cases") and bool(model.joints),
                            fit=family in RECIPES.facets
                            or family in MODULES.facets
                            or e.name in ("dinner_fork", "butter_spreader"),
                        ),
                    )
                )
            if e.name in sample_names or e.name in case_names or e.name in stock:
                components[e.name] = tiles[-1]
            if e.name in highlights:
                tasks[e.name] = tiles[-1]
            size = " × ".join(f"{x:.0f}" for x in np.ptp(model.bounds, axis=0) * 1000)
            mass = str(round(sum(p.mass for p in model.parts) * 1000)) if model.movable else "—"
            joints = ", ".join(j.name for j in model.joints) or "—"
            row = f"| `{e.name}` |"
            if adjustable:
                choices = ", ".join(map(str, designs[e.name].widths_mm)) or "—"
                row += f" {choices} |"
            row += f" {size} | {mass} | {e.motion} | {joints} |"
            if tasks_visible:
                row += (
                    f" {e.environment or '—'} | {', '.join(e.interactions)} | {e.behavior or '—'} |"
                )
            if show_products:
                reference = f"[{e.product.name}]({e.product.source})" if e.product else "—"
                row += f" {reference} |"
            rows.append(row)
        if draw:
            if family == "refrigerators":
                pairs = []
                for i in range(0, len(tiles), 5):
                    group = tiles[i : i + 5]
                    pairs.extend(group)
                    pairs.extend(
                        (
                            " + ".join(j.name.replace("_", " ") for j in ra.load(key).joints),
                            render(renderer, floor, ra.load(key), opened=True),
                        )
                        for key, _ in group
                    )
                sheet(pairs).save(GALLERY / f"{family}.jpg", quality=95)
            elif tiles[0][0] in CONSUMER:
                columns = min(
                    len(tiles), 4 if len(tiles) % 4 == 0 else 3 if len(tiles) % 3 == 0 else 5
                )
                sheet(tiles, columns=columns).save(GALLERY / f"{family}.jpg", quality=92)
            elif family in ra.DISPLAYS:
                sheet(tiles, columns=5 if len(tiles) == 10 else 4).save(
                    GALLERY / f"{family}.jpg", quality=94
                )
            elif family in ra.SETS or family == "food_storage" or (adjustable and len(tiles) == 6):
                sheet(tiles, columns=3).save(GALLERY / f"{family}.jpg", quality=94)
            else:
                sheet(tiles).save(GALLERY / f"{family}.jpg", quality=92)
        if not reuse:
            selected.append(tiles[0] if adjustable else tiles[min(1, len(tiles) - 1)])
        header = "| Default ID | Width presets (mm) |" if adjustable else "| Asset |"
        header += " X × Y × Z (mm) | Mass (g) | Motion | Joints |"
        rule = "| --- | --- | --- | --- | --- |" + (" --- |" if adjustable else "")
        if tasks_visible:
            header += " Environment | Task tags | L2 behavior |"
            rule += " --- | --- | --- |"
        if show_products:
            header += " Reference product (approximate model) |"
            rule += " --- |"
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
        print(family, len(rows), flush=True)
    (DOCS / "catalog.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sheet([components[n] for n in sample_names]).save(DOCS / "modular-tools.jpg", quality=93)
    sheet([components[n] for n in case_names]).save(DOCS / "storage-kits.jpg", quality=94)
    sheet([components[n] for n in stock]).save(DOCS / "product-lines.jpg", quality=94)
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
