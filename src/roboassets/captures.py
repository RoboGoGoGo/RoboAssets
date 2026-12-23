"""Metric proxies for externally authored objects. Full skins live in release packs."""

import json
import os
from dataclasses import replace
from hashlib import sha256
from importlib.metadata import version
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from .model import Asset, Finish, Part, Site

MODELS = json.loads(files("roboassets").joinpath("data/captures.json").read_text(encoding="utf8"))
PACKS = {
    pack: tuple(k for k, row in MODELS.items() if row["pack"] == pack)
    for pack in sorted({row["pack"] for row in MODELS.values()})
}


def asset(name, finish=None):
    spec = MODELS[name]
    size = spec["size"]
    body = Part(
        "scan",
        (0, 0, size[2] / 2),
        tuple(size),
        finish or Finish(tuple(spec["rgb"])),
        "body",
        spec["grams"] / 1000,
    )
    axis = np.eye(3)[int(size[1] < size[0])]
    sites = tuple(
        Site(side + "_side", "scan", ("grasp",), axis * sign)
        for side, sign in (("left", -1), ("right", 1))
    )
    return Asset(name, [body], sites=sites)


def checked(name, data):
    if sha256(data).hexdigest() != MODELS[name]["sha256"]:
        raise ValueError(f"Visual checksum mismatch for {name}")
    return data


def visual(name):
    """Load and verify the original textured skin without a network dependency."""
    spec = MODELS[name]
    root = Path(os.environ.get("ROBOASSETS_PACKS", Path(__file__).resolve().parents[2] / "docs"))
    path = root / f"{spec['pack']}-{version('roboassets')}.zip"
    if not path.is_file():
        raise FileNotFoundError(f"Place {path.name} in ROBOASSETS_PACKS to use the textured scan")
    with ZipFile(path) as archive:
        return checked(name, archive.read(f"{spec['family']}/{name}.glb"))


def skin(model):
    """Bind all mesh nodes to one rigid body, preserving the source materials."""
    from .exchange import import_mesh

    with TemporaryDirectory() as temp:
        path = Path(temp) / "skin.glb"
        path.write_bytes(visual(model.name))
        imported = import_mesh(path, name=model.name)
    if not np.allclose(imported.skin.bounds, model.bounds, atol=1e-5):
        raise ValueError(f"Scan dimensions do not match {model.name}")
    return replace(imported, asset=model)
