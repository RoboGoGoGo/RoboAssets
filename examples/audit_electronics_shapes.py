"""Find silhouette neighbors in the prepared Studio catalog. Requires trimesh and OpenCV."""

import base64
import csv
import io
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import cv2
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
PACKETS = ROOT / "studio/public/catalog" / version("roboassets")


def silhouettes(row):
    path = PACKETS / (row["id"] + ".json")
    glb = zlib.decompress(base64.b64decode(json.loads(path.read_bytes())["file"]))
    if sha256(glb).hexdigest() != row["glbSha256"]:
        raise ValueError(f"Stale electronics review for {row['id']}")
    mesh = trimesh.load(
        io.BytesIO(glb), file_type="glb", force="mesh", process=False, skip_materials=True
    )
    vertices = mesh.vertices[:, [0, 2, 1]]
    vertices -= vertices.min(axis=0)
    size = vertices.max(axis=0)
    if min(size) <= 0:
        raise ValueError(row["id"])
    pixels = 128
    masks = []
    for scale in (max(size), size):
        points = np.rint((vertices - size / 2) / scale * (pixels - 3) + (pixels - 1) / 2).astype(
            np.int32
        )
        for axes in [[0, 1], [0, 2], [1, 2]]:
            mask = np.zeros((pixels, pixels), dtype=np.uint8)
            for face in np.ascontiguousarray(points[:, axes][mesh.faces]):
                cv2.fillConvexPoly(mask, face, 1)
            masks.append(mask)
    return np.stack(masks)


def neighbors(masks):
    count = len(masks)
    scores = np.zeros((count, count), np.float32)
    for view in range(3):
        flat = masks[:, view].reshape(count, -1).astype(np.float32)
        area = flat.sum(axis=1)
        intersection = flat @ flat.T
        scores += intersection / (area[None, :] + area[:, None] - intersection) / 3
    np.fill_diagonal(scores, -1)
    return scores.argmax(axis=1), scores.max(axis=1)


if __name__ == "__main__":
    with (ROOT / "docs/reviews/electronics.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["id"] == r["design"]]
    with ProcessPoolExecutor(5) as pool:
        masks = np.stack(list(pool.map(silhouettes, rows, chunksize=2)))
    nearest, overlap = neighbors(masks[:, :3])
    stretched, normalized = neighbors(masks[:, 3:])
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "peer", "iou", "normalized_peer", "normalized_iou"])
    for i, row in enumerate(rows):
        writer.writerow(
            [
                row["id"],
                rows[nearest[i]]["id"],
                round(float(overlap[i]), 5),
                rows[stretched[i]]["id"],
                round(float(normalized[i]), 5),
            ]
        )
