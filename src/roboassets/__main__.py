"""List catalog entries or print a versioned asset document."""

import argparse
import json
from dataclasses import asdict

from .library import COLLECTIONS, catalog_status, search
from .quality import configurations, quality
from .reference import REFERENCES, reference
from .variants import create, designs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("list", help="Search names and families")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--family")
    for field in ("environment", "interaction", "material", "mechanism", "behavior", "component"):
        find.add_argument("--" + field)
    find.add_argument(
        "--max-size-mm",
        type=float,
        nargs=3,
        metavar=("X", "Y", "Z"),
        help="Maximum stock dimensions along local X Y Z in mm",
    )
    find.add_argument(
        "--grasp-mm",
        type=float,
        nargs=2,
        metavar=("MIN", "MAX"),
        help="Range of opposing grip spans in mm",
    )
    find.add_argument(
        "--clear-pad-path",
        action="store_true",
        help="Require a clear top-down path with 12 mm pads and up to 85 mm opening",
    )
    find.add_argument("--max-mass-g", type=float, help="Maximum free-body mass in grams")
    find.add_argument("--motion", choices=("free", "fixed", "articulated"))
    find.add_argument(
        "--width-mm", type=int, help="Exact stocked width of a dimensioned series in mm"
    )
    browse = commands.add_parser("designs", help="List designs and supported width ranges")
    browse.add_argument("query", nargs="?", default="")
    browse.add_argument("--family")
    browse.add_argument("--component")
    for command in (browse, find):
        command.add_argument("--object-type", help="Filter by object type across families")
        command.add_argument("--collection", choices=COLLECTIONS)
        command.add_argument(
            "--scope",
            type=lambda value: "extended" if value == "archive" else value,
            choices=("active", "extended", "all"),
            default="active",
        )
    browse.add_argument(
        "--width-mm", type=int, help="Lines that can build this width, including intermediate sizes"
    )
    evidence = commands.add_parser("quality", help="Show product evidence and related presets")
    evidence.add_argument("name")
    ref = commands.add_parser("reference", help="Show an annotated reference model")
    ref.add_argument("name", choices=REFERENCES)
    show = commands.add_parser("show", help="Print the asset as JSON")
    show.add_argument("name")
    show.add_argument("--width-mm", type=int)
    show.add_argument("--scale", type=float, default=1)
    show.add_argument("--finish")
    show.add_argument("--color")
    show.add_argument("--part")
    show.add_argument("--fidelity", choices=("L0", "L1", "L2", "L3"), default="L0")
    args = parser.parse_args()
    if args.command == "quality":
        try:
            info = asdict(quality(args.name))
            print(
                json.dumps(
                    dict(
                        id=args.name,
                        catalog_status=catalog_status(args.name),
                        **info,
                        configurations=configurations(args.name),
                    ),
                    indent=2,
                    ensure_ascii=False,
                )
            )
        except KeyError:
            parser.error(f"Unknown asset {args.name!r}")
    elif args.command == "reference":
        print(reference(args.name).dumps())
    elif args.command == "designs":
        if args.width_mm is not None and args.width_mm < 1:
            parser.error("Choose a positive width")
        for t in designs(
            args.query,
            scope=args.scope,
            collection=args.collection,
            family=args.family,
            object_type=args.object_type,
            component=args.component,
            width_mm=args.width_mm,
        ):
            widths = t.widths_mm
            print(
                t.key,
                t.motion,
                f"{widths[0]}..{widths[-1]} mm" if widths else t.default_id,
                sep="\t",
            )
    elif args.command == "list":
        if args.width_mm is not None and args.width_mm < 1:
            parser.error("Choose a positive width")
        try:
            found = search(
                args.query,
                scope=args.scope,
                family=args.family,
                object_type=args.object_type,
                motion=args.motion,
                collection=args.collection,
                width_mm=args.width_mm,
                max_size_mm=args.max_size_mm,
                grasp_mm=args.grasp_mm,
                clear_pad_path=args.clear_pad_path,
                max_mass_g=args.max_mass_g,
                environment=args.environment,
                interaction=args.interaction,
                mechanism=args.mechanism,
                material=args.material,
                behavior=args.behavior,
                component=args.component,
            )
        except ValueError as error:
            parser.error(str(error))
        for entry in found:
            print(entry.name, entry.family, entry.motion, sep="\t")
    else:
        try:
            print(
                create(
                    args.name,
                    fidelity=args.fidelity,
                    width_mm=args.width_mm,
                    scale=args.scale,
                    finish=args.finish,
                    color=args.color,
                    part=args.part,
                ).dumps()
            )
        except ValueError as exc:
            parser.error(str(exc))
        except KeyError:
            parser.error(f"Unknown asset {args.name!r}")


if __name__ == "__main__":
    main()
