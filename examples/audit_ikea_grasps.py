"""Measure IKEA grasp-site distances to released visual surfaces in millimetres.

Requires the exchange extra. Run after exporting the models. This is an unsigned
distance to the nearest triangle anywhere on the object, independent of finger
geometry, approach clearance and the contact proxy.
"""

import csv
import io
import sys
from hashlib import sha256
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import trimesh

import roboassets as ra

DOCS = Path(__file__).resolve().parents[1] / "docs"


def measure(sites, mesh):
    pair = np.array([sites["left_side"], sites["right_side"]])
    # Map native Z-up into the Y-up frame of the released GLBs.
    points = pair[:, [0, 2, 1]] * [1, 1, -1]
    _, distances, _ = trimesh.proximity.closest_point_naive(mesh, points)
    return np.array([np.linalg.norm(pair[0] - pair[1]), *distances]) * 1000


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["id", "span_mm", "left_gap_mm", "right_gap_mm", "basis", "glb_sha256"])
    with (DOCS / "ikea.csv").open(encoding="utf-8") as stream:
        for pack, rows in groupby(csv.DictReader(stream), itemgetter("archive")):
            with ZipFile(DOCS / pack) as archive:
                for row in rows:
                    if row["motion"] != "free":
                        continue
                    name = row["id"]
                    data = archive.read(row["glb"])
                    mesh = trimesh.load_scene(
                        io.BytesIO(data), file_type="glb", process=False
                    ).to_mesh()
                    sites = ra.Place("item", ra.simulation_asset(name)).interaction_points()
                    values = measure(sites, mesh)
                    if not np.isfinite(values).all():
                        raise ValueError(name)
                    out.writerow(
                        [name, *np.round(values, 3), row["basis"], sha256(data).hexdigest()]
                    )


if __name__ == "__main__":
    main()
