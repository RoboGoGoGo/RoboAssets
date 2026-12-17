"""The offline viewer must serve the same models as the Python API and the archives."""

import json
import zlib
from base64 import b64decode
from pathlib import Path
from zipfile import ZipFile

import roboassets as ra

DOCS = Path(__file__).resolve().parents[1] / "docs"


def _library():
    with ZipFile(DOCS / "browser-0.19.0.zip") as archive:
        assert archive.testzip() is None
        html = archive.read("RoboAssets.html")
    assert b"/* viewer-bundle */" not in html and b"<script src=" not in html
    data = html.split(b'<script type="application/json" id="data">', 1)[1].split(b"</script>", 1)[0]
    return json.loads(data)


def test_offline_downloads():
    items = _library()
    entries = ra.search()
    assert len(items) == len(entries) + len(ra.SETS) + len(ra.ENVIRONMENTS)
    index = {row["name"]: row for row in items}
    assert len(index) == len(items)
    with ZipFile(DOCS / "visuals-0.19.0.zip") as visuals:
        for entry in entries:
            row = index[entry.name]
            assert row["kind"] == "Models"
            assert tuple(row["components"]) == entry.components
            glb = zlib.decompress(b64decode(row["file"]))
            assert glb == visuals.read(f"{entry.family}/{entry.name}.glb")
            assert b64decode(row["image"])[8:12] == b"WEBP"
            asset = ra.load(entry.name)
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
                assert zlib.decompress(b64decode(row["file"])) == bundle.read(f"sets/{key}.glb")
                assert json.loads(b64decode(row["native"]))["instances"] == layouts[key]
                assert row["parts"] == [p.get("asset", p["name"]) for p in layouts[key]]
                assert all(index[name]["kind"] == "Models" for name in row["parts"])
