"""Build the Studio kitchen configurator from the same unpainted Python layouts."""

import json
from dataclasses import asdict
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from roboassets.exchange import _glb
from roboassets.kitchen_design import _ROLES, FINISHES, SIZES, TEMPLATES, VARIATIONS, _layout

TARGET = Path(__file__).resolve().parents[1] / "studio/public/kitchens.zip"


def build(path):
    assets = {}
    models = {}
    plans = []
    gallery = []
    with ZipFile(path, "w") as archive:

        def write(key, data):
            archive.writestr(ZipInfo(key), data, compress_type=ZIP_DEFLATED)

        root = TARGET.parents[2]
        for name in ("LICENSE", "LICENSE-CONTENT"):
            write(name, (root / name).read_bytes())
        write("panda.NOTICE.txt", (root / "src/roboassets/data/panda.NOTICE.txt").read_bytes())
        for index, size in enumerate(SIZES):
            for template in TEMPLATES:
                places, aisle = _layout(template, index)
                shell = next(p.asset for p in places if p.name == "kitchen_shell")
                floor = next(b for b in shell.parts if b.name == "subfloor")
                gallery.append(
                    {
                        "template": template,
                        "size": size,
                        "width": round(floor.size[0] * 1000),
                        "depth": round(floor.size[1] * 1000),
                        "objects": " ".join(sorted({p.asset.name for p in places})),
                    }
                )
                rows = []
                for p in places:
                    a = p.asset
                    if a not in assets:
                        key = str(len(assets))
                        assets[a] = key
                        write(key + ".glb", _glb(a))
                        models[key] = {
                            "name": a.name,
                            "slots": {
                                b.name: _ROLES[b.finish] for b in a.parts if b.finish in _ROLES
                            },
                            "controls": [
                                {
                                    "name": j.name,
                                    "axis": j.axis,
                                    "pivot": j.pivot,
                                    "travel": j.travel,
                                    "nodes": [
                                        b.name for b in a.parts if b.visible and b.link == j.name
                                    ],
                                }
                                for j in a.joints
                                if a.name != "mobile_panda"
                            ],
                        }
                    rows.append(
                        {"name": p.name, "model": assets[a], "center": p.center, "yaw": p.yaw}
                    )
                plans.append({"template": template, "size": size, "aisle": aisle, "rows": rows})
        manifest = {
            "count": VARIATIONS,
            "models": models,
            "plans": plans,
            "finishes": {
                k: {n: asdict(f) for n, f in group.items()} for k, group in FINISHES.items()
            },
        }
        write("index.json", json.dumps(manifest, separators=(",", ":")))

    return gallery


if __name__ == "__main__":
    # The environment gallery can be searched before downloading the 3D bundle.
    index = TARGET.parents[1] / "data/kitchen-plans.json"
    index.write_text(json.dumps(build(TARGET), indent=2) + "\n")
