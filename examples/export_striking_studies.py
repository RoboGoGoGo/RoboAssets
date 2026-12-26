"""Stage or package the active striking tool for Studio and offline use."""

import argparse
import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.stock.striking import BUILDERS, GRIP_MATERIALS

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "studio/public/reviews"
WORK = ROOT / "build/geometry"
NOTICE = """RoboAssets striking tools | rigid tool | CC BY 4.0
RoboGoGoGo RoboAssets contributors
https://github.com/RoboGoGoGo/RoboAssets

One adjustable striking tool with ten head options and five stock lengths. GLBs contain the finished surfaces.
Read an inline GGG with roboassets.ggg.loads. Use grasp_left and grasp_right
for the handle and strike_front and strike_back for the two working faces.
Rigid contact uses a union of boxes. Mass and friction are estimates. Faces
are fixed. No elastic rebound model, moving shot or deformable hide is included.
The carving mallet has a circular head and a revised transverse envelope.
"""


def models():
    for entry in ra.search(family="mallets"):
        yield entry, ra.simulation_asset(entry.name)


def stage():
    WORK.mkdir(exist_ok=True, parents=True)
    for entry, model in models():
        original = entry.name
        (WORK / (original + ".glb")).write_bytes(_glb(model))


def pack():
    PUBLIC.mkdir(exist_ok=True, parents=True)
    output = PUBLIC / "striking-studies.zip"
    files = {
        "README.txt": NOTICE.encode(),
        "LICENSE-CONTENT": (ROOT / "LICENSE-CONTENT").read_bytes(),
    }
    rows = []
    for entry, model in models():
        original = entry.name
        stem = "mallets/" + model.name
        glb = (WORK / (original + ".glb")).read_bytes()
        packet = ra.ggg.dumps(model, inline=True)
        path = WORK / "renders" / (original + "-front.png")
        if glb != _glb(model) or ra.ggg.loads(packet) != model:
            raise ValueError(original)
        preview = io.BytesIO()
        with Image.open(path) as image:
            image.crop((0, 60, 480, 420)).convert("RGB").save(preview, format="WEBP", quality=90)
        files[stem + ".glb"] = glb
        files[stem + ".ggg"] = packet
        files["previews/" + model.name + ".webp"] = preview.getvalue()
        rows.append(
            {
                "name": model.name,
                "sourcePreset": original,
                "parameters": {
                    "head": original.rsplit("_", 1)[0],
                    "width_mm": int(original.rsplit("_", 1)[1][:-2]),
                    "grip_material": None,
                },
                "family": "mallets",
                "product": None,
                "motion": "free",
                "status": "active",
                "interactions": entry.interactions,
                "environment": entry.environment,
                "materials": entry.materials,
                "size": np.round(np.ptp(model.bounds, axis=0) * 1000, 2).tolist(),
                "estimatedGrams": round(1000 * model.parts[0].mass),
                "sites": {
                    k: np.round(v * 1000, 4).tolist()
                    for k, v in ra.Place("item", model).interaction_points().items()
                },
            }
        )
    index = {
        "version": "0.21.0",
        "design": "striking_tool",
        "parameters": {
            "head": list(BUILDERS),
            "width_mm": {"min": 200, "max": 360, "step": 1},
            "grip_material": [None, *GRIP_MATERIALS],
        },
        "units": "mm",
        "models": rows,
        "sha256": {name: sha256(data).hexdigest() for name, data in files.items()},
    }
    files["index.json"] = json.dumps(index, indent=2).encode()
    with ZipFile(output.with_suffix(".tmp"), "w") as archive:
        for name, data in files.items():
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    output.with_suffix(".tmp").replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pack", action="store_true", help="Bundle the staged models after rendering"
    )
    if parser.parse_args().pack:
        pack()
    else:
        stage()
