"""The offline viewer must serve the same models as the Python API and the archives."""

import csv
import io
import json
import zlib
from base64 import b64decode
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets import captures
from roboassets.collection import VISUALS
from roboassets.consumer import CONSUMER
from roboassets.kitchen_knives import KNIVES
from roboassets.molded import MOLDED
from roboassets.presets import RETAIL
from roboassets.produce import PRODUCE
from roboassets.refrigerators import DESIGNS as REFRIGERATORS
from roboassets.textured_goods import GOODS as TEXTURED
from roboassets.workbench import DESIGNS as WORKBENCH

RETAIL_NAMES = (
    RETAIL.keys()
    | MOLDED.keys()
    | CONSUMER
    | PRODUCE.keys()
    | TEXTURED.keys()
    | KNIVES.keys()
    | {"egg", "salad_tomato"}
)

SUPPLEMENT = (
    RETAIL_NAMES | captures.MODELS.keys() | VISUALS | REFRIGERATORS.keys() | WORKBENCH.keys()
)
VERSION = version("roboassets")
DOCS = Path(__file__).resolve().parents[1] / "docs"


def test_studio_previews_match_release():
    """Catch a missing, incomplete or stale preview archive before Studio starts."""
    digest = sha256((DOCS / f"browser-{VERSION}.zip").read_bytes())
    robots = DOCS / f"robots-{VERSION}.zip"
    digest.update(robots.read_bytes())
    with ZipFile(robots) as archive:
        variants = json.loads(archive.read("index.json"))["configurations"]
    models = {entry.name for entry in ra.search()} | set(variants)
    layouts = set(ra.ENVIRONMENTS) | set(ra.SETS)
    with ZipFile(DOCS / f"studio-previews-{VERSION}.zip") as previews:
        assert previews.read("source.sha256").decode().strip() == digest.hexdigest()
        names = [name for name in previews.namelist() if name.endswith(".webp")]
        assert len(names) == len(set(names))
        assert set(names) == {f"{name}.webp" for name in (models - SUPPLEMENT) | layouts}
        for name in names:
            image = previews.read(name)
            assert image[:4] == b"RIFF" and image[8:12] == b"WEBP", name
            assert int.from_bytes(image[4:8], "little") + 8 == len(image), name


def _library():
    with ZipFile(DOCS / f"browser-{VERSION}.zip") as archive:
        assert archive.testzip() is None
        html = archive.read("RoboAssets.html")
    assert b"/* viewer-bundle */" not in html and b"<script src=" not in html
    data = html.split(b'<script type="application/json" id="data">', 1)[1].split(b"</script>", 1)[0]
    robots = html.split(b'<script type="application/json" id="robots">', 1)[1].split(
        b"</script>", 1
    )[0]
    library = json.loads(data)
    buffers = [zlib.decompress(b64decode(value)) for value in library["buffers"]]
    return library["items"], buffers, json.loads(robots)


def _glb(row, buffers):
    if isinstance(row["file"], list):
        page, lo, hi = row["file"]
        assert 0 <= page < len(buffers)
        assert 0 <= lo < hi <= len(buffers[page]) <= 128 * 1024
        data = buffers[page][lo:hi]
    else:
        data = zlib.decompress(b64decode(row["file"]))
    # Offsets in the table refer to the complete file, including shared views.
    pieces = []
    index = 0
    restored = 0
    for offset, block in row["shared"]:
        assert 0 <= block < len(buffers)
        stop = offset - restored
        assert index <= stop <= len(data)
        pieces.extend((data[index:stop], buffers[block]))
        restored += len(buffers[block])
        index = stop
    pieces.append(data[index:])
    return b"".join(pieces)


def _check_room(row, glb):
    key = row["name"]
    info = ra.environment_info(key)
    assert row["robots"] == info["robots"]
    assert row["description"] == info["description"]
    assert row["access"] == info["access"] == json.loads(b64decode(row["native"]))["access"]
    assert row["footprints"] == {
        p.name: np.round(p.bounds[:, :2].ravel(), 5).tolist()
        for p in ra.place_environment(key, robot="preset")
        if p.bounds[0, 2] < 2
    }
    _check_views(glb, row["roomViews"], ra.room_poses(key, robot="preset"))


def _check_views(glb, views, poses):
    end = 20 + int.from_bytes(glb[12:16], "little")
    members = {n["name"] for n in json.loads(glb[20:end])["nodes"]}
    assert [p["title"] for p in views] == list(poses)
    # Column-major matrices in the Y-up GLB must map back to the native Z-up poses.
    basis = np.eye(4)[[0, 2, 1, 3]]
    basis[2] *= -1
    for pose in views:
        expected = poses[pose["title"]]
        seen = set()
        for move in pose["moves"]:
            matrix = np.array(move["matrix"]).reshape(4, 4, order="F")
            for node in move["nodes"]:
                assert node in members and node not in seen
                seen.add(node)
                np.testing.assert_allclose(basis.T @ matrix @ basis, expected[node], atol=1e-10)
        assert seen == expected.keys()


def test_offline_downloads():
    items, buffers, robots = _library()
    assert robots.keys() == ra.robots.RIGS.keys()
    entries = [e for e in ra.search() if e.name not in SUPPLEMENT]
    linked = {key for row in items if row["kind"] == "Rooms" for key in row["parts"]}
    dependencies = {row["name"] for row in items if row.get("roomDependency")}
    assert dependencies == linked & SUPPLEMENT
    assert len(items) == len(entries) + len(ra.SETS) + len(ra.ENVIRONMENTS) + len(dependencies)
    index = {row["name"]: row for row in items}
    assert len(index) == len(items)
    verified = set()
    for pack in ("refrigerators", "studio200", "home200", "retail"):
        with ZipFile(DOCS / f"{pack}-{VERSION}.zip") as archive:
            for entry in json.loads(archive.read("index.json"))["models"]:
                name = entry["name"]
                if name not in dependencies:
                    continue
                stem = f"{entry['family']}/{name}"
                assert _glb(index[name], buffers) == archive.read(stem + ".glb")
                native = b64decode(index[name]["native"])
                assert native == archive.read(stem + ".ggg")
                fidelity = "L2" if name in REFRIGERATORS else "L0"
                assert ra.ggg.loads(native) == ra.load(name, fidelity=fidelity)
                verified.add(name)
    assert verified == dependencies
    defaults = {t.default_id for t in ra.designs() if t.default_id not in SUPPLEMENT}
    with (
        ZipFile(DOCS / f"visuals-{VERSION}.zip") as visuals,
        ZipFile(DOCS / f"sizes-{VERSION}.zip") as sizes,
        ZipFile(DOCS.parent / "studio/public/reviews/striking-studies.zip") as tools,
    ):
        base_ids = {p for p in visuals.namelist() if p.endswith(".glb")}
        size_ids = {p for p in sizes.namelist() if p.endswith(".glb")}
        assert base_ids.isdisjoint(size_ids)
        assert base_ids | size_ids == {f"{e.family}/{e.name}.glb" for e in entries}
        assert base_ids == {
            f"{t.family}/{t.default_id}.glb" for t in ra.designs() if t.default_id not in SUPPLEMENT
        }
        assert len(size_ids) == sum(len(t.widths_mm) - 1 for t in ra.designs() if t.widths_mm)
        for archive, files in ((visuals, base_ids), (sizes, size_ids)):
            table = list(csv.DictReader(io.StringIO(archive.read("index.csv").decode())))
            assert sorted(row["file"] for row in table) == sorted(files)
            for row in table:
                design = ra.design_for(row["name"])
                assert row["file"] == f"{design.family}/{row['name']}.glb"
                assert row["design"] == design.key
                assert row["default_id"] == design.default_id
                widths = design.widths_mm
                assert row["min_width_mm"] == (str(widths[0]) if widths else "")
                assert row["max_width_mm"] == (str(widths[-1]) if widths else "")
                width = widths[design.preset_ids.index(row["name"])] if widths else ""
                assert row["width_mm"] == str(width)
        # Version 0.21 shipped the old mallet presets. Pin their original
        # native bytes and check the same replacement pack Studio loads.
        legacy = sorted(e.name for e in entries if e.family == "mallets")
        digest = sha256(b"".join(b64decode(index[n]["native"]) for n in legacy))
        assert (
            digest.hexdigest() == "0a9cf97fb9314d53e820fbd49eff245ee4ca7f5f1c8bf2c66e432769b4a0c01a"
        )
        for entry in entries:
            row = index[entry.name]
            assert row["kind"] == "Models"
            assert tuple(row["components"]) == entry.components
            glb = _glb(row, buffers)
            design = ra.design_for(entry.name)
            assert row.get("line") == (design.key.split("/")[1] if design.widths_mm else None)
            archive = visuals if entry.name in defaults else sizes
            assert glb == archive.read(f"{entry.family}/{entry.name}.glb")
            assert ("image" in row) == (entry.name in defaults)
            if entry.name in defaults:
                assert b64decode(row["image"])[8:12] == b"WEBP"
            through = entry.family in ("turned_parts", "spools", "castors")
            precise = through or entry.name in ("dinner_fork", "butter_spreader", "cheese_plane")
            asset = ra.load(entry.name, fidelity="L1" if precise else "L0")
            if through:
                assert asset.radial.foot == 0
            if entry.name in robots:
                data = robots[entry.name]
                robot = ra.robots.load_robot(entry.name)
                assert data["mobile"] == asset.movable
                assert b64decode(data["urdf"]) == robot.urdf()
                poses = {}
                neutral = robot.part_poses()
                for title, q in robot.poses.items():
                    poses[title] = {
                        name: transform @ np.linalg.inv(neutral[name])
                        for name, transform in robot.part_poses(q).items()
                        if not np.allclose(transform, neutral[name], atol=1e-10, rtol=0)
                    }
                _check_views(glb, data["views"], poses)
            assert row["codes"] == [m.text for m in asset.markings if m.style == "barcode"]
            native = ra.ggg.loads(b64decode(row["native"]))
            if entry.family == "mallets":
                assert native.name == entry.name
                current = tools.read(f"mallets/{entry.name}.ggg")
                assert ra.ggg.loads(current) == ra.load(entry.name, fidelity="L1")
            else:
                assert native == asset
            if asset.joints:
                end = 20 + int.from_bytes(glb[12:16], "little")
                nodes = {n["name"] for n in json.loads(glb[20:end])["nodes"]}
                for joint, spec in zip(asset.joints, row["joints"], strict=True):
                    assert joint.name == spec["name"] and joint.travel == spec["travel"]
                    members = {p.name for p in asset.parts if p.visible and p.link == joint.name}
                    assert members and set(spec["members"]) == members and members <= nodes


def test_offline_layouts():
    items, buffers, _ = _library()
    index = {row["name"]: row for row in items}
    for archive, keys in (("environments.zip", ra.ENVIRONMENTS), ("everyday.zip", ra.SETS)):
        with ZipFile(DOCS / archive) as bundle:
            layouts = json.loads(bundle.read("index.json"))["sets"]
            for key in keys:
                row = index[key]
                glb = _glb(row, buffers)
                assert glb == bundle.read(f"sets/{key}.glb")
                if key in ra.ENVIRONMENTS:
                    _check_room(row, glb)
                else:
                    assert "roomViews" not in row
                assert json.loads(b64decode(row["native"]))["instances"] == layouts[key]
                assert row["parts"] == [p.get("asset", p["name"]) for p in layouts[key]]
                assert all(index[name]["kind"] == "Models" for name in row["parts"])


def test_retail_downloads():
    entries = {e.name: e for e in ra.search() if e.name in RETAIL_NAMES}
    with ZipFile(DOCS / f"retail-{VERSION}.zip") as archive:
        index = json.loads(archive.read("index.json"))
        assert index["version"] == VERSION and index["units"] == "mm"
        assert len(index["models"]) == len(RETAIL_NAMES) == 356
        assert {row["name"] for row in index["models"]} == entries.keys() == RETAIL_NAMES
        expected = {"README.txt", "LICENSE", "LICENSE-CONTENT", "index.json"}
        for row in index["models"]:
            name = row["name"]
            model = ra.load(name)
            assert ra.create(name) == model
            assert ra.load(name, fidelity="L1").movable
            size = np.round(np.ptp(model.bounds, axis=0) * 1000, 1).tolist()
            assert row == dict(**json.loads(json.dumps(asdict(entries[name]))), size=size)
            path = f"{row['family']}/{name}"
            preview = f"previews/{name}.webp"
            expected.update((path + ".ggg", path + ".glb", preview))
            assert ra.ggg.loads(archive.read(path + ".ggg")) == model
            glb = archive.read(path + ".glb")
            assert glb[:4] == b"glTF" and int.from_bytes(glb[8:12], "little") == len(glb)
            end = 20 + int.from_bytes(glb[12:16], "little")
            nodes = {node["name"] for node in json.loads(glb[20:end])["nodes"] if "mesh" in node}
            assert nodes == {p.name for p in model.parts if p.visible} | {
                f"print.{mark.name}" for mark in model.markings
            }, name
            image = archive.read(preview)
            assert image[:4] == b"RIFF" and image[8:12] == b"WEBP", name
            assert int.from_bytes(image[4:8], "little") + 8 == len(image), name
        assert sorted(archive.namelist()) == sorted(expected)


def test_published_flatware_matches_review_and_native_models():
    from roboassets.flatware import PRESSED

    with (
        (DOCS / "reviews/flatware.csv").open(encoding="utf8") as source,
        ZipFile(DOCS / f"visuals-{VERSION}.zip") as visuals,
    ):
        reviews = {row["id"]: row for row in csv.DictReader(source)}
        assert reviews.keys() == PRESSED.keys()
        for name, row in reviews.items():
            mesh = visuals.read(f"cutlery/{name}.glb")
            native = ra.ggg.dumps(ra.simulation_asset(name), inline=True)
            assert sha256(mesh).hexdigest() == row["glb_sha256"]
            assert sha256(native).hexdigest() == row["native_l1_sha256"]


def test_retail_glasses_match_review_and_studio():
    from roboassets.glassware import PICARDIE

    with (
        (DOCS / "reviews/glassware.csv").open(encoding="utf8") as source,
        ZipFile(DOCS / f"retail-{VERSION}.zip") as products,
        ZipFile(DOCS / f"studio-details-{VERSION}.zip") as previews,
    ):
        reviews = {row["model"]: row["model_sha256"] for row in csv.DictReader(source)}
        assert reviews.keys() == PICARDIE.keys()
        for name, digest in reviews.items():
            assert sha256(products.read(f"table_glassware/{name}.glb")).hexdigest() == digest
            assert products.read(f"previews/{name}.webp") == previews.read(f"{name}.webp")


@pytest.mark.parametrize("zopfli", [False, True])
def test_offline_compression_preserves_slices_and_standalone_files(zopfli):
    if zopfli:
        pytest.importorskip("zopfli.zlib")
    from examples.export_browser import compact, encode

    raw = b"native camera surface" * 128
    large = b"asset contact mesh" * 18000
    library = {
        "buffers": [encode(zlib.compress(raw)), encode(zlib.compress(b"small"))],
        "items": [
            {"file": [0, 0, len(raw)], "shared": []},
            {"file": encode(zlib.compress(large)), "shared": []},
        ],
    }
    compact(library, 1, zopfli=zopfli)
    buffers = [zlib.decompress(b64decode(buf)) for buf in library["buffers"]]
    assert buffers == [raw, b"small"]
    assert [_glb(row, buffers) for row in library["items"]] == [raw, large]
