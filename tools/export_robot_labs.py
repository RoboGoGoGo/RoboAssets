"""Refresh the three catalog robots and their portable surface meshes."""

import json
from pathlib import Path

from roboassets.robot_labs import ROBOTS, build, push_equipment

root = Path(__file__).resolve().parents[1] / "src/roboassets/data"
path = root / "instruments.json"
library = json.loads(path.read_bytes())
for key in ROBOTS:
    library["models"][key] = build(key, library["meshes"])
used = {p["mesh"] for m in library["models"].values() for p in m.get("parts", []) if "mesh" in p}
library["meshes"] = {k: v for k, v in library["meshes"].items() if k in used}


def rows(section):
    return ",\n".join(
        json.dumps(k) + ": " + json.dumps(v, separators=(",", ":"))
        for k, v in library[section].items()
    )


path.write_text(
    '{\n"format":"roboassets.instruments/1",\n"models":{\n'
    + rows("models")
    + '\n},\n"meshes":{\n'
    + rows("meshes")
    + "\n}\n}\n"
)
(root / "push_equipment.json").write_text(json.dumps(push_equipment(), indent=2) + "\n")
