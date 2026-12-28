"""Rigid everyday props in Extended Models. Dimensions and physics are estimates."""

import json
from copy import deepcopy
from functools import lru_cache
from importlib.resources import files

from .construction_parts import _asset, _visual


@lru_cache(maxsize=1)
def _rows():
    ledger = files("roboassets").joinpath("data/props.json")
    return {row["name"]: row for row in json.loads(ledger.read_text(encoding="utf8"))}


def names(query="", *, family=None):
    """Search by ID, title, creator or original name, optionally within a family."""
    terms = query.casefold().split()
    return tuple(
        key
        for key, row in _rows().items()
        if (family is None or family == row["family"])
        and all(
            term in f"{key} {row['title']} {row['creator']} {row['original']}".casefold()
            for term in terms
        )
    )


def info(name):
    """Get the dimensions in metres, mass in kg, source credit and file digests."""
    return deepcopy(_rows()[name])


def load(name):
    """Construct one free box with paired mesh contacts."""
    return _asset(_rows()[name])


def visual(name):
    """Return the attributed GLB from a local props pack after checking its hash."""
    return _visual(_rows()[name])
