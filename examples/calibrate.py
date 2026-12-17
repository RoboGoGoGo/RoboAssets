"""Fit one free asset and evaluate independent mass and slip trials."""

import argparse
import csv
import json
from pathlib import Path

import roboassets as ra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--support-friction", type=float, required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--fidelity", default="L0", choices=("L0", "L1"))
    args = parser.parse_args()
    with args.csv.open(newline="", encoding="utf8") as stream:
        asset, report = ra.calibrate(
            ra.load(args.name, fidelity=args.fidelity),
            csv.DictReader(stream),
            support_friction=args.support_friction,
            reference=args.reference,
        )
    with args.output.open("x", encoding="utf8") as stream:
        stream.write(asset.dumps() + "\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
