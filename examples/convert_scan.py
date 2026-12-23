"""Convert a locally downloaded Google Research Fuel scan to a self-contained GLB.

Use the scan's metric coordinate frame. Preserve the object's triangles and
independent position, normal and texture indices, even at UV seams.
"""

import argparse
import hashlib
import io
import json
import re
import struct
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

CREDIT = "Copyright 2020 Google LLC. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/"


def read_obj(data):
    lines = data.splitlines()

    def read(prefix, n):
        values = b" ".join(line[len(prefix) :] for line in lines if line.startswith(prefix))
        return np.fromstring(values, dtype=np.float64, sep=" ").reshape(-1, n)

    positions = read(b"v ", 3)
    normals = read(b"vn ", 3)
    uv = read(b"vt ", 2)
    faces = [s[2:] for s in lines if s.startswith(b"f ")]
    if not faces or any(len(f.split()) != 3 for f in faces):
        raise ValueError("Expected triangular scan")
    triplets = (
        np.fromstring(b" ".join(faces).replace(b"/", b" "), dtype=np.int64, sep=" ").reshape(-1, 3)
        - 1
    )
    counts = np.array([len(positions), len(uv), len(normals)])
    if len(triplets) != 3 * len(faces) or np.any(triplets < 0) or np.any(triplets >= counts):
        raise ValueError("Invalid position, normal or texture index")
    keys, inverse = np.unique(np.ravel_multi_index(triplets.T, counts), return_inverse=True)
    p, t, n = np.unravel_index(keys, counts)
    return positions[p], normals[n], uv[t], inverse.reshape(-1, 3)


def encode(positions, normals, uv, indices, texture, source):
    binary = bytearray()
    views = []
    accessors = []

    def view(data):
        binary.extend(bytes(-len(binary) % 4))
        views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)})
        binary.extend(data)
        return len(views) - 1

    def attribute(data, kind, component=5126):
        row = {
            "bufferView": view(data.tobytes()),
            "componentType": component,
            "type": kind,
            "count": len(data),
        }
        if not accessors:
            row.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        accessors.append(row)
        return len(accessors) - 1

    def yup(values):
        return (values[:, [0, 2, 1]] * [1, 1, -1]).astype("<f4")

    attrs = {
        "POSITION": attribute(yup(positions), "VEC3"),
        "NORMAL": attribute(yup(normals), "VEC3"),
        "TEXCOORD_0": attribute(uv.astype("<f4"), "VEC2"),
    }
    short = len(positions) <= 65535
    index = attribute(
        indices.ravel().astype("<u2" if short else "<u4"), "SCALAR", 5123 if short else 5125
    )
    image = view(texture)
    binary.extend(bytes(-len(binary) % 4))
    doc = {
        "asset": {
            "version": "2.0",
            "copyright": CREDIT,
            "generator": "RoboAssets",
            "extras": {"source": source},
        },
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "scan", "mesh": 0}],
        "meshes": [
            {"name": "scan", "primitives": [{"attributes": attrs, "indices": index, "material": 0}]}
        ],
        "materials": [
            {
                "name": "Captured surface",
                "pbrMetallicRoughness": {
                    "baseColorTexture": {"index": 0},
                    "metallicFactor": 0.0,
                    "roughnessFactor": 0.72,
                },
            }
        ],
        "textures": [{"source": 0}],
        "images": [{"bufferView": image, "mimeType": "image/jpeg"}],
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": views,
        "accessors": accessors,
    }
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(binary), len(header), b"JSON")
        + header
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )


def convert(archive, source):
    with ZipFile(archive) as bundle:
        meta = bundle.read("metadata.pbtxt").decode()
        if "Google LLC" not in meta or "Creative Commons Attribution 4.0" not in meta:
            raise ValueError("Check upstream attribution")
        geometry = bundle.read("meshes/model.obj")
        pixels = bundle.read("materials/textures/texture.png")
    pos, normal, uv, indices = read_obj(geometry)
    if not all(np.isfinite(a).all() for a in (pos, normal, uv)):
        raise ValueError("Nonfinite scan data")
    lengths = np.linalg.norm(normal, axis=1)
    if lengths.min() < 1e-6:
        raise ValueError("Missing surface normals")
    normal /= lengths[:, None]
    uv[:, 1] = 1 - uv[:, 1]
    size = np.ptp(pos, axis=0)
    if min(size) <= 0:
        raise ValueError("Invalid dimensions")
    pos -= pos.min(axis=0) + size * [0.5, 0.5, 0]
    image = Image.open(io.BytesIO(pixels)).convert("RGB")
    image.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
    texture = io.BytesIO()
    image.save(texture, "JPEG", quality=92, subsampling=0)
    payload = encode(pos, normal, uv, indices, texture.getvalue(), source)
    # A coarse occupancy signature distinguishes shapes sharing a rectangular collider.
    grid = np.clip(((pos / size + [0.5, 0.5, 0]) * 12).astype(int), 0, 11)
    hist = np.zeros((12, 12, 12), dtype=bool)
    hist[tuple(grid.T)] = True
    colors = np.asarray(image)[
        np.clip((uv[:, 1] * image.height).astype(int), 0, image.height - 1),
        np.clip((uv[:, 0] * image.width).astype(int), 0, image.width - 1),
    ]
    info = {
        "size": size.tolist(),
        "faces": len(indices),
        "color": np.median(colors, axis=0).astype(int).tolist(),
        "occupancy": np.packbits(hist).tobytes().hex(),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "mesh_sha256": hashlib.sha256(geometry).hexdigest(),
        "texture_sha256": hashlib.sha256(pixels).hexdigest(),
        "tags": dict(re.findall(r'key: "([^"]+)"\s+value: "([^"]*)"', meta)),
        "categories": re.findall(r'(?:first|second): "([^"]+)"', meta),
    }
    return payload, info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("source")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data, stats = convert(args.archive, args.source)
    args.output.write_bytes(data)
    print(json.dumps(stats, indent=2))
