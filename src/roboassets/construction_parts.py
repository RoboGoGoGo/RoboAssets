"""Rigid construction parts from the separately distributed LDraw selection."""

import json
import os
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from zipfile import ZipFile

from .model import Asset, Finish, Part, Site


@lru_cache(maxsize=1)
def _rows():
    ledger = files("roboassets").joinpath("data/construction.json")
    return {row["name"]: row for row in json.loads(ledger.read_text(encoding="utf8"))}


def names(query="", *, family=None):
    """Return matching Extended IDs, optionally restricted to one part family."""
    terms = query.casefold().split()
    return tuple(
        key
        for key, row in _rows().items()
        if (family is None or family == row["family"])
        and all(term in f"{key} {row['title']} {row['creator']}".casefold() for term in terms)
    )


def info(name):
    """Return the source, pack, geometry and screening record for one part."""
    return deepcopy(_rows()[name])


def _asset(row):
    size = tuple(row["size"])
    part = Part(
        "piece", (0.0, 0.0, size[2] / 2), size, Finish(tuple(row["rgb"]), 0.37), "body", row["mass"]
    )
    sites = [
        Site(side + "_side", "piece", ("grasp",), tuple(point))
        for side, point in zip(("left", "right"), row["sites"], strict=True)
    ]
    return Asset(row["name"], [part], sites=sites)


def load(name):
    """Build the metric bounding box and opposing grasp sites without a mesh pack."""
    return _asset(_rows()[name])


def visual(name):
    """Read the attributed GLB from a local pack and check its digest."""
    return _visual(_rows()[name])


def _visual(row):
    name = row["name"]
    root = Path(os.environ.get("ROBOASSETS_PACKS", Path(__file__).resolve().parents[2] / "docs"))
    path = root / f"{row['pack']}-0.21.0.zip"
    if not path.is_file():
        raise FileNotFoundError(f"Place {path.name} in ROBOASSETS_PACKS to use the CAD mesh")
    with ZipFile(path) as archive:
        data = archive.read(name + ".glb")
    if sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"Visual checksum mismatch for {name}")
    return data
