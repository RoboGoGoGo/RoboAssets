"""Build the Studio kitchen from the native layout and the current joint trees."""

import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import trimesh
from export_sets import _verify, add_instance

import roboassets as ra
from roboassets.exchange import _glb

ROOT = Path(__file__).resolve().parents[1]


def build():
    places = ra.home_kitchen()
    robot = ra.robots.load_robot("mobile_panda")
    scene = trimesh.Scene()
    fixtures = []
    for p in places:
        add_instance(scene, p, io.BytesIO(_glb(p.asset)))
        for j in p.asset.joints:
            fixtures.append(
                {
                    "instance": p.name,
                    "name": j.name,
                    "pivot": j.pivot,
                    "axis": j.axis,
                    "travel": j.travel,
                    "members": [b.name for b in p.asset.parts if b.visible and b.link == j.name],
                }
            )
    glb = scene.export(file_type="glb")
    _verify(glb, places)
    poses = [
        {"title": title, "center": p.center, "joints": q}
        for title, (p, q) in ra.mug_approach().items()
    ]
    patterns = {
        f"{p.name}.{b.name}": b.finish.pattern
        for p in places
        for b in p.asset.parts
        if b.visible and b.finish.pattern in ("oak", "oak_cross", "stone", "brushed")
    }
    data = io.BytesIO()
    ra.save_layout(data, "home_kitchen", places)
    with ZipFile(data, "a") as archive:
        for path, content in {
            "sets/home_kitchen.glb": glb,
            "robot/mobile_panda.urdf": robot.urdf(),
            "robot/mobile_panda.json": json.dumps(robot.description(), indent=2).encode(),
            "preview.json": json.dumps(
                {"poses": poses, "fixtures": fixtures, "patterns": patterns}
            ).encode(),
            "robot/panda.NOTICE.txt": (ROOT / "src/roboassets/data/panda.NOTICE.txt").read_bytes(),
            "LICENSE": (ROOT / "LICENSE").read_bytes(),
            "LICENSE-CONTENT": (ROOT / "LICENSE-CONTENT").read_bytes(),
            "LICENSING.md": (ROOT / "LICENSING.md").read_bytes(),
        }.items():
            archive.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED)
    dest = ROOT / "studio/public/home_kitchen.zip"
    dest.write_bytes(data.getvalue())
    print(f"{dest} ({len(places)} placements, {len(fixtures)} fixture joints)")


if __name__ == "__main__":
    build()
