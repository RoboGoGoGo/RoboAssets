"""Fit one free asset and evaluate independent mass and slip trials."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

import roboassets as ra


def calibrate(asset, rows, *, support_friction, reference):
    if not asset.movable:
        raise ValueError("Choose a free asset")
    split = {"fit": [], "check": []}
    ids = set()
    for row in rows:
        ident = row["trial"].strip()
        if not ident or ident in ids or row["split"] not in split:
            raise ValueError("Expected unique trials marked fit or check")
        ids.add(ident)
        mass = float(row["mass_kg"])
        angle = float(row["slip_deg"])
        if not 0 < mass < np.inf or not 0 <= angle < 90:
            raise ValueError("Invalid mass or slip angle")
        split[row["split"]].append((mass, angle))
    if len(split["fit"]) < 2 or not split["check"]:
        raise ValueError("Supply two or more fit trials and an independent check")
    masses, angles = np.array(split["fit"]).T
    mass = ra.Reading(
        float(masses.mean()),
        "measured",
        reference,
        float(masses.std(ddof=1) / np.sqrt(len(masses))),
    )
    friction = ra.fit_slip(
        np.deg2rad(angles), support_friction=support_friction, reference=reference
    )
    adjusted = ra.apply_material(asset, ra.Material("sample", friction), mass=mass)
    predicted = np.rad2deg(np.arctan(np.sqrt(support_friction * friction.value)))
    residuals = np.array(split["check"]) - [mass.value, predicted]
    rmse = np.sqrt((residuals**2).mean(axis=0))
    return adjusted, {
        "fit": len(masses),
        "check": len(residuals),
        "mass_rmse_kg": float(rmse[0]),
        "slip_rmse_deg": float(rmse[1]),
        "support_friction": support_friction,
        "reference": reference,
    }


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
        asset, report = calibrate(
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
