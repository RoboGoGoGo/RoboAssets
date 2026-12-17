"""Rebuild the task reference guide from rendered models and live site definitions."""

import robographics as rg
from catalog import DOCS, render, sheet

import roboassets as ra
from roboassets.reference import SHOWCASE


def main():
    renderer = rg.Renderer(480, 400, shadow_size=1024)
    floor = rg.box((50, 50, 0.01))
    rows = [
        "# Reference objects",
        "",
        'Use `ra.reference(name)` for a model and `ra.references(action="press")` to find controls.',
        "Locations are attached to parts and move with the simulation. Read them with `place.interaction_points(world)`.",
        "An action describes the purpose of a part. Task success depends on the environment and controller.",
        "",
        "![Original reference collection](references.jpg)",
        "",
    ]
    highlights = (
        "doorbell_button",
        "parallel_gripper",
        "network_cabinet",
        "safety_gate",
        "forklift_mast",
        "box_grater",
        "kitchen_sieve",
        "rolling_pin",
        "condiment_caddy",
        "toast_rack",
        "grounded_plug",
        "memory_module",
        "hand_truck",
        "hand_cultivator",
        "arbor_press",
    )
    tiles = {}
    rest = [n for n in ra.REFERENCES if n not in SHOWCASE]
    pages = [SHOWCASE] + [rest[i : i + 30] for i in range(0, len(rest), 30)]
    for i, page in enumerate(pages):
        if i:
            images = []
            for name in page:
                tile = (name, render(renderer, floor, ra.reference(name)))
                images.append(tile)
                if name in highlights:
                    tiles[name] = tile
            path = f"task-{i}.jpg"
            sheet(images).save(DOCS / path, quality=93)
            rows.extend([f"![{page[0]} through {page[-1]}]({path})", ""])
        rows.extend(
            ["| Name | Level | Behavior | Interaction points |", "| --- | --- | --- | --- |"]
        )
        for name in page:
            m = ra.reference(name)
            points = ", ".join(f"`{s.name}` ({', '.join(s.actions)})" for s in m.sites)
            rows.append(f"| `{name}` | {m.fidelity} | {m.behavior or '—'} | {points} |")
        rows.append("")
    sheet([tiles[k] for k in highlights]).save(DOCS / "task-objects.jpg", quality=94)
    (DOCS / "references.md").write_text("\n".join(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
