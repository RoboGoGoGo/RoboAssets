"""Produce the redistributable construction supplement and Python proxy data."""

import argparse
import json
import struct
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from numba import njit
from read_parts import CACHE, ROOT, URL, Source, library, meta
from render import preview, smooth

from roboassets import construction_parts, ggg

OUT = CACHE / "built"
PALETTE = [
    (29, 128, 164),
    (195, 62, 38),
    (225, 145, 30),
    (23, 134, 111),
    (64, 91, 153),
    (205, 96, 36),
    (107, 88, 146),
    (186, 47, 59),
    (102, 123, 138),
    (54, 116, 174),
]
CREDIT = "LDraw.org contributors · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/"
CHANGE = (
    "Converted to metric GLB, triangulated, centered, recolored and assigned normals by RoboAssets."
)
NOTICE = f"""{CREDIT}
{CHANGE}
Original files under {URL}
Per-file creators and contributors are in each GLB's asset.extras.credits.
This independent selection uses estimated masses, rigid boxes and sampled surface sites.
The CAD parts move as individual objects. No snap fits, powered behavior or joint assemblies.
"""


def digest(data):
    return sha256(data).hexdigest()


@njit(cache=True)
def contacts(tris, bounded=False, long_axis_penalty=0.0, center_only=False):
    # Raycast through both horizontal axes. Prefer separated surface contacts near
    # the center of the support envelope. Never place a site in an empty hole.
    best = -1.0e9
    pair = np.zeros((2, 3))
    radius = 0 if center_only else 8
    for axis in range(1 if center_only else 2):
        for i in range(-radius, radius + 1):
            for j in range(-radius, radius + 1):
                x = i / 9 + 0.00011
                y = j / 9 + 0.00027
                lo = 2.0
                hi = -2.0
                for t in tris:
                    xx = x - t[0, 1 - axis]
                    yy = y - t[0, 2]
                    a = t[1, 1 - axis] - t[0, 1 - axis]
                    b = t[1, 2] - t[0, 2]
                    c = t[2, 1 - axis] - t[0, 1 - axis]
                    d = t[2, 2] - t[0, 2]
                    det = a * d - b * c
                    if abs(det) < 1.0e-10:
                        continue
                    u = (xx * d - yy * c) / det
                    v = (yy * a - xx * b) / det
                    if u < 0 or v < 0 or u + v > 1:
                        continue
                    hit = (1 - u - v) * t[0, axis] + u * t[1, axis] + v * t[2, axis]
                    lo = min(lo, hit)
                    hi = max(hi, hit)
                if hi - lo < 0.001 or (bounded and (lo < -1 or hi > 1)):
                    continue
                score = hi - lo - 0.45 * (abs(x) + abs(y)) - 0.2 * abs(lo + hi)
                score -= axis * long_axis_penalty
                if score > best:
                    best = score
                    pair[0, axis] = lo
                    pair[1, axis] = hi
                    pair[:, 1 - axis] = x
                    pair[:, 2] = y
    if best < -100:
        raise ValueError("No surface pair")
    return pair


def glb(v, normals, rgb, credits, author, path):
    # Z-up native -> Y-up glTF. Flat buffers retain seams at hard edges.
    data = bytearray()
    views = []
    access = []
    for points in (v.reshape(-1, 3), normals):
        xyz = (points[:, [0, 2, 1]] * [1, 1, -1]).astype("<f4")
        views.append(
            {"buffer": 0, "byteOffset": len(data), "byteLength": xyz.nbytes, "target": 34962}
        )
        access.append(
            {
                "bufferView": len(views) - 1,
                "componentType": 5126,
                "count": len(xyz),
                "type": "VEC3",
                "min": xyz.min(0).tolist(),
                "max": xyz.max(0).tolist(),
            }
        )
        data.extend(xyz.tobytes())
    pbr = {
        "baseColorFactor": [*((np.asarray(rgb) / 255) ** 2.2).tolist(), 1],
        "roughnessFactor": 0.37,
        "metallicFactor": 0,
    }
    info = {
        "asset": {
            "version": "2.0",
            "generator": "RoboAssets",
            "copyright": f"{author} · {CREDIT}",
            "extras": {
                "source": URL + path,
                "changes": CHANGE,
                "sourceRoot": URL,
                "credits": credits,
            },
        },
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "piece", "mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "material": 0}]}],
        "materials": [{"doubleSided": True, "pbrMetallicRoughness": pbr}],
        "accessors": access,
        "bufferViews": views,
        "buffers": [{"byteLength": len(data)}],
    }
    header = json.dumps(info, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    return (
        struct.pack("<4sIIII", b"glTF", 2, len(header) + len(data) + 28, len(header), 0x4E4F534A)
        + header
        + struct.pack("<I4s", len(data), b"BIN\x00")
        + data
    )


def identity(path):
    return "ldraw_" + Path(path).stem


def init():
    global source
    source = Source(library())


def build(row):
    path = row["path"]
    key = identity(path)
    v, deps = source.read(path)
    title = row["title"]
    size = np.ptp(v.reshape(-1, 3), axis=0).astype(float).round(8)
    rgb = PALETTE[int(sha256(key.encode()).hexdigest()[:6], 16) % len(PALETTE)]
    points, ids = np.unique(v.reshape(-1, 3), axis=0, return_inverse=True)
    normals = smooth(v, ids.ravel(), len(points))
    if not np.isfinite(normals).all():
        raise ValueError(key)
    center = np.array([0.0, 0.0, size[2] / 2])
    normalized = 2 * (v - center) / size
    axes = [1, 0, 2] if size[1] < size[0] else [0, 1, 2]
    sites = contacts(normalized[:, :, axes].copy())[:, axes].clip(-1, 1).round(7)
    # A broad ABS envelope density, not a measured weight.
    mass = round(max(0.00005, np.prod(size) * 260), 8)
    author = meta(source.db[path], "Author:")
    binary = glb(v, normals, rgb, source.attribution(deps), author, path)
    image = preview(v, normals, rgb)
    family = "ldraw_" + row["category"].lower().replace(" ", "_")
    record = {
        "name": key,
        "family": family,
        "title": title,
        "creator": author,
        "path": path,
        "size": size.tolist(),
        "mass": mass,
        "rgb": rgb,
        "sites": sites.tolist(),
        "faces": len(v),
        "peer": identity(row["peer"]),
        "overlap": row["overlap"],
        "sha256": digest(binary),
        "native": None,
        "preview": digest(image),
    }
    native = ggg.dumps(construction_parts._asset(record), inline=True)
    record["native"] = digest(native)
    for ext, raw in (("glb", binary), ("webp", image), ("ggg", native)):
        (OUT / f"{key}.{ext}").write_bytes(raw)
    return record


def store(archive, name, data):
    archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED, compresslevel=6)


def publish(records, start=0):
    if len(records) != 2400 or len({r["sha256"] for r in records}) != len(records):
        raise ValueError("Check for repeated or missing models")
    for i in range(start, len(records), 200):
        batch = records[i : i + 200]
        pack = f"construction{i // 200 + 1:02d}"
        with ZipFile(ROOT / "docs" / f"{pack}-0.21.0.zip", "w") as z:
            store(z, "README.txt", NOTICE)
            store(z, "LICENSE-CONTENT.txt", (ROOT / "LICENSE-CONTENT").read_bytes())
            for row in batch:
                row["pack"] = pack
                for ext in ("glb", "ggg", "webp"):
                    fname = row["name"] + "." + ext
                    store(z, fname, (OUT / fname).read_bytes())
            store(z, "index.json", json.dumps(batch, separators=(",", ":")))
    (ROOT / "src/roboassets/data/construction.json").write_text(
        "[\n"
        + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in records)
        + "\n]\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--volume12-only",
        action="store_true",
        help="Keep the original eleven published packs intact",
    )
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    selected = json.loads((CACHE / "selected.json").read_text())
    records = []
    if args.volume12_only:
        for number in range(1, 12):
            with ZipFile(ROOT / "docs" / f"construction{number:02d}-0.21.0.zip") as archive:
                records.extend(json.loads(archive.read("index.json")))
        if [r["path"] for r in records] != [r["path"] for r in selected[:2200]]:
            raise ValueError("Base selection differs from the published packs")
    start = len(records)
    init()
    build(selected[start])
    with ProcessPoolExecutor(6, initializer=init) as pool:
        for row in pool.map(build, selected[start:], chunksize=6):
            records.append(row)
            if len(records) % 100 == 0:
                print(len(records), row["name"], flush=True)
    publish(records, start)
