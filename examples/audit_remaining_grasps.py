"""Check paired lateral sites on every free preset outside the reuse queues."""

import csv
import io
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import trimesh
from audit_ikea_grasps import DOCS, measure

import roboassets as ra


def main():
    with ZipFile(DOCS / "reviews/reuse.zip") as archive:
        candidates = {
            row["id"]
            for row in csv.DictReader(io.StringIO(archive.read("reuse.csv").decode()))
            if row["status"] == "unflagged" and ra.design_for(row["id"]).motion == "free"
        }
    # Some assets are also packaged with scenes. Use the dedicated model archives.
    found = defaultdict(list)
    for path in sorted(DOCS.glob("*-0.21.0.zip")):
        with ZipFile(path) as archive:
            for member in archive.namelist():
                if member.endswith(".glb") and (name := Path(member).stem) in candidates:
                    found[name].append((path, member))
    if candidates != found.keys():
        raise ValueError(candidates - found.keys())
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["id", "span_mm", "left_gap_mm", "right_gap_mm", "archive", "glb_sha256"])
    by_pack = defaultdict(list)
    for name in sorted(found):
        path, member = found[name][0]
        by_pack[path].append((member, name))
    for path, group in by_pack.items():
        with ZipFile(path) as archive:
            for member, name in group:
                sites = ra.Place("item", ra.simulation_asset(name)).interaction_points()
                if not {"left_side", "right_side"} <= sites.keys():
                    out.writerow([name, "", "", "", "", ""])
                    continue
                data = archive.read(member)
                mesh = trimesh.load_scene(
                    io.BytesIO(data), file_type="glb", process=False
                ).to_mesh()
                values = measure(sites, mesh)
                if not np.isfinite(values).all():
                    raise ValueError(name)
                out.writerow([name, *np.round(values, 3), path.name, sha256(data).hexdigest()])


if __name__ == "__main__":
    main()
