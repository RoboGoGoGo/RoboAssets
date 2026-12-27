"""Run all contact trials and optionally save a compact Studio playback bundle."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from roboassets.kitchen_tasks import TASKS, _fixture, _scene, trial
from roboassets.library import load


def export(path, results):
    from roboassets.exchange import _glb

    with ZipFile(path, "w") as archive:

        def write(name, data):
            if name not in archive.namelist():
                archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)

        for name in ("LICENSE", "LICENSE-CONTENT"):
            write(name, (Path(__file__).resolve().parents[1] / name).read_bytes())
        for k, row in results.items():
            task = TASKS[k]
            xml, joint, _, _, _, height = _scene(task)
            row.update(item=task.item, fixture=task.fixture, height=height)
            write(task.item + ".glb", _glb(load(task.item)))
            if joint:
                asset = _fixture(task.fixture)
                write(task.fixture + ".glb", _glb(asset))
                row.update(
                    axis=joint.axis,
                    pivot=joint.pivot,
                    nodes=[b.name for b in asset.parts if b.visible and b.link == joint.name],
                )
            row["boxes"] = [
                {
                    "name": g.get("name"),
                    "center": list(map(float, g.get("pos").split())),
                    "size": [2 * float(x) for x in g.get("size").split()],
                }
                for g in ET.fromstring(xml).iter("geom")
                if g.get("name")
                in ("landing", "plate", "tabletop", "pad_left", "pad_right", "sink1", "sink-1")
            ]
        write("tasks.json", json.dumps(results, separators=(",", ":")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    results = {k: trial(k) for k in TASKS}
    for key, r in results.items():
        print(
            key,
            "pass" if r["success"] else "fail",
            f"lift {1000 * r['lift']:.1f} mm, error {1000 * r['error']:.2f} mm",
        )
    if not all(r["success"] for r in results.values()):
        raise SystemExit(1)
    if args.export:
        export(args.export, results)


if __name__ == "__main__":
    main()
