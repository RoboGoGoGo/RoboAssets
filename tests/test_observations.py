import json
import struct
from hashlib import sha256

import pytest

import roboassets as ra


def write(root, *, skin=None):
    root.mkdir()
    data = ra.ggg.dumps(ra.storage(drawers=1), inline=True)
    key = "observed/" + sha256(data).hexdigest()
    ra.ggg.build_catalog(root / "catalog", [(key, data)])
    row = {
        "key": key,
        "label": "cabinet",
        "recording": "a" * 64,
        "track": "unit",
        "events": [{"event": "open"}],
    }
    if skin is not None:
        (root / "skins").mkdir()
        row["visual"] = f"skins/{sha256(skin).hexdigest()}.glb"
        (root / row["visual"]).write_bytes(skin)
    doc = {
        "schema": "robovision/library/1",
        "occurrences": [row, {**row, "track": "second", "events": []}],
    }
    (root / "library.json").write_text(json.dumps(doc))
    return row


def test_native_library_and_mixed_collection(tmp_path):
    path = tmp_path / "source"
    row = write(path)
    with ra.ObservationLibrary(path) as lib:
        assert len(lib) == 2 and len(lib.catalog) == 1
        (item,) = lib.search(label="cabinet", event="open", mechanism="slide")
        assert item is lib.get(row["recording"], "unit")
        assert item.place("left", (0.2, 0, 0)).asset == ra.storage(drawers=1)
        assert item.visual() is None and item.skin() is None
        assert lib.catalog.record(item.key) == item.record()
        out = tmp_path / "collection"
        ra.build_collection(
            out,
            [("workbench/drawer", item), ("workbench/fan", ra.reference("cooling_fan"))],
            max_records=1,
        )
        with pytest.raises(FileExistsError):
            ra.build_collection(out, [])
    with ra.ObservationLibrary(out) as mixed:
        assert list(mixed.catalog.keys()) == ["workbench/drawer", "workbench/fan"]
        assert len(mixed) == 1
        assert next(mixed.search(event="open")).asset == ra.storage(drawers=1)
        assert mixed.catalog["workbench/fan"].behavior == "powered"
        assert mixed.get(row["recording"], "unit").key == "workbench/drawer"


def test_record_digest_and_invalid_sources(tmp_path):
    root = tmp_path / "input"
    row = write(root)
    path = root / "library.json"
    doc = json.loads(path.read_bytes())
    for bad in (
        {"key": "invalid"},
        {"recording": "bad"},
        {"visual": "../other.glb"},
        {"track": "second"},
    ):
        doc["occurrences"][0] = {**row, **bad}
        path.write_text(json.dumps(doc))
        with pytest.raises(ValueError):
            ra.ObservationLibrary(root)
    doc["occurrences"][0] = row
    path.write_text(json.dumps(doc))
    # A valid but unrelated asset under the original ID must fail on access.
    (root / "catalog").rename(root / "previous")
    ra.ggg.build_catalog(root / "catalog", [(row["key"], ra.item("cup"))])
    with ra.ObservationLibrary(root) as lib:
        with pytest.raises(ValueError, match="checksum"):
            ra.build_collection(tmp_path / "bad", [("picked", next(iter(lib)))])
        assert not (tmp_path / "bad").exists()


def test_skin_integrity_and_no_external_files(tmp_path):
    raw = json.dumps({"meshes": [{}], "buffers": [{"uri": "file.glb"}]}).encode()
    data = struct.pack("<4sIII4s", b"glTF", 2, len(raw) + 20, len(raw), b"JSON") + raw
    path = tmp_path / "input"
    row = write(path, skin=data)
    with ra.ObservationLibrary(path) as lib:
        item = next(iter(lib))
        with pytest.raises(ValueError, match="self-contained"):
            item.visual()
        (path / row["visual"]).write_bytes(b"broken")
        with pytest.raises(ValueError, match="checksum"):
            item.visual()
