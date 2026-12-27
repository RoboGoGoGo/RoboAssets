"""Cross-check the public selection, archived meshes and functional proxies."""

import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

from roboassets import construction_parts as parts
from roboassets import ggg

DOCS = Path(__file__).resolve().parents[1] / "docs"


def test_part_lookup_and_pack_validation(tmp_path, monkeypatch):
    name = "ldraw_6572"
    assert name in parts.names("suspension arm", family="ldraw_technic")
    row = parts.info(name)
    model = parts.load(name)
    row["size"][0] = 0
    assert parts.info(name)["size"][0] > 0
    assert model.name == name
    monkeypatch.setenv("ROBOASSETS_PACKS", str(DOCS))
    assert sha256(parts.visual(name)).hexdigest() == row["sha256"]
    monkeypatch.setenv("ROBOASSETS_PACKS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="ROBOASSETS_PACKS"):
        parts.visual(name)
    with ZipFile(tmp_path / f"{row['pack']}-0.21.0.zip", "w") as archive:
        archive.writestr(name + ".glb", b"wrong")
    with pytest.raises(ValueError, match="checksum"):
        parts.visual(name)


def on_surface(triangles, point):
    # Independently check both sites against the actual float32 export.
    candidates = triangles[
        np.all((triangles.min(1) <= point + 1e-7) & (triangles.max(1) >= point - 1e-7), axis=1)
    ]
    for a, b, c in candidates:
        u, v = np.linalg.lstsq(np.stack((b - a, c - a), axis=1), point - a, rcond=None)[0]
        if (
            u >= -1e-4
            and v >= -1e-4
            and u + v <= 1.0001
            and np.linalg.norm(a + u * (b - a) + v * (c - a) - point) < 1e-7
        ):
            return True
    return False


def test_all_published_geometry_credits_and_grasp_sites():
    names = set(parts.names())
    assert len(names) == 2200
    seen = set()
    geometry = set()
    for pack in sorted(DOCS.glob("construction??-0.21.0.zip")):
        with ZipFile(pack) as archive:
            batch = json.loads(archive.read("index.json"))
            assert len(batch) == 200
            for row in batch:
                name = row["name"]
                assert row == parts.info(name)
                assert name not in seen and name != row["peer"] and row["peer"] in names
                assert 0 < row["overlap"] < 0.96
                seen.add(name)
                native = archive.read(name + ".ggg")
                assert ggg.loads(native).name == name
                assert ggg.dumps(parts.load(name), inline=True) == native
                assert sha256(native).hexdigest() == row["native"]
                assert sha256(archive.read(name + ".webp")).hexdigest() == row["preview"]
                glb = archive.read(name + ".glb")
                assert sha256(glb).hexdigest() == row["sha256"]
                end = 20 + int.from_bytes(glb[12:16], "little")
                gltf = json.loads(glb[20:end])
                credits = gltf["asset"]["extras"]["credits"]
                assert credits[row["path"]][0] == row["creator"]
                assert all(people[0] for people in credits.values())
                assert "creativecommons.org/licenses/by/4.0/" in gltf["asset"]["copyright"]
                points, normals = np.frombuffer(glb, dtype="<f4", offset=end + 8).reshape(2, -1, 3)
                geometry.add(sha256(points).digest())
                assert len(points) == 3 * row["faces"]
                assert np.allclose(np.linalg.norm(normals, axis=1), 1)
                xyz = points[:, [0, 2, 1]] * [1, -1, 1]
                size = np.asarray(row["size"])
                assert np.allclose(np.ptp(xyz, axis=0), size, atol=1e-8)
                assert abs(xyz[:, 2].min()) < 1e-8
                center = np.array([0, 0, size[2] / 2])
                for site in row["sites"]:
                    assert on_surface(xyz.reshape(-1, 3, 3), center + size * site / 2), name
    assert seen == names and len(geometry) == len(names)
