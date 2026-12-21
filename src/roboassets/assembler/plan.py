"""Read plans, expand repeated instances and resolve catalog selections."""

import json
import re
from pathlib import Path

import numpy as np

from ..library import load, search
from ..model import _vec

_RELATIONS = {"on", "against", "around", "beside", "facing"}
_PLACEMENT = _RELATIONS | {"xy", "center", "gap", "side", "offset", "yaw", "rotation", "surface"}
_FIELDS = _PLACEMENT | {
    "id",
    "asset",
    "type",
    "panel",
    "color",
    "colors",
    "size",
    "glow",
    "grain",
    "decor",
    "attached_to",
    "cutaway",
    "mass",
    "friction",
    "include",
    "exclude",
    "collider",
    "placement",
    "repeat",
    "count",
    "overhang_m",
}


def check_keys(data, allowed, label):
    if not isinstance(data, dict):
        raise ValueError(f"Expected a mapping for {label}")
    if extra := data.keys() - allowed:
        raise ValueError(f"Unknown {label} fields: {sorted(extra, key=str)}")


def rgb(color):
    if not isinstance(color, str) or not re.fullmatch("[0-9a-fA-F]{6}", color):
        raise ValueError(f"Expected six hexadecimal digits for color, got {color!r}")
    return tuple(bytes.fromhex(color))


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate plan key {key!r}")
        result[key] = value
    return result


def read(source):
    if isinstance(source, dict):
        return source
    path = Path(source)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError as exc:
            raise ImportError("Install roboassets[yaml] for YAML plans") from exc

        # YAML 1.1 treats the key 'on' as true. Restrict booleans to true / false.
        class Loader(yaml.SafeLoader):
            def construct_mapping(self, node, deep=False):
                return _unique(self.construct_pairs(node, deep=deep))

        Loader.yaml_implicit_resolvers = {
            k: [(tag, pattern) for tag, pattern in rules if tag != "tag:yaml.org,2002:bool"]
            for k, rules in yaml.SafeLoader.yaml_implicit_resolvers.items()
        }
        Loader.add_implicit_resolver(
            "tag:yaml.org,2002:bool", re.compile("^(true|false)$", re.I), list("tTfF")
        )
        return yaml.load(text, Loader=Loader)
    return json.loads(text, object_pairs_hook=_unique)


def shell(room):
    check_keys(room, {"dimensions", "floor", "floor_color", "walls"}, "room")
    w, d, h = _vec(room["dimensions"])
    if min(w, d, h) <= 0:
        raise ValueError("Room dimensions must be positive")
    yield {
        "id": "floor",
        "panel": room.get("floor", "oak"),
        "size": [w, d, 0.08],
        "center": [0, 0, -0.04],
        "color": room.get("floor_color", "b79471"),
    }
    walls = room.get("walls", {"back": "efebe1", "left": "efebe1", "right": "efebe1"})
    check_keys(walls, {"back", "front", "left", "right"}, "walls")
    for side, color in walls.items():
        lateral = side in ("left", "right")
        sign = 1 if side in ("right", "back") else -1
        yield {
            "id": side + "_wall",
            "panel": "paint",
            "color": color,
            "size": [0.1, d, h] if lateral else [w, 0.1, h],
            "center": [sign * (w + 0.1) / 2, 0, h / 2]
            if lateral
            else [0, sign * (d + 0.1) / 2, h / 2],
        }


def expand(row):
    """Expand groups to stable IDs before resolving any references."""
    name = row["id"]
    check_keys(row, _FIELDS, name)
    placement = row.pop("placement", {})
    check_keys(placement, _PLACEMENT, f"{name} placement")
    if placement.keys() & row.keys():
        raise ValueError(f"{name}: conflicting placement fields")
    row.update(placement)
    if "count" not in row and "repeat" not in row:
        yield row
        return
    if ("count" in row) != ("around" in row) or ("repeat" in row and "around" in row):
        raise ValueError(f"{name}: count requires around, use repeat for a row")
    repeat = row.pop("repeat", {})
    check_keys(repeat, {"count", "delta", "palette"}, "repeat")
    count = row.pop("count", repeat.get("count"))
    if type(count) is not int or not 1 <= count <= 500:
        raise ValueError(f"{name}: invalid repeated count")
    key = "center" if "center" in row else "xy"
    if repeat:
        if key not in row or np.shape(repeat.get("delta")) != np.shape(row[key]):
            raise ValueError(f"{name}: invalid repeated placement")
        delta = np.array(_vec(repeat["delta"], len(row[key])))
    for i in range(count):
        item = dict(row, id=f"{name}_{i + 1:02}")
        if repeat:
            item[key] = (row[key] + i * delta).tolist()
            if palette := repeat.get("palette"):
                item["color"] = palette[i % len(palette)]
        else:
            item["_seat"] = (i, count)
        yield item


def rows(plan):
    check_keys(plan, {"schema", "title", "source", "room", "lights", "camera", "objects"}, "plan")
    if plan.get("schema", "roboassets/assembly/1") not in (
        "roboassets/assembly/1",
        "robovision/assembly/1",
    ):
        raise ValueError("Unknown assembly schema")
    objects = plan.get("objects")
    if isinstance(objects, dict):
        if any(not isinstance(value, dict) or "id" in value for value in objects.values()):
            raise ValueError("Use object IDs as mapping keys only")
        objects = [dict(value, id=name) for name, value in objects.items()]
    if not isinstance(objects, list) or not objects:
        raise ValueError("Empty room or invalid objects")
    result = {}
    if "room" in plan:
        result.update((s["id"], s) for s in shell(plan["room"]))
    for raw in objects:
        if not isinstance(raw, dict) or "id" not in raw:
            raise ValueError("Every object needs an id")
        for row in expand(dict(raw)):
            name = row["id"]
            if (
                not isinstance(name, str)
                or not re.fullmatch("[A-Za-z][A-Za-z0-9_]*", name)
                or name in result
                or name == "world"
            ):
                raise ValueError(f"Invalid or duplicate object id {name}")
            if sum(k in row for k in ("panel", "asset", "type")) != 1:
                raise ValueError(f"{name}: specify one asset, type or panel")
            if "type" in row:
                row["asset"] = match(row.pop("type"), row.get("size"))
            if "panel" in row and not {"color", "size"} <= row.keys():
                raise ValueError(f"{name}: panel needs size and color")
            if "overhang_m" in row and (
                "on" not in row or not 0 <= float(row["overhang_m"]) < np.inf
            ):
                raise ValueError(f"{name}: expected a nonnegative allowance on a support")
            if row.get("collider", "parts") not in ("parts", "bounds"):
                raise ValueError(f"{name}: expected parts or bounds collider")
            if "color" in row:
                rgb(row["color"])
            for key in ("decor", "cutaway"):
                if key in row and type(row[key]) is not bool:
                    raise ValueError(f"{name}: {key} must be boolean")
            mass, friction = float(row.get("mass", 0)), float(row.get("friction", 0.55))
            if not (0 <= mass < np.inf and 0 <= friction < np.inf) or (mass and row.get("decor")):
                raise ValueError(f"{name}: invalid mass or friction")
            result[name] = row
    for name, row in result.items():
        if "attached_to" not in row:
            continue
        parent = row["attached_to"]
        if not isinstance(parent, str) or parent not in result or "attached_to" in result[parent]:
            raise ValueError(f"{name}: attach directly to an existing root object")
        if float(row.get("mass", 0)):
            raise ValueError(f"{name}: include the attached mass in {parent}")
    return result


def match(query, size=None):
    """Prefer exact IDs. Rank whole-word catalog hits by dimensions, then specificity."""
    words = query.lower().replace("_", " ").split()
    if not words:
        raise ValueError("Expected a nonempty catalog search")
    aliases = {
        "rectangular table": "dining_table",
        "dining chair": "spindle_chair",
        "bookshelf": "library_bookcase",
    }
    if " ".join(words) in aliases:
        return aliases[" ".join(words)]
    exact = "_".join(words)
    hits = [
        entry.name
        for entry in search(" ".join(words))
        if entry.name.split("_")[-1] == words[-1] and set(words) <= set(entry.name.split("_"))
    ]
    if not hits:
        raise ValueError(f"No catalog match for {query!r}. Specify an asset ID.")
    if exact in hits:
        return exact
    target = np.array(_vec(size)) if size is not None else None
    if target is not None and min(target) <= 0:
        raise ValueError("Expected positive dimensions")

    def rank(name):
        error = 0
        if target is not None:
            error = np.linalg.norm(np.log(np.ptp(load(name).bounds, axis=0) / target))
        return error, name.count("_"), name

    return min(hits, key=rank)
