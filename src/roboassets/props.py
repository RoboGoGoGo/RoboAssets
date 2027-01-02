"""Rigid everyday props in Extended Models. Dimensions and physics are estimates."""

import json
from copy import deepcopy
from functools import lru_cache
from importlib.resources import files

from .construction_parts import _asset, _visual
from .object_types import supplement_names, supplement_title


@lru_cache(maxsize=1)
def _rows():
    ledger = files("roboassets").joinpath("data/props.json")
    return {row["name"]: row for row in json.loads(ledger.read_text(encoding="utf8"))}


def names(query="", *, family=None, object_type=None):
    """Search by ID, display title, creator or original name within a family or type."""
    return tuple(supplement_names(_rows(), query, family, object_type))


def display_title(name):
    """Display name used in Studio. info() preserves the original pack record."""
    return supplement_title(_rows()[name])


def info(name):
    """Get the dimensions in metres, mass in kg, source credit and file digests."""
    return deepcopy(_rows()[name])


def load(name):
    """Construct one free box with paired mesh contacts."""
    return _asset(_rows()[name])


def visual(name):
    """Return the attributed GLB from a local props pack after checking its hash."""
    return _visual(_rows()[name])
