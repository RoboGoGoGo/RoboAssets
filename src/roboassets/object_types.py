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
# Imported models are visible via search(scope="installed"). Keep them out
# of the native ID lists, which callers can load without import support.
for _index in ("imported_types.json", "supplement_types.json"):
    for _key, _ids in _read(_index).items():
        _BY_ID.update(dict.fromkeys(_ids, _key))

# Preserve the pack records and their original attributions. A small
# number of legacy IDs have a misleading noun, e.g. a bitten apple filed as a tomato.
_TITLES = _read("prop_titles.json")
_LOCAL_TYPES = _read("local_import_types.json")


def supplement_title(row):
    """Corrected display name with the original creator credit."""
    title = _TITLES.get(row["name"])
    return f"{title} · {row['creator']}" if title else row["title"]


def supplement_names(rows, query, family, kind):
    """Search a separate Extended pack in its original order."""
    if kind is not None:
        kind = "_".join(kind.casefold().replace("-", " ").split())
    query = query.casefold().strip()
    terms = query.split()
    for name, row in rows.items():
        if family is not None and family != row["family"]:
            continue
        if kind is not None and kind != object_type(name):
            continue
        if terms and query != name:
            key = name.rsplit("_", 1)[-1] if name in _TITLES else name
            text = " ".join((key, supplement_title(row), row["creator"], row.get("original", "")))
            text = text.casefold()
            if not all(term in text for term in terms):
                continue
        yield name


def object_type(name):
    """Semantic type for discovery. A shared name doesn't establish physical compatibility."""
    kind = _BY_ID.get(name)
    if kind is None and isinstance(name, str) and name.startswith("robocasa_"):
        # Resolve through the installed index. A family rule or an exception
        # alone cannot make a local-only model appear on another machine.
        from .imported import rows

        row = rows().get(name)
        if row and row.get("local"):
            return _LOCAL_TYPES["overrides"].get(name) or _LOCAL_TYPES["families"].get(
                row["family"]
            )
    return kind


def models_for(object_type, *, catalog=False):
    """Return native IDs for this type. Use catalog=True to see search-only candidates.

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
