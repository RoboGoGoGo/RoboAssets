"""Export the visual library by family, with an inventory for asset browsers."""

import argparse
import csv
import io
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import trimesh

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.series import MODULES, RECIPES


def _convert(entry):
    model = ra.load(entry.name)
    data = _glb(model)
    scene = trimesh.load_scene(io.BytesIO(data), file_type="glb")
    if len(scene.graph.nodes_geometry) != sum(p.visible for p in model.parts) + len(model.markings):
        raise ValueError(f"Lost geometry in {entry.name}")
    if not np.isfinite(scene.bounds).all() or np.any(scene.extents <= 0):
        raise ValueError(f"Invalid bounds for {entry.name}")
    visible = [p for p in model.parts if p.visible]
    x, y, z = np.min([p.center - p.half for p in visible], axis=0)
    xmax, ymax, zmax = np.max([p.center + p.half for p in visible], axis=0)
    expected = [[x, z, -ymax], [xmax, zmax, -y]]
    np.testing.assert_allclose(scene.bounds, expected, atol=0.0001, err_msg=entry.name)
    return data


def build(output, family=None, workers=1, subset=None):
    entries = ra.search(family=family)
    if not entries:
        raise ValueError(f"Unknown family {family}")
    if subset is not None:
        sizes = RECIPES.aliases.keys() | MODULES.aliases.keys()
        entries = [e for e in entries if (e.name in sizes) == (subset == "sizes")]
        if not entries:
            raise ValueError(f"No {subset} entries for {family}")
    index = io.StringIO()
    rows = csv.writer(index)
    rows.writerow(("file", "name", "family", "motion", "environment", "interactions", "materials"))
    with ProcessPoolExecutor(max_workers=workers) as pool, ZipFile(output, "x") as archive:
        for entry, data in zip(entries, pool.map(_convert, entries, chunksize=12), strict=True):
            path = f"{entry.family}/{entry.name}.glb"
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
            rows.writerow(
                (
                    path,
                    entry.name,
                    entry.family,
                    entry.motion,
                    entry.environment,
                    " ".join(entry.interactions),
                    " ".join(entry.materials),
                )
            )
        archive.writestr(ZipInfo("index.csv"), index.getvalue(), compress_type=ZIP_DEFLATED)
        root = Path(__file__).resolve().parents[1]
        archive.writestr(ZipInfo("LICENSE-CONTENT"), (root / "LICENSE-CONTENT").read_bytes())
        notices = {"rg_mobile_duo": "mobile_dual_arm.NOTICE.txt", "panda_arm": "panda.NOTICE.txt"}
        included = {notices[e.name] for e in entries if e.name in notices}
        for notice in sorted(included):
            archive.writestr(ZipInfo(notice), (root / "src/roboassets/data" / notice).read_bytes())
        if included:
            archive.writestr(ZipInfo("LICENSE"), (root / "LICENSE").read_bytes())
        archive.writestr(
            ZipInfo("README.txt"),
            (
                "RoboGoGoGo RoboAssets contributors, CC BY 4.0\n"
                "https://github.com/RoboGoGoGo/RoboAssets\n"
                "GLB visuals in metres, Y up, at rest. Materials are approximations.\n"
                "Motion and interaction tags in index.csv describe the native models.\n"
                "Load the same name with roboassets.load for simulation and contact.\n"
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--family")
    parser.add_argument(
        "--subset",
        choices=("base", "sizes"),
        help="Export standalone and modular models (base) or adjustable product lines (sizes)",
    )
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    build(args.output, args.family, args.workers, args.subset)
