"""List catalog entries or print a versioned asset document."""

import argparse

from .library import load, search


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("list", help="Search names and families")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--family")
    find.add_argument("--motion", choices=("free", "fixed", "articulated"))
    commands.add_parser("show", help="Print the asset as JSON").add_argument("name")
    args = parser.parse_args()
    if args.command == "list":
        for entry in search(args.query, family=args.family, motion=args.motion):
            print(entry.name, entry.family, entry.motion, sep="\t")
    else:
        try:
            print(load(args.name).dumps())
        except KeyError:
            parser.error(f"Unknown asset {args.name!r}")


if __name__ == "__main__":
    main()
