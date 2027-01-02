"""GGG/1 binary definitions and lazy packs. All integers and floats are little-endian."""

import json
import re
import struct
import zlib
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256

from ._ggg_pack import Catalog, build_catalog, pack
from .library import load
from .model import Asset
from .powered import POWERED
from .reference import reference, reference_id
from .softgoods import SOFT
from .variants import create, customize

__all__ = ["Catalog", "build_catalog", "pack", "recipe", "loads", "dumps", "to_text", "save_layout"]

_MAGIC = b"GGG\x01"
_SCHEMA = "ggg/1"
_KINDS = {b"D": "design", b"R": "reference", b"I": "inline"}
_COMMON = {"scale", "color", "finish", "fidelity"}
_OPTIONS = {
    "reference": _COMMON | {"language", "texts"},
    "design": _COMMON
    | {
        "part",
        "width_mm",
        "width",
        "depth",
        "height",
        "drawers",
        "shelves",
        "hinge",
        "pull_height",
    },
}
_LIMIT = 16 << 20


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate GGG key {key!r}")
        result[key] = value
    return result


def _parse(text):
    obj = json.loads(text, object_pairs_hook=_unique)
    _json(obj)  # Reject nonfinite floats, including overflowing JSON exponents.
    return obj


def _digest(asset):
    # Some physical parameters are looked up by name at simulation time.
    data = None
    if asset.behavior == "powered" and asset.drive is None:
        data = POWERED[asset.name]
    elif asset.behavior in ("sheet", "foam"):
        data = SOFT.get(asset.name)
    return sha256(asset.dumps().encode() + b"\n" + _json(data)).digest()


def _check(kind, name, params):
    if (
        not isinstance(name, str)
        or not name
        or not isinstance(params, dict)
        or params.keys() - _OPTIONS[kind]
    ):
        raise ValueError("Invalid GGG source or parameters")
    for key, value in params.items():
        if key in {"scale", "width", "depth", "height", "pull_height"}:
            valid = type(value) in (float, int) and 0 < value < float("inf")
        elif key in {"drawers", "shelves", "width_mm"}:
            valid = type(value) is int and 0 <= value <= 0xFFFFFFFF
        elif key == "texts":
            valid = isinstance(value, dict) and all(isinstance(v, str) for v in value.values())
        elif key == "color":
            valid = (
                isinstance(value, str)
                and len(value) == 7
                and value.startswith("#")
                and len(bytes.fromhex(value[1:])) == 3
            ) or (
                isinstance(value, (list, tuple))
                and len(value) == 3
                and all(type(v) in (int, float) and 0 <= v <= 255 for v in value)
            )
        elif key == "hinge":
            valid = value in ("left", "right")
        elif key == "fidelity":
            valid = value in ("L0", "L1", "L2", "L3")
        else:
            valid = isinstance(value, str)
        if not valid:
            raise ValueError(f"Invalid GGG parameter {key!r}")


def _generate(kind, name, params):
    _check(kind, name, params)
    return (reference if kind == "reference" else create)(name, **params)


def _tags(values):
    if (
        not isinstance(values, (tuple, list))
        or len(values) > 32
        or not all(
            isinstance(t, str) and re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", t) for t in values
        )
    ):
        raise ValueError("Expected short lowercase semantic tags")
    return sorted(set(values))


def _resolve(doc):
    if not isinstance(doc, dict) or doc.get("schema") != _SCHEMA:
        raise ValueError("Expected a ggg/1 document")
    sources = doc.keys() & set(_KINDS.values())
    if len(sources) != 1 or doc.keys() - sources - {"schema", "params", "sha256", "tags"}:
        raise ValueError("Expected exactly one GGG source and no unknown keys")
    _tags(doc.get("tags", ()))
    kind = sources.pop()
    if kind == "inline":
        if (
            "params" in doc
            or not isinstance(doc[kind], dict)
            or set(doc[kind]) != {"schema", "asset"}
        ):
            raise ValueError("Expected an inline native model without parameters")
        model = Asset.loads(_json(doc[kind]))
    else:
        model = _generate(kind, doc[kind], doc.get("params", {}))
    if "sha256" in doc and doc["sha256"] != _digest(model).hex():
        from .collection import tool_contact

        if kind != "inline" and model.name in tool_contact.TOOLS:
            params = doc.get("params", {})
            old = tool_contact.recorded_asset(model.name, reference=kind == "reference")
            old = customize(
                replace(old, compound=model.compound),
                **{k: params[k] for k in ("scale", "color", "finish", "part") if k in params},
            )
            if doc["sha256"] == _digest(old).hex():
                return old
        if kind == "design" and model.name in ("oven", "sink"):
            from .appliances import _old_oven, _old_sink

            frame = _old_oven() if model.name == "oven" else _old_sink()
            params = doc.get("params", {})
            old = customize(
                replace(frame, behavior=model.behavior),
                **{k: params[k] for k in ("scale", "color", "finish", "part") if k in params},
            )
            if doc["sha256"] == _digest(old).hex():
                return old
        if kind != "inline" and model.name in ("espresso_machine", "slot_toaster"):
            from .powered import _frame

            if model.name == "espresso_machine":
                from .powered import build

                old = build(model.name, fixed_tank=True)
                old = replace(
                    old,
                    behavior=model.behavior,
                    drive=model.drive,
                    markings=model.markings,
                    sites=tuple(
                        s
                        for s in model.sites
                        if s.name not in {"water_tank", "left_outlet", "right_outlet"}
                    ),
                )
                old = customize(
                    old,
                    **{
                        k: v
                        for k, v in doc.get("params", {}).items()
                        if k in ("scale", "color", "finish", "part")
                    },
                )
                if doc["sha256"] == _digest(old).hex():
                    return old

            # A pinned record may predate the filter lock, wand and toast dial.
            old = _frame(model.name)
            original = {j.name for j in old.joints}
            old = replace(
                old,
                behavior=model.behavior,
                markings=model.markings,
                sites=tuple(
                    site for site in model.sites if site.name in original or site.name == "display"
                ),
            )
            params = doc.get("params", {})
            old = customize(
                old, **{k: params[k] for k in ("scale", "color", "finish", "part") if k in params}
            )
            if doc["sha256"] == _digest(old).hex():
                return old
        if kind != "inline" and model.name in ("microwave", "dishwasher"):
            # Preserve pinned recipes from before physical keys and rack slides.
            from .appliances import _old_dishwasher, _old_microwave
            from .reference import _buttons

            old = _old_microwave() if model.name == "microwave" else _old_dishwasher()
            if kind == "reference" and model.name == "microwave":
                parts = {p.name for p in old.parts}
                old = replace(
                    _buttons(old, False),
                    sites=tuple(s for s in model.sites if s.part in parts),
                    markings=tuple(m for m in model.markings if m.part in parts),
                )
            params = doc.get("params", {})
            old = customize(
                old,
                **{
                    key: params[key]
                    for key in ("scale", "color", "finish", "part")
                    if key in params
                },
            )
            old = replace(old, behavior=model.behavior)
            if doc["sha256"] == _digest(old).hex():
                return old
        # A pinned pre-v7 recipe describes the assembly without instruments.
        if kind != "inline" and model.sensors:
            legacy = replace(model, sensors=())
            if doc["sha256"] == _digest(legacy).hex():
                return legacy
        raise ValueError("GGG model checksum mismatch. Check the catalog and parameters.")
    return model


def _frame(body):
    content = _MAGIC + body
    return content + struct.pack("<I", zlib.crc32(content))


def _body(data):
    if len(data) < 10 or not data.startswith(_MAGIC) or data[4:5] not in _KINDS:
        raise ValueError("Expected a GGG/1 object")
    if zlib.crc32(data[:-4]) != int.from_bytes(data[-4:], "little"):
        raise ValueError("GGG binary checksum mismatch")
    return data[4:-4]


def _inflate(data, limit):
    stream = zlib.decompressobj()
    try:
        raw = stream.decompress(data, limit + 1)
    except zlib.error as e:
        raise ValueError("Invalid compressed GGG data") from e
    if len(raw) > limit or not stream.eof or stream.unused_data:
        raise ValueError("Oversized or incomplete GGG payload")
    return raw


def _encode(tag, name, options, digest):
    raw = name.encode()
    if not 0 < len(raw) <= 65535:
        raise ValueError("Invalid GGG source length")
    params = options.copy()
    flags = int(bool(digest))
    fields = bytearray()
    if "fidelity" in params:
        flags |= 2
        fields.append(int(params.pop("fidelity")[1]))
    if "scale" in params:
        flags |= 4
        fields.extend(struct.pack("<d", params.pop("scale")))
    if "width_mm" in params:
        flags |= 8
        fields.extend(struct.pack("<I", params.pop("width_mm")))
    color = params.get("color")
    if isinstance(color, str):
        flags |= 16
        fields.extend(bytes.fromhex(params.pop("color")[1:]))
    if params:
        flags |= 32
        fields.extend(_json(params))
    return _frame(tag + struct.pack("<BH", flags, len(raw)) + raw + fields + digest)


def _unpack(body):
    kind = _KINDS[body[:1]]
    flags = body[1]
    doc = {"schema": _SCHEMA}
    if flags & 1:
        if len(body) < 35:
            raise ValueError("Missing GGG digest")
        doc["sha256"] = body[-32:].hex()
        body = body[:-32]
    if kind == "inline":
        if flags != 1:
            raise ValueError("Invalid inline GGG flags")
        doc[kind] = _parse(_inflate(body[2:], _LIMIT))
        return doc
    if flags & ~63:
        raise ValueError("Unsupported GGG flags")
    offset = 4 + struct.unpack_from("<H", body, 2)[0]
    doc[kind] = body[4:offset].decode()
    params = {}
    if flags & 2:
        params["fidelity"] = f"L{body[offset]}"
        offset += 1
    if flags & 4:
        params["scale"] = struct.unpack_from("<d", body, offset)[0]
        offset += 8
    if flags & 8:
        params["width_mm"] = struct.unpack_from("<I", body, offset)[0]
        offset += 4
    if flags & 16:
        params["color"] = "#" + body[offset : offset + 3].hex()
        offset += 3
    if flags & 32:
        extra = _parse(body[offset:])
        if not isinstance(extra, dict) or extra.keys() & params.keys():
            raise ValueError("Invalid GGG extension parameters")
        if "tags" in extra:
            doc["tags"] = _tags(extra.pop("tags"))
        params.update(extra)
    elif offset != len(body):
        raise ValueError("Unexpected GGG record length")
    if params:
        doc["params"] = params
    return doc


def _document(data):
    try:
        if isinstance(data, bytes) and data.startswith(b"GGG"):
            return _unpack(_body(data))
        return _parse(data.decode() if isinstance(data, bytes) else data)
    except (IndexError, struct.error, RecursionError) as e:
        raise ValueError("Malformed GGG record") from e


def _decode(data):
    try:
        return _resolve(_document(data))
    except (
        KeyError,
        IndexError,
        AttributeError,
        TypeError,
        ArithmeticError,
        RecursionError,
    ) as exc:
        raise ValueError(f"Invalid GGG object: {exc}") from exc


_cached = lru_cache(maxsize=128)(_decode)


def loads(data):
    """Resolve binary GGG or editable JSON once. Reuse small records by content."""
    if not isinstance(data, (bytes, str)):
        raise TypeError("Expected GGG bytes or text")
    return _cached(data) if len(data) <= 4096 else _decode(data)


def to_text(data):
    """Inspect a record as editable JSON without creating geometry."""
    return _json(_document(data)).decode()


def recipe(*, reference=None, design=None, pin=True, tags=(), **params):
    """Create a binary recipe. pin=False defers catalog lookup and construction."""
    if (reference is None) == (design is None):
        raise ValueError("Choose either a reference or a design")
    tag, name = (b"R", reference) if reference is not None else (b"D", design)
    kind = _KINDS[tag]
    if pin:
        try:
            digest = _digest(_generate(kind, name, params))
        except KeyError as e:
            raise ValueError(f"Unknown GGG {kind} {name!r}") from e
    else:
        _check(kind, name, params)
        digest = b""
    if tags != ():
        params["tags"] = _tags(tags)
    return _encode(tag, name, params, digest)


def dumps(model, *, inline=False):
    """Store stock objects by ID and bespoke assets as compressed native models."""
    if not isinstance(model, Asset):
        raise TypeError("Expected an Asset")
    digest = _digest(model)
    # Optional local imports must remain readable without the source installation.
    if not inline and not model.sensors and not model.name.startswith("robocasa_"):
        key = reference_id(model.name)
        if (
            key is not None
            and (model.sites or model.markings)
            and _digest(reference(key)) == digest
        ):
            return _encode(b"R", key, {}, digest)
        try:
            stock = load(model.name)
        except KeyError:
            stock = None
        if stock is model or (stock is not None and _digest(stock) == digest):
            return _encode(b"D", model.name, {}, digest)
        # Preserve compact pins for the exact historical tool recipe. Custom
        # variants still need their own inline definition.
        if stock is not None:
            from .collection import tool_contact

            if (
                model.name in tool_contact.TOOLS
                and _digest(tool_contact.recorded_asset(model.name)) == digest
            ):
                return _encode(b"D", model.name, {}, digest)
    raw = model.dumps().encode()
    if len(raw) > _LIMIT:
        raise ValueError("Inline GGG asset exceeds 16 MiB")
    return _frame(b"I\x01" + zlib.compress(raw) + digest)


def save_layout(path, name, places):
    """Write a native RoboScenario layout with one inline definition per distinct model.

    A placement owns its transform and instance name. Multiple instances may use
    the same catalog ID with different physical parameters. No live state is saved.
    """
    from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

    from .dynamics import bind_dynamics
    from .imported import layout_credits
    from .scene import Place
    from .scene import _unique as unique_placements

    if not isinstance(name, str) or not name.isidentifier():
        raise ValueError("Expected a layout identifier")
    rows, definitions = [], {}
    places = tuple(places)
    if not all(isinstance(p, Place) for p in places):
        raise ValueError("Expected RoboAssets placements")
    for place in unique_placements(places):
        model = bind_dynamics(place.asset)
        if model.fidelity == "L3":
            raise ValueError("This layout requires rigid or functional assets, not L3 solvers")
        record = dumps(model, inline=True)
        if len(record) > _LIMIT:
            raise ValueError("Layout object exceeds 16 MiB")
        digest = sha256(record).hexdigest()
        definitions.setdefault(model.name, {})[digest] = record
        rows.append(
            {
                "name": place.name,
                "asset": model.name,
                "center": place.center,
                "yaw": place.yaw,
                "sha256": digest,
            }
        )
    layout = {"units": "metres, radians", "coordinates": "Z up", "sets": {name: rows}}
    origins, sources = layout_credits(definitions)
    if origins:
        layout["origins"] = origins
    index = _json(layout)
    if len(index) > 8 << 20:
        raise ValueError("Layout index exceeds 8 MiB")
    with ZipFile(path, "x") as archive:
        archive.writestr(ZipInfo("index.json"), index, compress_type=ZIP_DEFLATED)
        if sources:
            archive.writestr(
                ZipInfo("object-sources.json"), _json(sources), compress_type=ZIP_DEFLATED
            )
        for key, variants in definitions.items():
            for digest, record in variants.items():
                # Preserve the original path for unambiguous catalog IDs.
                stem = key if len(variants) == 1 else f"{key}/{digest}"
                archive.writestr(ZipInfo(f"objects/{stem}.ggg"), record)
