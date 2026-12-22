"""Stage the retail supplement for Studio. Finish with npm run previews -- --retail."""

import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

import roboassets as ra
from roboassets.consumer import CONSUMER
from roboassets.exchange import _glb
from roboassets.kitchen_knives import KNIVES
from roboassets.molded import MOLDED
from roboassets.presets import RETAIL
from roboassets.produce import PRODUCE
from roboassets.textured_goods import GOODS as TEXTURED

ROOT = Path(__file__).resolve().parents[1]


def build():
    dest = ROOT / "studio/generated/retail.zip"
    dest.parent.mkdir(exist_ok=True)
    rows = []
    names = (
        RETAIL.keys()
        | MOLDED.keys()
        | CONSUMER
        | PRODUCE.keys()
        | TEXTURED.keys()
        | KNIVES.keys()
        | {"egg", "salad_tomato"}
    )
    with ZipFile(dest, "w") as archive:

        def write(path, data):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)

        for filename in ("LICENSE", "LICENSE-CONTENT"):
            write(filename, (ROOT / filename).read_bytes())
        for entry in ra.search():
            if entry.name not in names:
                continue
            if not entry.product:
                raise ValueError(f"Missing real product name and source for {entry.name}")
            model = ra.load(entry.name)
            native = ra.ggg.dumps(model, inline=True)
            if not model.movable or model.joints or ra.ggg.loads(native) != model:
                raise ValueError(entry.name)
            stem = f"{entry.family}/{entry.name}"
            write(stem + ".glb", _glb(model))
            write(stem + ".ggg", native)
            rows.append(
                dict(
                    **asdict(entry), size=np.round(np.ptp(model.bounds, axis=0) * 1000, 1).tolist()
                )
            )
        if names != {r["name"] for r in rows}:
            raise ValueError("Missing retail models")
        write(
            "index.json",
            json.dumps({"version": version("roboassets"), "units": "mm", "models": rows}, indent=2),
        )
        write(
            "README.txt",
            "RoboAssets retail supplement by RoboGoGoGo and contributors. CC BY 4.0.\nhttps://github.com/RoboGoGoGo/RoboAssets\nGLB uses Y up. GGG uses Z up. Both use metres. Index dimensions are in mm.\nindex.json includes a real product name and source for each approximate model.\nPackaging, markings, mass and dimensions may differ from the named product. All containers are rigid.\n",
        )
    print(f"Staged {len(rows)} products in {dest}")


if __name__ == "__main__":
    build()
