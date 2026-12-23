"""Report close shapes even when scans have different mesh hashes.

Use the occupied surface cells in each normalized 12 x 12 x 12 volume.
This intentionally ignores color and size. Different products with similar
packaging can have a high score. Inspect the pair before drawing conclusions.
"""

import csv
import sys

from roboassets import captures


def pairs(minimum=0.9):
    seen = {}
    for name, spec in captures.MODELS.items():
        surface = int(spec["occupancy"], 16)
        if not surface:
            raise ValueError(f"Empty surface for {name}")
        for peer, other in seen.items():
            iou = (surface & other).bit_count() / (surface | other).bit_count()
            if iou >= minimum:
                yield peer, name, f"{iou:.5f}"
        seen[name] = surface


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("first", "second", "surface_iou"))
    writer.writerows(pairs())
