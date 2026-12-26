"""Stage articulated models for npm run previews -- --workbench."""

import argparse
import json
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from export_browser import joint

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.workbench import DESIGNS, ORIGINALS, volumes

ROOT = Path(__file__).resolve().parents[1]


def build(draft=None, volume=None):
    if draft is not None and draft not in DESIGNS:
        raise ValueError(f"Unknown Workbench design {draft!r}")
    dest = ROOT / "studio/generated" / ("workbench-draft.zip" if draft else "workbench.zip")
    dest.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as folder:
        staged = Path(folder) / dest.name
        count = _write(staged, draft, volume)
        staged.replace(dest)
    print(f"Staged {count} individual designs in {dest}")


def _write(dest, draft=None, volume=None):
    packs = volumes()
    if draft:
        selected = [d for d in ORIGINALS if d.name == draft]
    else:
        volume = volume or next(reversed(packs))
        selected = packs[volume]
    names = {d.name for d in selected}
    rows = []
    with ZipFile(dest, "w") as archive:

        def write(path, data):
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)

        for filename in ("LICENSE", "LICENSE-CONTENT"):
            write(filename, (ROOT / filename).read_bytes())
        for entry in ra.search():
            if entry.name not in names:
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
            json.dumps(
                {
                    "version": version("roboassets"),
                    "units": "mm",
                    "models": rows,
                    **({"volume": volume} if volume and volume != "workbench" else {}),
                },
                indent=2,
            ),
        )
        write(
            "README.txt",
            "\n".join(
                [
                    "RoboAssets workbench by RoboGoGoGo and contributors. CC BY 4.0.",
                    "https://github.com/RoboGoGoGo/RoboAssets",
                    "Original designs. GGG uses metres Z up, GLB metres Y up. Joint axes and pivots use native coordinates.",
                    *(d.notes for d in selected),
                    "",
                ]
            ),
        )
    return len(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument(
        "--volume",
        choices=volumes(),
        help="Rebuild an earlier archive. The newest volume is the default.",
    )
    mode.add_argument("--draft", metavar="ID", help="Stage one design separately for inspection")
    args = cli.parse_args()
    build(args.draft, args.volume)
