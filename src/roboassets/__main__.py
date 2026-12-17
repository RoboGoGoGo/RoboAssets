"""List catalog entries or print a versioned asset document."""

import argparse

from .library import load, search


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("list", help="Search names and families")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--family")
    for field in ("environment", "interaction", "material", "mechanism", "behavior"):
        find.add_argument("--" + field)
    find.add_argument("--motion", choices=("free", "fixed", "articulated"))
    find.add_argument("--width-mm", type=int, help="Exact size suffix of a dimensioned series")
    show = commands.add_parser("show", help="Print the asset as JSON")
    show.add_argument("name")
    show.add_argument("--fidelity", choices=("L0", "L1", "L2", "L3"), default="L0")
    args = parser.parse_args()
    if args.command == "list":
        if args.width_mm is not None and args.width_mm < 1:
            parser.error("Choose a positive width")
        for entry in search(
            args.query,
            family=args.family,
            motion=args.motion,
            width_mm=args.width_mm,
            environment=args.environment,
            interaction=args.interaction,
            mechanism=args.mechanism,
            material=args.material,
            behavior=args.behavior,
        ):
            print(entry.name, entry.family, entry.motion, sep="\t")
    else:
        try:
            print(load(args.name, fidelity=args.fidelity).dumps())
        except ValueError as exc:
            parser.error(str(exc))
        except KeyError:
            parser.error(f"Unknown asset {args.name!r}")


if __name__ == "__main__":
    main()
