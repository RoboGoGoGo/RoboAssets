"""Record dimensionless shape evidence from the published meshes, in native Z-up axes."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from convert import ROOT, geometry
from release import LEDGER


def profile(row):
    with ZipFile(ROOT / "docs" / (row["pack"] + "-0.21.0.zip")) as archive:
        data = archive.read(row["name"] + ".glb")
    assert sha256(data).hexdigest() == row["sha256"]
    v, *_ = geometry(data)
    points = v.reshape(-1, 3)
    norm = (points - points.min(0)) / np.ptp(points, axis=0)
    quantized = np.unique(np.rint(norm * 10000).astype("<i2"), axis=0)
    signature = sha256(quantized.tobytes()).hexdigest()
    # Intersect every triangle edge with five horizontal planes. Report the
    # actual lateral spans, as percentages of the total width and depth.
    a = norm.reshape(-1, 3, 3)
    b = np.roll(a, 1, axis=1)
    widths = []
    for level in (0.1, 0.3, 0.5, 0.7, 0.9):
        use = (a[:, :, 2] < level) != (b[:, :, 2] < level)
        p = a[use]
        if not len(p):
            widths.append("gap")
            continue
        delta = b[use] - p
        section = p[:, :2] + delta[:, :2] * ((level - p[:, 2]) / delta[:, 2])[:, None]
        widths.append("x".join(str(round(float(x) * 100, 1)) for x in np.ptp(section, axis=0)))
    return [row["name"], row["faces"], *widths, signature]


if __name__ == "__main__":
    records = json.loads(LEDGER.read_text())
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(profile, records, chunksize=8))
    if len({r[-1] for r in rows}) != len(rows):
        raise ValueError("Repeated normalized geometry")
    with (ROOT / "docs/reviews/props-shapes.csv").open("w") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(
            [
                "id",
                "faces",
                "at_10_pct",
                "at_30_pct",
                "at_50_pct",
                "at_70_pct",
                "at_90_pct",
                "normalized_vertex_sha256",
            ]
        )
        out.writerows(rows)
