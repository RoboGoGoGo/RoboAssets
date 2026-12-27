"""Stage native models, Studio packets and joint positions for independent review."""

import base64
import gzip
import json
import sys
import zlib
from importlib import import_module
from pathlib import Path

import numpy as np

from roboassets import ggg
from roboassets.exchange import _glb
from roboassets.inspection import clearance_findings

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build/kitchen"


def stage(names):
    BUILD.mkdir(exist_ok=True, parents=True)
    for stem in names:
        drawing = import_module("roboassets.equipment." + stem)
        model = drawing.build()
        issues = clearance_findings(model)
        if issues:
            raise ValueError(f"{stem}: {issues[:4]}")
        native = ggg.dumps(model, inline=True)
        if ggg.loads(native) != model:
            raise ValueError(model.name)
        glb = _glb(model)
        joints = [
            {
                "name": j.name,
                "axis": j.axis,
                "pivot": j.pivot,
                "travel": j.travel,
                "members": [p.name for p in model.parts if p.visible and p.link == j.name],
            }
            for j in model.joints
        ]
        packet = {
            "name": model.name,
            "file": base64.b64encode(zlib.compress(glb)).decode(),
            "native": base64.b64encode(native).decode(),
            "joints": joints,
        }
        (BUILD / (stem + ".json")).write_text(json.dumps(packet) + "\n")
        (BUILD / (stem + ".glb")).write_bytes(glb)
        other = drawing.review.comparison
        source = ROOT / "studio/public/catalog"

        version = json.loads(gzip.decompress((source / "index.gz").read_bytes()))["version"]
        ref = json.loads((source / version / (other + ".json")).read_bytes())
        (BUILD / (stem + "-ref.glb")).write_bytes(zlib.decompress(base64.b64decode(ref["file"])))
        print(model.name, np.ptp(model.bounds, axis=0))


if __name__ == "__main__":
    stage(sys.argv[1:])
