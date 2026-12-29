"""Convert the pinned local RoboCasa installation into ordinary Studio model packets."""

import argparse
import csv
import io
import json
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image
from props.convert import contacts, geometry, preview
from robocasa_inventory import LICENSE_URL, PILOT

from roboassets import Asset, Finish, Joint, Part, Site, ggg

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build/casa/models"
KITCHEN = set(
    """
aluminum_foil baking_sheet basket blender_jug bottle_opener bowl can_opener cheese_grater
coffee_cup colander cup cutting_board digital_scale dish_brush fork glass_cup ice_cube_tray
jar jug kebab_skewer kettle_non_electric knife ladle measuring_cup mug oven_tray pan peeler
pitcher pizza_cutter placemat plate pot reamer rolling_pin salt_and_pepper_shaker saucepan
saucepan_lid scissors shaker skewers spatula spoon strainer straw teapot thermos tongs tray
tupperware water_bottle whisk wine_glass wooden_spoon
""".split()
)
HOUSEHOLD = {"bar_soap", "candle", "soap_dispenser", "sponge", "spray"}
SOURCES = {
    "lightwheel": ("Lightwheel AI", "objects_lightwheel"),
    "fixture": ("Lightwheel AI", "fixtures_lightwheel"),
    "aigen_objs": ("Luma AI generation", "aigen_objs"),
    "objaverse": ("Objaverse · artist unverified", "objaverse"),
}


def vec(element, key, default="0 0 0"):
    return np.array(element.get(key, default).split(), float)


def identifier(text):
    return re.sub("[^a-z0-9]+", "_", text.lower()).strip("_")


def visual(directory, xml, geom, scale, images):
    mesh = xml.find(f"asset/mesh[@name='{geom.get('mesh')}']")
    path = directory / mesh.attrib["file"]
    if not path.resolve().is_relative_to(directory.resolve()):
        raise ValueError("External mesh")
    # Materials are assigned by MJCF. Do not resolve OBJ material libraries.
    obj = tm.load_mesh(
        io.BytesIO(path.read_bytes()), file_type="obj", process=False, skip_materials=True
    )
    obj.update_faces(obj.nondegenerate_faces(height=1e-9))
    obj.remove_unreferenced_vertices()
    rot = tm.transformations.quaternion_matrix(vec(mesh, "refquat", "1 0 0 0"))[:3, :3]
    obj.vertices = (
        ((obj.vertices - vec(mesh, "refpos")) @ rot) * vec(mesh, "scale", "1 1 1") * scale
    )
    mat = xml.find(f"asset/material[@name='{geom.get('material')}']")
    tint = vec(mat if mat is not None else geom, "rgba", "1 1 1 1")
    image = None
    if mat is not None and mat.get("texture"):
        texture = xml.find(f"asset/texture[@name='{mat.get('texture')}']")
        file = directory / texture.attrib["file"]
        if not file.resolve().is_relative_to(directory.resolve()):
            raise ValueError("External texture")
        if file not in images:
            with Image.open(file) as im:
                rgb = im.convert("RGB")
            rgb.thumbnail((512, 512), Image.Resampling.LANCZOS)
            rgb.format = "JPEG"
            images[file] = rgb
        image = images[file]
    uv = getattr(obj.visual, "uv", None)
    if image and uv is None:
        # Some secondary surfaces have no authored texture coordinates.
        tint[:3] *= np.asarray(image.resize((1, 1)), float).reshape(3) / 255
        images[None] = True
        image = None
    obj.visual = tm.visual.TextureVisuals(
        uv=uv if image else None,
        material=tm.visual.material.PBRMaterial(
            baseColorTexture=image,
            baseColorFactor=tint,
            roughnessFactor=0.58,
            metallicFactor=0,
            doubleSided=True,
            alphaMode="BLEND" if tint[3] < 1 else "OPAQUE",
        ),
    )
    return obj


def extract(path, scale, fixture):
    xml = ET.parse(path)
    meshes, joints, images = [], {}, {}

    def walk(body, parent, offset):
        offset = offset + vec(body, "pos") * scale
        if body.get("quat") or (
            body.get("euler") and (body.findall("body") or body.findall("joint"))
        ):
            raise ValueError("Rotated body")
        controls = body.findall("joint")
        link = parent
        if controls and parent == "fixed":
            joint = controls[0]
            link = "j_" + identifier(joint.attrib["name"])
            if link in joints:
                raise ValueError("Duplicate joint")
            joints[link] = (joint, offset)
        for g in body.findall("geom"):
            if g.get("mesh") and (g.get("class") == "visual" or g.get("group") == "1"):
                obj = visual(path.parent, xml, g, scale, images)
                if body.get("euler"):
                    obj.apply_transform(
                        tm.transformations.euler_matrix(*vec(body, "euler"), axes="rxyz")
                    )
                obj.apply_translation(offset)
                meshes.append((link, obj))
        for child in body.findall("body"):
            walk(child, link, offset)

    walk(xml.find("worldbody"), "fixed" if fixture else "body", np.zeros(3))
    if not meshes:
        raise ValueError("Procedural fixture without a visual mesh")
    bounds = np.vstack([obj.bounds for _, obj in meshes])
    origin = (bounds.min(0) + bounds.max(0)) / 2
    origin[2] = bounds[:, 2].min()
    for _, obj in meshes:
        obj.apply_translation(-origin)
    return meshes, joints, origin, len(xml.findall("worldbody//joint")), None in images


def model(name, meshes, controls, origin, spec):
    parts, joints, sites = [], [], []
    if spec:
        tris = np.concatenate([obj.triangles for _, obj in meshes])
        size = np.ptp(tris.reshape(-1, 3), axis=0)
        center = np.array([0, 0, size[2] / 2])
        mass = float(np.prod(size) * spec["density"])
        parts.append(Part("piece", center, size, Finish((178, 169, 149)), "body", mass))
        if spec["graspable"]:
            axes = [1, 0, 2] if size[1] < size[0] else [0, 1, 2]
            norm = 2 * (tris - center) / size
            pair = contacts(norm[:, :, axes].copy(), False, 1 - size[axes[0]] / size[axes[1]])[
                :, axes
            ]
            if np.linalg.norm(pair[1] - pair[0]) > 0:
                sites = [
                    Site(side, "piece", ("grasp",), pt.clip(-1, 1))
                    for side, pt in zip(("left", "right"), pair, strict=True)
                ]
    else:
        for i, (link, obj) in enumerate(meshes):
            size = np.maximum(obj.extents, 1e-6)
            mass = 0 if link == "fixed" else float(np.prod(size) * 150)
            parts.append(
                Part(f"piece_{i}", obj.bounds.mean(0), size, Finish((173, 177, 180)), link, mass)
            )
        for key, (j, offset) in controls.items():
            group = [p for p in parts if p.link == key]
            if not group:
                continue
            # Native travel starts at rest. Only the larger side of a two-sided
            # control is represented. Continuous knobs preview one revolution.
            stop = max(vec(j, "range"), key=abs)
            pivot = None
            if j.get("type", "hinge") == "hinge":
                pivot = vec(j, "pos") + offset - origin
                if j.get("limited") == "false":
                    stop = 2 * np.pi
            elif j.get("type") != "slide":
                raise ValueError("Unsupported joint")
            handle = min(group, key=lambda p: p.center[1] - p.half[1]).center
            joints.append(
                Joint(
                    key,
                    np.sign(stop) * vec(j, "axis", "0 0 1"),
                    float(abs(stop)),
                    handle,
                    pivot,
                    float(j.get("damping", 0)),
                    max(0, float(j.get("frictionloss", 0))),
                )
            )
    return Asset(name, parts, joints, sites=sites)


def convert(job):
    root, row, spec, links = job
    rel = Path(row["source_file"])
    fixture = row["kind"] == "fixture"
    provider = "fixture" if fixture else rel.parts[1]
    author, archive = SOURCES[provider]
    family = rel.parts[1] if fixture else spec["category"]
    name = row["catalog_id"]
    base = STAGE / name

    meshes, controls, origin, count, missing_uv = extract(
        root / rel, np.asarray(spec["scale"] if spec else 1.0), fixture
    )
    asset = model(name, meshes, controls, origin, spec)
    scene = tm.Scene()
    for i, (_, obj) in enumerate(meshes):
        obj.apply_transform(tm.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        scene.add_geometry(
            obj,
            node_name=f"piece_{i}" if fixture else ("piece" if not i else f"detail_{i}"),
            geom_name=f"mesh_{i}",
        )
    category = (
        "kitchen"
        if fixture or family in KITCHEN
        else "household"
        if family in HOUSEHOLD
        else "groceries"
    )
    original = rel.parent.name
    title = re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", original.replace("_", " ")).capitalize()
    if not re.search("[a-zA-Z]", original):
        title = family.replace("_", " ").capitalize() + " " + original
    license_label = "CC BY 4.0"
    if provider == "objaverse":
        license_label = "Individual license unverified"
    elif provider == "aigen_objs":
        license_label = "CC BY 4.0 collection · generation terms unverified"
    changes = "Converted to metric GLB, cleaned triangles, compressed textures, estimated materials, mass and box collisions."
    if fixture:
        changes += f" {len(asset.joints)} of {count} joints approximated. Single-sided travel, estimated handles and no appliance effects."
    if missing_uv:
        changes += " Used average color on surfaces missing texture coordinates."
    if any(float(j.get("frictionloss", 0)) < 0 for j, _ in controls.values()):
        changes += " Negative friction loss set to zero."
    if rel in PILOT and original == "WoodenSpoon011":
        changes += " Removed zero-area faces and rebuilt normals."
    credit = {
        "creator": author,
        "source": links[archive],
        "original": original,
        "source_file": str(rel),
        "collection": "RoboCasa365",
        "collection_license": LICENSE_URL,
        "license": license_label,
        "changes": changes,
    }

    def annotate(doc):
        doc["asset"].update(extras=credit, copyright=f"{author} via RoboCasa365 · {license_label}")

    data = tm.exchange.gltf.export_glb(scene, include_normals=True, tree_postprocessor=annotate)
    v, n, uv, atlas = geometry(data)
    if not all(np.isfinite(a).all() for a in (v, n, uv)):
        raise ValueError("Nonfinite mesh")
    points = v.reshape(-1, 3)
    np.testing.assert_allclose([points.min(0), points.max(0)], asset.bounds, atol=2e-6)
    pic = preview(v, n, (0, 0, 0), uv, atlas)
    native = ggg.dumps(asset, inline=True)
    if ggg.loads(native) != asset:
        raise ValueError("Native round trip")
    for joint in asset.joints:
        for fraction in (0, 0.5, 1):
            if not np.isfinite(joint.transform(joint.travel * fraction)).all():
                raise ValueError("Invalid joint")
    record = dict(
        credit,
        name=name,
        title=title,
        family=family,
        category=category,
        provider=provider,
        size=np.ptp(asset.bounds, 0).tolist(),
        triangles=len(v),
        source_joints=count,
        geometry=sha256(points.round(6).tobytes()).hexdigest(),
    )
    for ext, content in (("glb", data), ("webp", pic), ("ggg", native)):
        record[ext] = sha256(content).hexdigest()
        base.with_suffix("." + ext).write_bytes(content)

    return record


def checked(job):
    try:
        return convert(job)
    except Exception as exc:
        return {"source_file": job[1]["source_file"], "error": str(exc)[:260]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assets", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse successful rows from the same inputs and converter",
    )
    args = parser.parse_args()
    root = args.assets
    links = json.loads((root / "box_links/box_links_assets.json").read_text())
    registry = json.loads((STAGE.parent / "registry.json").read_text())
    STAGE.mkdir(exist_ok=True, parents=True)
    with (ROOT / "docs/reviews/robocasa.csv").open() as stream:
        jobs = [
            (root, row, registry.get(row["source_file"]), links)
            for row in csv.DictReader(stream)
            if row["kind"] in {"object", "fixture"}
        ]
    if any(row["kind"] == "object" and spec is None for _, row, spec, _ in jobs):
        raise ValueError("The local registry is incomplete")
    jobs.sort(
        key=lambda j: (Path(j[1]["source_file"]) not in PILOT, j[1]["kind"], j[1]["source_file"])
    )
    report = STAGE.parent / "report.jsonl"
    completed = {}
    if args.resume and report.is_file():
        for line in report.read_text().splitlines():
            row = json.loads(line)
            if "error" not in row:
                completed[row["source_file"]] = row
        jobs = [j for j in jobs if j[1]["source_file"] not in completed]
    with ProcessPoolExecutor(args.workers) as pool, report.open("w") as stream:
        for row in completed.values():
            print(json.dumps(row), file=stream)
        for i, result in enumerate(pool.map(checked, jobs, chunksize=3), 1):
            print(json.dumps(result), file=stream, flush=True)
            if i % 100 == 0 or i <= 15:
                print(i, result.get("name", result.get("error")), flush=True)


if __name__ == "__main__":
    main()
