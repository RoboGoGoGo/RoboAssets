"""Explicit groups of the same kind of object, independent of scene and SKU."""

import json
from importlib.resources import files

_registry = json.loads(files("roboassets").joinpath("data/object_types.json").read_text("utf-8"))
PRODUCE = _registry["produce"]
DETAILS = _registry["details"]
_TYPES = {key: tuple(ids) for key, ids in {**PRODUCE, **_registry["objects"]}.items()}
_BY_ID = {name: key for key, ids in _TYPES.items() for name in ids}


def object_type(name):
    """Return a stable semantic type, or None for a model without a reviewed group."""
    return _BY_ID.get(name)


def models_for(object_type):
    """Catalog IDs grouped by object meaning. Unlisted types return an empty tuple."""
    return _TYPES.get(object_type, ())


def model_alternatives(name):
    """Other IDs with this meaning. Check fit and capabilities before substitution."""
    return tuple(key for key in models_for(object_type(name)) if key != name)
