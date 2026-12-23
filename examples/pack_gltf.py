"""Embed a trusted local Poly Haven 1K glTF and retain its material maps."""

import hashlib
import io
import json
import struct
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image


def pack(path: Path, source: str, authors: str):
    doc = json.loads(path.read_bytes())
    (buffer,) = doc["buffers"]
    data = bytearray((path.parent / buffer.pop("uri")).read_bytes())
    if len(data) != buffer["byteLength"]:
        raise ValueError("Incomplete buffer")
    # Measure world-space mesh positions with all node transforms applied.
    scene = trimesh.load_scene(path, process=False, skip_materials=True)
    positions = scene.to_geometry().vertices
    low = positions.min(axis=0)
    high = positions.max(axis=0)
    dims = (high - low)[[0, 2, 1]]
    if not np.isfinite(positions).all() or min(dims) <= 0:
        raise ValueError("Invalid geometry")
    active = doc["scenes"][doc.get("scene", 0)]
    offset = -(high + low) / 2
    offset[1] = -low[1]
    active["nodes"], children = [len(doc["nodes"])], active["nodes"]
    doc["nodes"].append({"name": "scan", "translation": offset.tolist(), "children": children})
    doc["asset"]["extras"] = {"source": source, "attribution": authors + " / Poly Haven, CC0 1.0"}
    colors = []
    for im in doc["images"]:
        file = path.parent / im.pop("uri")
        with Image.open(file) as original:
            if original.mode != "RGB":
                raise ValueError(f"Check texture mode {file.name}")
            stream = io.BytesIO()
            original.save(stream, "JPEG", quality=90, subsampling=0)
            if "_diff" in file.name:
                colors.append(original.resize((1, 1)).getpixel((0, 0)))
        raw = stream.getvalue()
        data.extend(bytes(-len(data) % 4))
        im.update(mimeType="image/jpeg", bufferView=len(doc["bufferViews"]))
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)})
        data.extend(raw)
    data.extend(bytes(-len(data) % 4))
    buffer["byteLength"] = len(data)
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    glb = (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(data), len(header), b"JSON")
        + header
        + struct.pack("<I4s", len(data), b"BIN\0")
        + data
    )
    grid = np.clip(((positions - low) / (high - low) * 12).astype(int), 0, 11)
    occupied = np.zeros((12, 12, 12), dtype=bool)
    occupied[grid[:, 0], 11 - grid[:, 2], grid[:, 1]] = True
    return glb, {
        "size": dims.tolist(),
        "faces": len(scene.to_geometry().faces),
        "color": np.mean(colors, axis=0).astype(int).tolist() if colors else [130] * 3,
        "occupancy": np.packbits(occupied).tobytes().hex(),
        "sha256": hashlib.sha256(glb).hexdigest(),
    }
