"""Bundle the built viewer, renders and downloadable models as one offline HTML file."""

import argparse
import base64
import io
import json
import zlib
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image

import roboassets as ra
from roboassets.collection.tool_contact import TOOLS
from roboassets.flatware import PRESSED

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BUILD = ROOT / "build"
BROWSER = ROOT / "browser"


def encode(data):
    return base64.b64encode(data).decode("ascii")


def _views_in_file(glb):
    """Yield binary glTF views with absolute byte offsets. Keep headers and padding local."""
    end = 20 + int.from_bytes(glb[12:16], "little")
    views = json.loads(glb[20:end]).get("bufferViews", [])
    previous = end + 8
    for view in sorted(views, key=lambda v: v.get("byteOffset", 0)):
        start = end + 8 + view.get("byteOffset", 0)
        stop = start + view["byteLength"]
        if start < previous or stop > len(glb):
            raise ValueError("Overlapping or invalid GLB buffer views")
        if stop - start >= 128:
            yield start, glb[start:stop]
        previous = stop


def pack(records):
    """Store repeated meshes and textures once across models, sets and rooms.

    Each record retains its exact GLB header and unique bytes. The offline
    viewer restores shared blocks at their original offsets only on demand.
    """
    counts = Counter(block for row in records for _, block in _views_in_file(row["file"]))
    pool = {block: i for i, block in enumerate(b for b, n in counts.items() if n > 1)}
    del counts
    buffers = [encode(zlib.compress(block, 9)) for block in pool]
    # Small GLB headers share a lot of structure. Compress them together in
    # bounded pages so a single selection never needs the whole catalog.
    limit = 128 * 1024
    page = bytearray()
    for row in records:
        glb = row["file"]
        shared = []
        local = bytearray()
        previous = 0
        for start, block in _views_in_file(glb):
            if block in pool:
                shared.append((start, pool[block]))
                local.extend(glb[previous:start])
                previous = start + len(block)
        local.extend(glb[previous:])
        row["shared"] = shared
        if len(local) >= limit:
            row["file"] = encode(zlib.compress(local, 9))
            continue
        if len(page) + len(local) > limit:
            buffers.append(encode(zlib.compress(page, 9)))
            page.clear()
        row["file"] = (len(buffers), len(page), len(page) + len(local))
        page.extend(local)
    if page:
        buffers.append(encode(zlib.compress(page, 9)))
    return {"items": records, "buffers": buffers}


def _compact_chunk(encoded, *, zopfli=False):
    """Optimize the zipped cost of a base64 page, including the outer deflate pass."""
    if len(encoded) < 140:
        return encoded
    raw = zlib.decompress(base64.b64decode(encoded))

    # A shorter inner stream can remove patterns that the final ZIP exploits.
    # Different windows help with the repeated values in dense mesh attributes.
    def cost(chunk):
        return len(zlib.compress(chunk.encode(), 6))

    candidates = [
        (1, 15, 8, 0),
        (6, 15, 8, 0),
        (9, 15, 8, zlib.Z_FILTERED),
        (9, 15, 8, zlib.Z_FIXED),
        *((9, 15, mem, 0) for mem in (4, 6, 7, 9)),
        *((9, window, 8, 0) for window in (10, 12, 13, 14)),
        *((level, 15, 8, 0) for level in (2, 3, 4, 5, 7, 8)),
    ]
    selected, score = encoded, cost(encoded)
    for level, window, mem, strategy in candidates:
        codec = zlib.compressobj(level, zlib.DEFLATED, window, mem, strategy)
        chunk = encode(codec.compress(raw) + codec.flush())
        if chunk != encoded and len(chunk) <= 1.4 * len(encoded) and (size := cost(chunk)) < score:
            selected, score = chunk, size
    if zopfli:
        from zopfli.zlib import compress

        chunk = encode(compress(raw, numiterations=5))
        if cost(chunk) < score:
            selected = chunk
    return selected


def compact(library, workers, *, zopfli=False):
    """Spend more CPU at release time, keeping downloads and mesh precision intact."""
    from concurrent.futures import ProcessPoolExecutor
    from functools import partial

    # Small GLBs reference slices of a shared page. Larger records carry a
    # compressed file directly. Shared page offsets stay in uncompressed bytes.
    buffers = library["buffers"]
    files = [row for row in library["items"] if isinstance(row["file"], str)]
    payloads = [*buffers, *(row["file"] for row in files)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        optimize = partial(_compact_chunk, zopfli=zopfli)
        result = pool.map(optimize, payloads, chunksize=16)
        for i in range(len(buffers)):
            buffers[i] = next(result)
        for row, compressed in zip(files, result, strict=True):
            row["file"] = compressed


def preview(image):
    image.thumbnail((144, 112), Image.Resampling.LANCZOS)
    target = io.BytesIO()
    image.save(target, "WEBP", quality=76)
    return encode(target.getvalue())


def joint(model, j):
    return {
        "name": j.name,
        "axis": j.axis,
        "travel": j.travel,
        "pivot": j.pivot,
        "members": [p.name for p in model.parts if p.visible and p.link == j.name],
    }


def _views(changes):
    """Group links sharing a displacement, in glTF column-major coordinates."""
    if __package__:
        from .export_sets import Y_UP
    else:
        from export_sets import Y_UP

    poses = []
    for title, nodes in changes.items():
        groups = {}
        for node, matrix in nodes.items():
            transform = tuple((Y_UP @ matrix @ Y_UP.T).T.ravel().tolist())
            groups.setdefault(transform, []).append(node)
        poses.append(
            {"title": title, "moves": [{"matrix": m, "nodes": ids} for m, ids in groups.items()]}
        )
    return poses


def room_views(name):
    return _views(ra.room_poses(name, robot="preset"))


def _robot_data():
    """Keep pose data outside the search index and the reusable model cache."""
    result = {}
    for key in ra.robots.RIGS:
        robot = ra.robots.load_robot(key)
        poses = {}
        for title, q in robot.poses.items():
            links = robot.transforms(q)
            poses[title] = {
                member: links[j.name]
                for j in robot.joints
                if not np.allclose(links[j.name], np.eye(4), atol=1e-10)
                for member in j.members
            }
        result[key] = {
            "views": _views(poses),
            "urdf": encode(robot.urdf()),
            "mobile": robot.asset.movable,
        }
    return json.dumps(result, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")


def layout_record(kind, name, places, rows, archive, image):
    bounds = np.stack([p.bounds for p in places])
    native = {"units": "metres, radians", "up": "Z", "instances": rows}
    info = {}
    if kind == "Rooms":
        info = ra.environment_info(name)
        native["access"] = info["access"]
        info["roomViews"] = room_views(name)
        # In placement order, with the slab first. Keep the local origin even
        # when the floor is offset. Omit overhead features above the route.
        info["footprints"] = {
            p.name: np.round(box[:, :2].ravel(), 5).tolist()
            for p, box in zip(places, bounds, strict=True)
            if box[0, 2] < 2
        }
    return {
        "name": name,
        "kind": kind,
        "parts": [p.asset.name for p in places],
        **info,
        "size": dimensions(bounds[:, 1].max(0) - bounds[:, 0].min(0)),
        "image": preview(image),
        "file": archive.read(f"sets/{name}.glb"),
        "native": encode(json.dumps(native, separators=(",", ":")).encode()),
    }


def room_dependencies(records):
    """Embed models used in rooms that ship separately from the base catalog."""
    used = {key for row in records if row["kind"] == "Rooms" for key in row["parts"]}
    missing = used - {row["name"] for row in records if row["kind"] == "Models"}
    for pack in ("refrigerators", "studio200", "home200", "retail"):
        with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as archive:
            for fields in json.loads(archive.read("index.json"))["models"]:
                name = fields["name"]
                if name not in missing:
                    continue
                missing.remove(name)
                stem = f"{fields['family']}/{name}"
                yield {
                    **fields,
                    "kind": "Models",
                    "codes": [],
                    "joints": fields.get("joints", []),
                    "roomDependency": True,
                    "file": archive.read(stem + ".glb"),
                    "native": encode(archive.read(stem + ".ggg")),
                    "image": preview(Image.open(io.BytesIO(archive.read(f"previews/{name}.webp")))),
                }
    if missing:
        raise ValueError(f"Missing room models: {sorted(missing)}")


def package():
    from everyday import render, rg

    result = []
    renderer = rg.Renderer(960, 720, shadow_size=512)
    for kind, items, place, filename in (
        ("Rooms", ra.ENVIRONMENTS, ra.place_environment, "environments.zip"),
        ("Sets", ra.SETS, ra.place_set, "everyday.zip"),
    ):
        with ZipFile(DOCS / filename) as archive:
            records = json.loads(archive.read("index.json"))["sets"]
            for name in items:
                print(f"Rendering {name}", flush=True)
                places = place(name, robot="preset") if kind == "Rooms" else place(name)
                result.append(
                    layout_record(
                        kind, name, places, records[name], archive, render(renderer, places)
                    )
                )
    with (
        ZipFile(DOCS / f"visuals-{version('roboassets')}.zip") as visuals,
        ZipFile(DOCS / f"sizes-{version('roboassets')}.zip") as sizes,
    ):
        for family in dict.fromkeys(e.family for e in ra.search()):
            with Image.open(DOCS / "catalog" / (family + ".jpg")) as sheet:
                cols = sheet.width // 240
                # Only the default ID owns the family card. The selected preset
                # has its own geometry, native data and interactive preview.
                cells = {t.default_id: i for i, t in enumerate(ra.designs(family=family))}
                if not cols or (len(cells) + cols - 1) // cols * 233 != sheet.height:
                    raise ValueError(f"Regenerate catalog image for {family}")
                for entry in ra.search(family=family):
                    poster = {}
                    if entry.name in cells:
                        i = cells[entry.name]
                        x, y = (i % cols) * 240, (i // cols) * 233
                        poster["image"] = preview(sheet.crop((x, y, x + 240, y + 200)))
                    # Keep through bores and thin flatware usable on download.
                    fidelity = (
                        "L1"
                        if entry.name in PRESSED
                        or entry.name in TOOLS
                        or entry.family in ("turned_parts", "castors", "spools")
                        else "L0"
                    )
                    model = ra.load(entry.name, fidelity=fidelity)
                    design = ra.design_for(entry.name)
                    archive = visuals if entry.name in cells else sizes
                    native = ra.ggg.dumps(model, inline=True)
                    if ra.ggg.loads(native) != model:
                        raise ValueError(entry.name)
                    result.append(
                        dict(
                            **asdict(entry),
                            **({"line": design.key.split("/")[1]} if design.widths_mm else {}),
                            kind="Models",
                            codes=[m.text for m in model.markings if m.style == "barcode"],
                            size=dimensions(np.ptp(model.bounds, axis=0)),
                            joints=[joint(model, j) for j in model.joints],
                            **poster,
                            file=archive.read(f"{family}/{entry.name}.glb"),
                            native=encode(native),
                        )
                    )
    result.extend(room_dependencies(result))
    return result


def dimensions(extent):
    return [round(float(x) * 1000, 1) for x in extent]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--compact",
        type=int,
        metavar="WORKERS",
        help="Optimize the offline ZIP using this many parallel workers",
    )
    parser.add_argument(
        "--zopfli", action="store_true", help="Also try slower Zopfli compression on each page"
    )
    args = parser.parse_args()
    if args.zopfli:
        if args.compact is None:
            parser.error("--zopfli requires --compact WORKERS")
        from importlib.util import find_spec

        if find_spec("zopfli") is None:
            parser.error("Install zopfli in the release environment to use --zopfli")
    if args.compact is not None and args.compact < 1:
        parser.error("--compact needs at least one worker")
    library = pack(package())
    if args.compact is not None:
        compact(library, args.compact, zopfli=args.zopfli)
    data = json.dumps(library, separators=(",", ":")).replace("<", "\\u003c")
    (BUILD / "library.json").write_text(data)
    bundle()


def bundle():
    licenses = "\n".join(
        (BROWSER / "node_modules" / name / "LICENSE").read_text() for name in ("three", "fflate")
    )
    html = (BROWSER / "index.html").read_text().replace("{{licenses}}", licenses)
    html = html.replace("{{version}}", version("roboassets"))
    html = html.replace(
        "/* viewer-bundle */", (BUILD / "viewer.js").read_text().replace("</script", "<\\/script")
    )
    html = html.replace("{{robots}}", _robot_data())
    html = html.replace("{{library}}", (BUILD / "library.json").read_text())
    with ZipFile(DOCS / f"browser-{version('roboassets')}.zip", "w") as archive:
        for name in ("LICENSE", "LICENSE-CONTENT"):
            archive.writestr(ZipInfo(name), (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED)
        for notice in ("mobile_dual_arm.NOTICE.txt", "panda.NOTICE.txt"):
            archive.writestr(ZipInfo(notice), (ROOT / "src/roboassets/data" / notice).read_bytes())
        archive.writestr(
            ZipInfo("RoboAssets.html"), html.encode(), compress_type=ZIP_DEFLATED, compresslevel=9
        )


if __name__ == "__main__":
    main()
