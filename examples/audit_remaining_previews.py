"""Screen remaining default entries and widths against all released Studio previews."""

import csv
import io
import sys
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from audit_reuse import released_previews
from audit_visuals import ROOT, feature


def previews(rows):
    expected = {r["id"]: r["preview_sha256"] for r in rows}
    for name, data in released_previews(expected):
        if sha256(data).hexdigest() != expected[name]:
            raise ValueError(f"Stale preview for {name}. Run examples/audit_reuse.py")
        yield name, data


def extract(pair):
    name, data = pair
    mask, aspect, color = feature(io.BytesIO(data))
    if isinstance(mask, str):
        raise ValueError((name, mask))
    return name, (mask.ravel(), aspect, color)


def main():
    with ZipFile(ROOT / "docs/reviews/reuse.zip") as archive:
        rows = list(csv.DictReader(io.StringIO(archive.read("reuse.csv").decode())))
    with ThreadPoolExecutor(4) as pool:
        features = dict(pool.map(extract, previews(rows)))
    masks, aspects, colors = zip(*(features[r["id"]] for r in rows), strict=True)
    masks = np.array(masks)
    aspects = np.array(aspects)
    colors = np.array(colors)
    areas = masks.sum(axis=1)
    defaults = np.unique([r["default_id"] for r in rows], return_inverse=True)[1]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["first", "second", "mask_iou", "aspect_factor", "median_rgb_distance"])
    candidates = np.array([r["status"] == "unflagged" for r in rows])
    indices = np.arange(len(rows))
    for i in np.flatnonzero(candidates):
        # Area ratio is a strict upper bound on intersection over union.
        keep = np.flatnonzero(
            (defaults != defaults[i])
            & (~candidates | (indices > i))
            & (areas >= 0.985 * areas[i])
            & (areas * 0.985 <= areas[i])
            & (aspects <= 1.03 * aspects[i])
            & (aspects * 1.03 >= aspects[i])
        )
        rgb = np.linalg.norm(colors[keep] - colors[i], axis=1)
        keep = keep[rgb <= 18]
        intersection = (masks[keep] & masks[i]).sum(axis=1)
        score = intersection / (areas[i] + areas[keep] - intersection)
        for j in np.flatnonzero(score >= 0.985):
            k = keep[j]
            ratio = aspects[k] / aspects[i]
            out.writerow(
                [
                    rows[i]["id"],
                    rows[k]["id"],
                    round(score[j], 6),
                    round(max(ratio, 1 / ratio), 6),
                    round(np.linalg.norm(colors[i] - colors[k]), 3),
                ]
            )


if __name__ == "__main__":
    main()
