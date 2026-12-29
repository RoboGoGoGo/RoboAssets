"""Shared lookup for bundled and locally converted catalog entries."""

import json
import os
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "build/casa"


@lru_cache(maxsize=1)
def rows():
    bundled = files("roboassets").joinpath("data/imported.json")
    entries = json.loads(bundled.read_text(encoding="utf8"))
    local = LOCAL / "index.json"
    if local.is_file():
        entries.extend(json.loads(local.read_text(encoding="utf8")))
    index = {entry["name"]: entry for entry in entries}
    if len(index) != len(entries) or any(not key.isidentifier() for key in index):
        raise ValueError("Duplicate or invalid imported model ID")
    return index


def member(name, ext):
    row = rows()[name]
    filename = f"{name}.{ext}"
    if row["local"]:
        data = (LOCAL / "models" / filename).read_bytes()
    else:
        root = Path(os.environ.get("ROBOASSETS_PACKS", ROOT / "docs"))
        with ZipFile(root / "imported-0.21.0.zip") as archive:
            data = archive.read(filename)
    if sha256(data).hexdigest() != row["digests"][ext]:
        raise ValueError(f"Checksum mismatch for {filename}")
    return data


def load(name):
    from .ggg import loads

    data = member(name, "ggg")
    if not data.startswith(b"GGG\x01I\x01"):
        raise ValueError("Expected an inline imported model")
    model = loads(data)
    if model.name != name:
        raise ValueError("Mismatched imported model")
    return model


def skin(model):
    from .exchange import import_mesh

    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "mesh.glb"
        path.write_bytes(member(model.name, "glb"))
        imported = import_mesh(path, name=model.name)
    np.testing.assert_allclose(imported.skin.bounds, model.bounds, atol=2e-6)
    return imported.skin
