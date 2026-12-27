"""Read certified faces and dependency credits from an official LDraw library."""

import hashlib
import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ARCHIVE_SHA = "5aa29ab0e89f8956922eb3ccee8bdc98b99c1b51f2766ca3419315b9ad210241"
LICENSE = "Licensed under CC BY 4.0 : see CAreadme.txt"
ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "build/extended-parts"
URL = "https://library.ldraw.org/library/official/"
EXCLUDE = re.compile(
    r"pattern|print|sticker|decal|colou?r|decorat|logo|chrome|mould|rubber|flexible|torso|hair|helmet|headwear|duplo|tread|cloth|hose|band|cable|fabric|elastic|string|rope|soft |shortcut|"
    r"\b(?:red|green|yellow|grey|black|white|blue|trans|gun|rifle|sword|pistol|weapon|blaster|launcher|projectile|knife|bomb|cannon|axe|spear|missile|saber|bow|dagger|shield|batman|darth|harry|potter|star wars|marvel|disney|ninjago|minecraft|superman|hulk|mickey|spider-man|yoda|bionicle|mask)\b",
    re.I,
)
SKIP = {
    "Minifig",
    "Figure",
    "Constraction",
    "Constraction Accessory",
    "Minifig Head",
    "Minifig Leg",
    "Sheet Plastic",
    "Sheet Cardboard",
    "Minifig Neckwear",
    "Minifig Hipwear",
    "Minifig Footwear",
    "Clikits",
    "Scala",
    "Belville",
    "Homemaker",
    "Arm",
    "Tyre",
}


def family(text):
    text = text.lower().replace("w/", "with")
    text = re.sub(
        r"\b(?:black|white|light|dark|red|green|yellow|bluish|blue|grey|old|new|version|small|medium|large|left|right|long|short|wide|thin|thick|narrow|type|number|ribbed|smooth|chrome|silver|gold|transparent)\b",
        " ",
        text,
    )
    text = re.sub(r"\b(?:x|[0-9]+[a-z]{0,2}|[a-z])\b", " ", text)
    return " ".join(re.findall(r"[a-z]+", text))


def meta(text, key):
    match = re.search(r"^0 " + key + r" +([^\r\n]+)", text, re.M)
    return match.group(1).strip() if match else ""


def library():
    path = CACHE / "complete.zip"
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("Unexpected LDraw release, review before importing")
    with ZipFile(path) as z:
        return {
            p[6:].lower(): z.read(p).decode("utf8", errors="replace")
            for p in z.namelist()
            if p.endswith(".dat")
        }


def candidates(db):
    choices = defaultdict(list)
    for key, text in db.items():
        if not re.fullmatch(r"parts/[0-9]+[a-z]?\.dat", key):
            continue
        if not meta(text, "!LDRAW_ORG").startswith(("Part UPDATE", "Part ORIGINAL")):
            continue
        title = " ".join(text.splitlines()[0].split()[1:])
        cat = meta(text, "!CATEGORY") or title.split()[0]
        if title[0] in "~_=|" or EXCLUDE.search(title) or cat in SKIP:
            continue
        choices[family(title)].append((title, key, cat))
    return choices


class Source:
    def __init__(self, db):
        self.db = db

        self.mesh = lru_cache(maxsize=800)(self.mesh)

    def mesh(self, path):
        text = self.db[path]
        if meta(text, "!LICENSE") != LICENSE or not meta(text, "Author:"):
            raise ValueError("license")
        if "!TEXMAP" in text:
            raise ValueError("texture")
        deps = {path}
        geometry = []
        flat = []
        clockwise = invert = False
        for line in text.splitlines():
            x = line.split()
            if not x:
                continue
            if x[:2] == ["0", "BFC"]:
                if "CW" in x:
                    clockwise = True
                if "CCW" in x:
                    clockwise = False
                invert = "INVERTNEXT" in x
            elif x[0] == "1":
                name = " ".join(x[14:]).lower().replace(chr(92), "/")
                ref = next(
                    (root + name for root in ("parts/", "p/") if root + name in self.db), None
                )
                if not ref:
                    raise ValueError("missing reference")
                triangles, used = self.mesh(ref)
                deps.update(used)
                if len(triangles):
                    matrix = np.asarray(x[5:14], float).reshape(3, 3)
                    transformed = triangles @ matrix.T + np.asarray(x[2:5], float)
                    if invert != (np.linalg.det(matrix) < 0):
                        transformed = transformed[:, ::-1]
                    geometry.append(transformed)
                invert = False
            elif x[0] in ("3", "4"):
                points = np.asarray(x[2:], float).reshape(-1, 3)
                if clockwise:
                    points = points[::-1]
                flat.append(points[:3])
                if len(points) == 4:
                    flat.append(points[[0, 2, 3]])
        if flat:
            geometry.append(np.array(flat))
        return (np.concatenate(geometry) if geometry else np.empty((0, 3, 3))), frozenset(deps)

    def read(self, path):
        triangles, deps = self.mesh(path)
        # LDraw is Y-down. Rotate to Z-up, scale to metres and seat the lowest point.
        v = triangles[:, :, [0, 2, 1]] * [0.0004, -0.0004, -0.0004]
        v = v[:, ::-1, :]
        v = np.round(v, 8)
        good = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1) > 2.1e-13
        v = v[good]
        if not (12 <= len(v) <= 38000) or not np.isfinite(v).all():
            raise ValueError("triangle count")
        lo = v.min((0, 1))
        size = v.max((0, 1)) - lo
        if min(size) < 0.001 or max(size) > 0.4:
            raise ValueError("size")
        v -= lo + size * [0.5, 0.5, 0]
        return v.astype("f"), deps

    def attribution(self, deps):
        result = {}
        for path in sorted(deps):
            text = self.db[path]
            contributors = [meta(text, "Author:")]
            contributors.extend(
                re.findall(r"^0 !HISTORY [0-9-]+ (\[[^\]]+\]|\{[^}]+\})", text, re.M)
            )
            result[path] = list(dict.fromkeys(contributors))
        return result


def projections(v):
    import cv2

    points = v.reshape(-1, 3)
    size = points.max(0) - points.min(0)
    # Up to an axis permutation, independent scale and mirror.
    order = np.argsort(-size)
    points = (points - points.min(0)) / size
    xyz = np.rint(points[:, order] * 47).astype("i").reshape(-1, 3, 3)
    views = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        mask = np.zeros((48, 48), dtype="uint8")
        for face in np.ascontiguousarray(xyz[:, :, [a, b]]):
            cv2.fillConvexPoly(mask, face, 1)
        views.append(mask)
    return views


if __name__ == "__main__":
    import collections

    db = library()
    source = Source(db)
    records = []
    masks = []
    counts = collections.Counter()
    for group, variants in sorted(candidates(db).items()):
        for title, path, category in sorted(variants, key=lambda row: (len(row[0]), row[1])):
            try:
                v, deps = source.read(path)
            except ValueError as ex:
                counts[str(ex)] += 1
                continue
            size = np.ptp(v.reshape(-1, 3), axis=0)
            masks.append(projections(v))
            records.append(
                {
                    "title": title,
                    "path": path,
                    "category": category,
                    "group": group,
                    "triangles": len(v),
                    "size": size.tolist(),
                    "alternates": len(variants) - 1,
                }
            )
            break
    print(len(records), counts, collections.Counter(r["category"] for r in records))
    (CACHE / "options.json").write_text(json.dumps(records, indent=1))
    np.save(CACHE / "masks.npy", masks)
