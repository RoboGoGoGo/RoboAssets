"""Discover models by object type, with stable candidate pools for sampling."""

import json
from importlib.resources import files


def _read(name):
    return json.loads(files("roboassets").joinpath("data", name).read_text("utf-8"))


_registry = _read("object_types.json")
PRODUCE = _registry["produce"]
DETAILS = _registry["details"]
# Existing groups have explicit selection lists. Indexing additional product
# names should never silently change a saved seed or a kitchen inventory.
_selected = {k: tuple(v) for k, v in {**PRODUCE, **_registry["objects"]}.items()}
DETAILED_MODELS = frozenset(name for ids in _selected.values() for name in ids)
_groups = dict(_selected)
for _key, _ids in _read("catalog_types.json").items():
    _groups[_key] = _groups.get(_key, ()) + tuple(_ids)
_BY_ID = {name: key for key, ids in _groups.items() for name in ids}


def object_type(name):
    """Semantic type for discovery. A shared name doesn't establish physical compatibility."""
    return _BY_ID.get(name)


def models_for(object_type, *, catalog=False):
    """Return IDs for this type. Use catalog=True to also see search-only candidates.

    For types with an established selection pool the default preserves its
    membership and order. Other types return the catalog group. Kitchen fit is
    checked separately, using the placements in the actual room.
    """
    if not catalog and object_type in _selected:
        return _selected[object_type]
    return _groups.get(object_type, ())


def model_alternatives(name, *, catalog=False):
    """Other IDs of the same type, optionally including search-only candidates."""
    return tuple(key for key in models_for(object_type(name), catalog=catalog) if key != name)
