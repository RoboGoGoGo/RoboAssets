"""The offline viewer must serve the same models as the Python API and the archives."""

import json
import zlib
from base64 import b64decode
from pathlib import Path
from zipfile import ZipFile

import numpy as np

import roboassets as ra

DOCS = Path(__file__).resolve().parents[1] / "docs"


def _library():
    with ZipFile(DOCS / "browser-0.20.0.zip") as archive:
        assert archive.testzip() is None
        html = archive.read("RoboAssets.html")
    assert b"/* viewer-bundle */" not in html and b"<script src=" not in html
    data = html.split(b'<script type="application/json" id="data">', 1)[1].split(b"</script>", 1)[0]
    robots = html.split(b'<script type="application/json" id="robots">', 1)[1].split(
        b"</script>", 1
    )[0]
    return json.loads(data), json.loads(robots)


def _check_room(row, glb):
    key = row["name"]
    info = ra.environment_info(key)
    assert row["robots"] == info["robots"]
    assert row["description"] == info["description"]
    _check_views(glb, row["roomViews"], ra.room_poses(key))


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
    items, robots = _library()
    assert robots.keys() == ra.robots.RIGS.keys()
    entries = ra.search()
    assert len(items) == len(entries) + len(ra.SETS) + len(ra.ENVIRONMENTS)
    index = {row["name"]: row for row in items}
    assert len(index) == len(items)
    with ZipFile(DOCS / "visuals-0.20.0.zip") as visuals:
        for entry in entries:
            row = index[entry.name]
            assert row["kind"] == "Models"
            assert tuple(row["components"]) == entry.components
            glb = zlib.decompress(b64decode(row["file"]))
            assert glb == visuals.read(f"{entry.family}/{entry.name}.glb")
            assert b64decode(row["image"])[8:12] == b"WEBP"
            asset = ra.load(entry.name, fidelity="L1" if entry.family == "turned_parts" else "L0")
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
            assert ra.ggg.loads(b64decode(row["native"])) == asset
            if asset.joints:
                end = 20 + int.from_bytes(glb[12:16], "little")
                nodes = {n["name"] for n in json.loads(glb[20:end])["nodes"]}
                for joint, spec in zip(asset.joints, row["joints"], strict=True):
                    assert joint.name == spec["name"] and joint.travel == spec["travel"]
                    members = {p.name for p in asset.parts if p.visible and p.link == joint.name}
                    assert members and set(spec["members"]) == members and members <= nodes
    for archive, keys in (("environments.zip", ra.ENVIRONMENTS), ("everyday.zip", ra.SETS)):
        with ZipFile(DOCS / archive) as bundle:
            layouts = json.loads(bundle.read("index.json"))["sets"]
            for key in keys:
                row = index[key]
                glb = zlib.decompress(b64decode(row["file"]))
                assert glb == bundle.read(f"sets/{key}.glb")
                if key in ra.ENVIRONMENTS:
                    _check_room(row, glb)
                else:
                    assert "roomViews" not in row
                assert json.loads(b64decode(row["native"]))["instances"] == layouts[key]
                assert row["parts"] == [p.get("asset", p["name"]) for p in layouts[key]]
                assert all(index[name]["kind"] == "Models" for name in row["parts"])
