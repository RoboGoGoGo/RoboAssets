"""Write a stream of kitchen recipes or materialize each scene as GGG or GLB."""

import argparse
import io
import json
from pathlib import Path

import roboassets as ra
from roboassets.kitchen_design import (
    DENSITIES,
    ORDER,
    ROOM_ROBOTS,
    SIZES,
    STOCK,
    TEMPLATES,
    VARIATIONS,
    plan_seed,
)


def scene_glb(places, *, meshes=None):
    import trimesh
    from export_sets import _verify, add_instance

    from roboassets.exchange import _glb

    scene = trimesh.Scene()
    if meshes is None:
        meshes = {}
    for p in places:
        if p.asset not in meshes:
            meshes[p.asset] = _glb(p.asset)
        add_instance(scene, p, io.BytesIO(meshes[p.asset]))
    data = scene.export(file_type="glb")
    _verify(data, places)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--recipe", type=Path, help="Replay one saved Studio JSON recipe")
    parser.add_argument("--robot", choices=ROOM_ROBOTS)
    parser.add_argument("--template", choices=TEMPLATES)
    parser.add_argument("--size", choices=SIZES)
    parser.add_argument("--stock", choices=STOCK)
    parser.add_argument(
        "--swap",
        metavar="SLOT=MODEL",
        action="append",
        default=[],
        help="Replace one loose object before sampling produce. Repeat for other placements.",
    )
    parser.add_argument(
        "--produce",
        action="store_true",
        help="Sample compatible whole produce and save each choice",
    )
    parser.add_argument("--household", type=int)
    parser.add_argument("--density", choices=DENSITIES)
    parser.add_argument("--placement", type=int, choices=range(25))
    parser.add_argument(
        "--balanced", action="store_true", help="Interleave all floor plans, starting at cycle zero"
    )
    parser.add_argument("--finish", action="append", default=[], metavar="ROLE=NAME")
    parser.add_argument("--format", choices=("recipes", "zip", "glb"), default="recipes")
    args = parser.parse_args()
    if args.count < 1 or args.seed < 0 or args.seed + args.count > VARIATIONS:
        parser.error(f"Choose a positive count and seeds within 0..{VARIATIONS - 1}")
    pinned = (
        args.template
        or args.robot
        or args.size
        or args.finish
        or args.swap
        or args.stock
        or args.placement is not None
        or args.household is not None
        or args.density
    )
    if args.balanced and (pinned or args.seed or args.recipe):
        parser.error("--balanced requires unpinned layouts, starting at zero")
    if args.recipe:
        if args.count != 1 or args.seed or pinned or args.produce:
            parser.error("Use --recipe on its own with --format and an output directory")
        saved = ra.kitchen_recipe(**json.loads(args.recipe.read_text()))
        seeds = [saved["seed"]]
    elif args.balanced:
        seeds = (plan_seed(i % len(ORDER), i // len(ORDER)) for i in range(args.count))
    else:
        seeds = range(args.seed, args.seed + args.count)
    try:
        fixed = dict(pair.split("=", 1) for pair in args.finish)
        swaps = {}
        for raw in args.swap:
            slot, _, model = raw.partition("=")
            if not slot.isidentifier() or not model.isidentifier() or slot in swaps:
                parser.error("Expected one --swap SLOT=MODEL per placement")
            swaps[slot] = model

        def recipe(seed):
            return ra.kitchen_recipe(
                seed,
                template=args.template,
                robot=args.robot,
                size=args.size,
                finishes=fixed,
                stock=args.stock,
                placement=args.placement,
                density=args.density,
                swaps=swaps,
                produce=True if args.produce else None,
                household=args.household,
            )

        recipe(args.seed)
        if args.count > 1 and pinned:
            # Pinned fields can collapse different seeds into one scene.
            seen = set()
            seeds = []
            for seed in range(args.seed, VARIATIONS):
                row = recipe(seed)
                key = (
                    row["template"],
                    row["size"],
                    row["stock"],
                    row["placement"],
                    row["density"],
                    row["household"],
                    *row["finishes"].values(),
                    tuple(sorted(row.get("produce", {}).items())),
                    tuple(sorted(row.get("swaps", {}).items())),
                )
                if key not in seen:
                    seen.add(key)
                    seeds.append(seed)
                if len(seeds) == args.count:
                    break
            else:
                parser.error(f"Only {len(seeds)} distinct recipes match these options")
    except ValueError as error:
        parser.error(str(error))
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "recipes.jsonl").open("x") as out:
        for seed in seeds:
            row = saved if args.recipe else recipe(seed)
            if args.format != "recipes":
                places = ra.kitchen(**row).places
                path = args.output / f"kitchen_{seed:06d}.{args.format}"
                if args.format == "zip":
                    ra.save_layout(path, "kitchen", places)
                else:
                    with path.open("xb") as f:
                        f.write(scene_glb(places))
            print(json.dumps(row, separators=(",", ":")), file=out)


if __name__ == "__main__":
    main()
