"""Screen live IKEA models against three-axis inch sizes in the saved US titles.

Write candidates to stdout. Verify axis order, set contents and protruding
hardware against the listing before treating a difference as a model error.
"""

import csv
import re
import sys
import unicodedata
from fractions import Fraction
from pathlib import Path

import roboassets as ra

INVENTORY = Path(__file__).resolve().parents[1] / "docs" / "ikea.csv"
NUMBER = r"(\d+(?: \d+/\d+|/\d+)?)"
SIZE = re.compile(r", " + "x".join([NUMBER] * 3) + "′′")


def title_mm(title):
    # NFKC expands ¼ to 1⁄4 and the inch mark to two primes.
    text = unicodedata.normalize("NFKC", title).replace("⁄", "/")
    match = SIZE.search(text)
    if match:
        return tuple(float(sum(map(Fraction, axis.split()))) * 25.4 for axis in match.groups())


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "id",
            "axes",
            "title_x_mm",
            "title_y_mm",
            "title_z_mm",
            "model_x_mm",
            "model_y_mm",
            "model_z_mm",
            "joints",
            "source",
        ]
    )
    checked = flagged = total = 0
    with INVENTORY.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            total += 1
            expected = title_mm(row["product"])
            if expected is None:
                continue
            checked += 1
            model = ra.load(row["id"])
            low, high = model.bounds
            actual = (high - low) * 1000
            axes = "".join(
                axis
                for axis, span, size in zip("xyz", actual, expected, strict=True)
                if abs(span - size) >= 0.2 * size
            )
            if axes:
                flagged += 1
                writer.writerow(
                    [
                        row["id"],
                        axes,
                        *(round(x, 3) for x in (*expected, *actual)),
                        " ".join(j.name for j in model.joints),
                        row["source"],
                    ]
                )
    print(f"{checked} of {total} titles measured, {flagged} candidates", file=sys.stderr)


if __name__ == "__main__":
    main()
