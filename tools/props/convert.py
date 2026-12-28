"""Adapt individually selected static Objaverse GLBs to rigid tabletop and room props."""

import hashlib
import io
import json
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/construction"))
from export_parts import contacts  # noqa: E402
from read_parts import projections  # noqa: E402
from render import preview  # noqa: E402

D = ROOT / "build/extended-next"
OUT = D / "out"
Image.MAX_IMAGE_PIXELS = 17000000
warnings.filterwarnings("error", category=Image.DecompressionBombWarning)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def raw(r):
    data = (D / "sources" / (r["id"] + ".glb")).read_bytes()
    if digest(data) != r["digest"]:
        raise ValueError("Source hash")
    doc = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
    if (
        any("uri" in t for k in ("buffers", "images") for t in doc.get(k, []))
        or doc.get("animations")
        or doc.get("skins")
        or len(doc["nodes"]) > 500
    ):
        raise ValueError("external, rigged or complex")
    scene = tm.load_scene(
        io.BytesIO(data), file_type="glb", process=False, merge_primitives=False, allow_remote=False
    )
    meshes = scene.dump()
    if not meshes or len(meshes) > 80 or sum(len(m.faces) for m in meshes) > 25000:
        raise ValueError("mesh count")
    return meshes


def adapt(r):
    meshes = raw(r)
    size = r["mm"] / 1000
    scene = tm.Scene()
    scenes = []
    for m in meshes:
        if not np.isfinite(m.vertices).all():
            raise ValueError("nonfinite")
        m.update_faces(m.nondegenerate_faces(height=max(m.extents) * 1e-7))
        if not len(m.faces):
            continue
        m.remove_unreferenced_vertices()
        m.metadata.clear()
        v = m.visual
        if v.kind == "texture":
            mat = v.material
            img = mat.baseColorTexture
            if (
                mat.alphaMode == "BLEND"
                and mat.baseColorFactor is not None
                and mat.baseColorFactor[3] < 60
            ):
                raise ValueError("transparent")
            if img is not None and v.uv is not None:
                if not np.isfinite(v.uv).all():
                    raise ValueError("nonfinite uv")
                img = img.convert("RGB")
                img.thumbnail((384, 384), Image.Resampling.LANCZOS)
                img.format = "JPEG"
            else:
                img = None
            m.visual = tm.visual.TextureVisuals(
                uv=v.uv if img else None,
                material=tm.visual.material.PBRMaterial(
                    baseColorTexture=img,
                    baseColorFactor=mat.baseColorFactor,
                    roughnessFactor=max(
                        0.28, mat.roughnessFactor if mat.roughnessFactor is not None else 0.62
                    ),
                    metallicFactor=mat.metallicFactor or 0,
                    doubleSided=True,
                ),
            )
        scenes.append(m)
    bounds = np.vstack([m.bounds for m in scenes])
    scale = size / np.ptp(bounds, 0).max()
    origin = (bounds.min(0) + bounds.max(0)) / 2
    origin[1] = bounds[:, 1].min()
    for i, m in enumerate(scenes):
        m.vertices = (m.vertices - origin) * scale
        scene.add_geometry(m, node_name=f"part_{i}", geom_name=f"shape_{i}")
    scene.metadata.update(
        creator=r["author"],
        source="https://sketchfab.com/3d-models/" + r["id"],
        title=r["name"],
        license=r["license"],
        changes="Rescaled, centered, flattened, cleaned and optimized materials.",
    )
    data = tm.exchange.gltf.export_glb(scene, include_normals=True)
    if len(data) > 1600000:
        raise ValueError("large")
    return data


def geometry(data):
    meshes = tm.load_scene(io.BytesIO(data), file_type="glb", process=False).dump()
    points = []
    normals = []
    uvs = []
    images = []
    offset = 0
    for m in meshes:
        v = m.visual
        props = np.zeros((len(m.vertices), 8), np.float32)
        props[:, 2] = -1
        props[:, 5:] = 208
        if v.kind == "texture":
            mat = v.material
            img = mat.baseColorTexture
            if img is not None and img.width > 384:
                img.thumbnail((384, 384), Image.Resampling.LANCZOS)
            if img and v.uv is not None:
                props[:, :2] = v.uv
                props[:, 2:5] = offset, img.width, img.height
                images.append(np.array(img.convert("RGB")))
                offset += img.height
            factor = mat.baseColorFactor
            if factor is not None:
                props[:, 5:] = np.power(factor[:3] / 255, 1 / 2.2) * 255
            elif img:
                props[:, 5:] = 255
            colors = v.vertex_attributes.get("color")
            if colors is not None:
                props[:, 5:] *= np.power(colors[:, :3] / 255, 1 / 2.2)
        elif v.kind == "vertex":
            props[:, 5:] = np.power(v.vertex_colors[:, :3] / 255, 1 / 2.2) * 255
        points.append(m.triangles)
        normals.append(m.vertex_normals[m.faces])
        uvs.append(props[m.faces])
    atlas = np.zeros((max(1, offset), 384, 3), np.uint8)
    y = 0
    for img in images:
        atlas[y : y + len(img), : img.shape[1]] = img
        y += len(img)

    def zup(v):
        return (np.concatenate(v)[:, :, [0, 2, 1]] * [1, -1, 1]).astype("f")

    return zup(points), zup(normals).reshape(-1, 3), np.concatenate(uvs), atlas


def convert(r):
    uid = r["id"]
    base = OUT / uid
    try:
        data = adapt(r)
        v, n, uv, atlas = geometry(data)
        if not np.isfinite(n).all() or not np.isfinite(v).all() or not np.isfinite(uv).all():
            raise ValueError("geometry")
        if len(v) < 52:
            raise ValueError("few faces")
        size = np.ptp(v.reshape(-1, 3), axis=0).astype(float)
        if size.min() < max(0.001, size.max() * 0.015):
            raise ValueError("thin")
        center = [0, 0, size[2] / 2]
        norm = 2 * (v - center) / size
        if abs(norm).max() > 1.0001:
            raise ValueError("bounds")
        axes = [1, 0, 2] if size[1] < size[0] else [0, 1, 2]
        sites = contacts(norm[:, :, axes].copy(), False, 1 - size[axes[0]] / size[axes[1]])[
            :, axes
        ].clip(-1, 1)
        pic = preview(v, n, (0, 0, 0), uv, atlas)
        with Image.open(io.BytesIO(pic)) as im:
            a = np.array(im)
            mask = a[:, :, 3] > 160
            if mask.sum() < 4700:
                raise ValueError("coverage")
            rgb = (
                np.maximum(18, np.minimum(245, np.median(a[mask, :3], axis=0))).astype(int).tolist()
            )
        base.with_suffix(".webp").write_bytes(pic)
        base.with_suffix(".glb").write_bytes(data)
        np.save(base.with_suffix(".npy"), np.packbits(projections(v)))
        base.with_suffix(".json").write_text(
            json.dumps(
                {
                    "size": size.round(8).tolist(),
                    "sites": sites.round(7).tolist(),
                    "rgb": rgb,
                    "faces": len(v),
                    "sha256": digest(data),
                    "preview": digest(pic),
                    "bytes": len(data),
                }
            )
        )
        return "ok"
    except Exception as e:
        return str(e)[:95]


def source(row):
    return {
        "id": row["uid"],
        "mm": row["length_mm"],
        "digest": row["source_sha256"],
        "author": row["creator"],
        "name": row["original"],
        "license": "cc0" if "zero" in row["license"] else "by",
    }


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    rows = json.loads((ROOT / "src/roboassets/data/props.json").read_text())
    with ProcessPoolExecutor(8) as pool:
        for row, result in zip(
            rows, pool.map(convert, map(source, rows), chunksize=4), strict=True
        ):
            if result != "ok":
                raise ValueError((row["name"], result))
