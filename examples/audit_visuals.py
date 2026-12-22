"""Screen every Studio preview. Only use local photos keyed by catalog ID.

Run npm --prefix studio run prepare:catalog first. An optional JSON object maps
default design IDs to local filenames. Photos are never included in the output.
"""

import argparse
import csv
import io
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
VERSION = version("roboassets")
PREVIEWS = ROOT / "studio/public/catalog" / VERSION


def feature(path):
    """Estimate silhouette, aspect and median foreground color on a plain backdrop."""
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert("RGBA")
        image.thumbnail((160, 160))
    white = Image.new("RGB", image.size, "white")
    white.paste(image, mask=image.getchannel("A"))
    rgb = np.asarray(white, dtype=np.int16)
    if min(image.size) < 3:
        return "thin foreground"
    corners = rgb[np.ix_([0, 1, -2, -1], [0, 1, -2, -1])].reshape(-1, 3)
    bg = np.median(corners, axis=0)
    if np.max(abs(corners - bg)) > 32:
        return "complex background"
    mask = np.max(abs(rgb - bg), axis=-1) > 24
    if mask.mean() < 0.003 or mask.mean() > 0.92:
        return "uncertain foreground"
    yy, xx = np.where(mask)
    w, h = np.ptp(xx) + 1, np.ptp(yy) + 1
    if min(w, h) < 3:
        return "thin foreground"
    cropped = mask[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1]
    normalized = np.asarray(Image.fromarray(cropped).resize((48, 48), Image.Resampling.NEAREST))
    return normalized, w / h, np.median(rgb[mask], axis=0)


def compare(view, photo):
    if isinstance(view, str) or isinstance(photo, str):
        return (view if isinstance(view, str) else photo, "", "", "")
    a, aspect, rgb = view
    b, target, other = photo
    if not (a | b).any():
        return "uncertain foreground", "", "", ""
    iou = (a & b).sum() / (a | b).sum()
    ratio = max(aspect / target, target / aspect)
    distance = np.linalg.norm(rgb - other)
    return "measured", round(iou, 3), round(ratio, 3), round(distance, 1)


def audit(paths, output):
    with ZipFile(ROOT / f"docs/quality-{VERSION}.zip") as quality:
        inventory = list(csv.DictReader(quality.read("inventory.csv").decode().splitlines()))
        similar = Counter()
        for pair in csv.DictReader(quality.read("similar.csv").decode().splitlines()):
            similar.update([pair["first"], pair["second"]])
    ids = {r["id"] for r in inventory}
    defaults = {r["default_id"] for r in inventory}
    if len(ids) != len(inventory) or not defaults.issubset(ids) or paths.keys() - defaults:
        raise ValueError("Expected unique presets and photo keys drawn from default design IDs")
    with (ROOT / "docs/daily-review.csv").open(encoding="utf8") as stream:
        concerns = {r["id"]: r["inspect"] for r in csv.DictReader(stream)}

    def inspect(row):
        name = row["id"]
        preview = PREVIEWS / (name + ".webp")
        digest = sha256(preview.read_bytes()).hexdigest()
        front = feature(preview)
        photo = paths.get(name)
        values = ["no photo", "", "", ""]
        if name != row["default_id"]:
            values[0] = "variant"
        elif photo:
            values = compare(front, feature(photo))
        return {
            "id": name,
            "default_id": row["default_id"],
            "collection": row["collection"],
            "family": row["family"],
            "source_scope": row["scope"] or "none",
            "manual_flag": concerns.get(name, ""),
            "similar_designs": similar[name],
            "preview_sha256": digest,
            "foreground": front if isinstance(front, str) else "detected",
            "comparison": values[0],
            "mask_iou": values[1],
            "aspect_factor": values[2],
            "median_rgb_distance": values[3],
            "sources": row["sources"],
        }

    with ThreadPoolExecutor(max_workers=4) as workers:
        rows = list(workers.map(inspect, inventory))
    digests = Counter(r["preview_sha256"] for r in rows)
    for r in rows:
        r["identical_previews"] = digests[r["preview_sha256"]] - 1
    summary = {}
    for group in sorted({r["collection"] for r in rows}):
        presets = [r for r in rows if r["collection"] == group]
        designs = [r for r in presets if r["id"] == r["default_id"]]
        summary[group] = {
            "presets": len(presets),
            "designs": len(designs),
            "photos": sum(r["id"] in paths for r in designs),
            "measured": sum(r["comparison"] == "measured" for r in designs),
            "manual_flags": sum(bool(r["manual_flag"]) for r in designs),
            "no_source": sum(not r["sources"] for r in designs),
        }
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    table = io.StringIO()
    writer = csv.DictWriter(table, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    with ZipFile(output, "w") as archive:
        for name, data in [("coverage.csv", table.getvalue()), ("summary.json", text)]:
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--photos",
        type=Path,
        help="JSON mapping default IDs to image paths relative to the working directory",
    )
    parser.add_argument("--output", type=Path, default=Path("visual-coverage.zip"))
    args = parser.parse_args()
    audit(json.loads(args.photos.read_text()) if args.photos else {}, args.output)
