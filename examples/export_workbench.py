"""Stage articulated models for npm run previews -- --workbench."""

import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from export_browser import joint

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.workbench import DESIGNS

ROOT = Path(__file__).resolve().parents[1]


def build():
    dest = ROOT / "studio/generated/workbench.zip"
    dest.parent.mkdir(exist_ok=True)
    rows = []
    with ZipFile(dest, "w") as archive:

        def write(path, data):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)

        for filename in ("LICENSE", "LICENSE-CONTENT"):
            write(filename, (ROOT / filename).read_bytes())
        for entry in ra.search():
            if entry.name not in DESIGNS:
                continue
            model = ra.load(entry.name)
            native = ra.ggg.dumps(model, inline=True)
            if ra.ggg.loads(native) != model:
                raise ValueError(entry.name)
            stem = f"{entry.family}/{entry.name}"
            write(stem + ".glb", _glb(model))
            write(stem + ".ggg", native)
            rows.append(
                dict(
                    **asdict(entry),
                    size=np.round(np.ptp(model.bounds, axis=0) * 1000, 1).tolist(),
                    joints=[joint(model, j) for j in model.joints],
                )
            )
        write(
            "index.json",
            json.dumps({"version": version("roboassets"), "units": "mm", "models": rows}, indent=2),
        )
        write(
            "README.txt",
            "RoboAssets workbench by RoboGoGoGo and contributors. CC BY 4.0.\nhttps://github.com/RoboGoGoGo/RoboAssets\nOriginal designs. GGG uses metres Z up, GLB metres Y up. Joint axes and pivots use native coordinates.\nKestrel twin-paddle key. Press either spring-loaded paddle inward for a short or long signal. Studio shows a local pulse and history. Adjusters are fixed. No radio or audio transmission.\nOriole darkroom safelight. Slide the power switch, dim or brighten the filter and aim the head. Fixed fasteners. Emission is illustrative and does not model spectral response or scene exposure.\nTandem chess clock. Each player button starts the other clock. Pause and resume at center. Reset for five minutes per side. Local timing only. Rear slots and trim are fixed.\nCairn split-lid tool chest. Open either lid independently for three front bins and a long rear bay. Fixed bridge, case and dividers.\nFerry queue dispenser. Pull out a ticket, take it and advance the counter. The feed strip resets for the next visitor. Fixed internal roll and cutter. No paper tearing simulation.\n",
        )
    print(f"Staged {len(rows)} individual designs in {dest}")


if __name__ == "__main__":
    build()
