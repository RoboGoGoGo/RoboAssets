"""Build the downloadable everyday collection with the exchange extra installed."""

import argparse
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import trimesh

import roboassets as ra
from roboassets.kitchens import KITCHENS, cabinet_options

ROOT = Path(__file__).resolve().parents[1]
# RoboAssets is Z-up and glTF is Y-up. Individual GLBs already use glTF axes.
Y_UP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]])


def _verify(data, places):
    scene = trimesh.load_scene(io.BytesIO(data), file_type="glb")
    for p in places:
        if p.name not in scene.graph.nodes:
            raise ValueError(f"Missing object {p.name}")
    bounds = np.stack([p.bounds for p in places])
    low, high = bounds[:, 0].min(0), bounds[:, 1].max(0)
    expected = [[low[0], low[2], -high[1]], [high[0], high[2], -low[1]]]
    np.testing.assert_allclose(scene.bounds, expected, atol=1e-6)


def add_instance(scene, p, source):
    item = trimesh.load_scene(source, file_type="glb")
    scene.graph.update(frame_to=p.name, matrix=Y_UP @ p.root @ Y_UP.T)
    for node in item.graph.nodes_geometry:
        transform, mesh = item.graph[node]
        label = f"{p.name}.{node}"
        scene.add_geometry(
            item.geometry[mesh],
            geom_name=label,
            node_name=label,
            parent_node_name=p.name,
            transform=transform,
        )


def build(output, *, environments=False):
    layouts = ra.ENVIRONMENTS if environments else ra.SETS
    place = ra.place_environment if environments else ra.place_set
    content = {
        "LICENSE-CONTENT": (ROOT / "LICENSE-CONTENT").read_bytes(),
        "preview.jpg": (
            ROOT / "docs" / ("environments.jpg" if environments else "everyday.jpg")
        ).read_bytes(),
        "displays.jpg": (ROOT / "docs/displays.jpg").read_bytes(),
    }
    index = {
        "attribution": "RoboGoGoGo RoboAssets contributors",
        "source": "https://github.com/RoboGoGoGo/RoboAssets",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "units": "metres, radians",
        "coordinates": "Z up for placements and GGG. GLB files use glTF Y up.",
        "notes": "GLBs contain visuals only. Use the inline GGG models for L1 physics and interaction points. Mass and friction are estimates.",
        "sets": {},
    }
    if environments:
        index["environments"] = {key: ra.environment_info(key) for key in layouts}
        content["LICENSE"] = (ROOT / "LICENSE").read_bytes()
        for notice in ("mobile_dual_arm.NOTICE.txt", "panda.NOTICE.txt"):
            content[notice] = (ROOT / "src/roboassets/data" / notice).read_bytes()
    with TemporaryDirectory() as temp:
        for key in layouts:
            # Reproduce the original public downloads. New simulation layouts
            # use ra.save_layout and keep distinct variants of each catalog ID.
            places = place(key, simulation=False, robot="preset") if environments else place(key)
            scene = trimesh.Scene()
            records = []
            for p in places:
                native = ra.ggg.dumps(p.asset, inline=True)
                if ra.ggg.loads(native) != p.asset:
                    raise ValueError(f"Cannot restore {p.name}")
                # The catalog ID is shared. Keep each installed configuration
                # independently loadable without registering duplicate designs.
                options = {}
                stem = p.asset.name
                if key in KITCHENS and stem == "cabinet":
                    options = cabinet_options(key, p.name)
                    stem = f"cabinet_{options['hinge']}_{round(1000 * options['pull_height'])}mm"
                if content.setdefault(f"objects/{stem}.ggg", native) != native:
                    raise ValueError(f"Multiple definitions of {stem}, use ra.save_layout")
                mesh = f"objects/{stem}.glb"
                if mesh not in content:
                    path = Path(temp) / f"{stem}.glb"
                    ra.export(p.asset, path)
                    content[mesh] = path.read_bytes()
                records.append(
                    {
                        "name": p.name,
                        **({"asset": p.asset.name} if environments else {}),
                        **({"object": stem, "options": options} if options else {}),
                        "center": p.center,
                        "yaw": p.yaw,
                        "actions": p.asset.affordances(),
                    }
                )
                add_instance(scene, p, io.BytesIO(content[mesh]))
            data = scene.export(file_type="glb")
            _verify(data, places)
            content[f"sets/{key}.glb"] = data
            index["sets"][key] = records
    content["index.json"] = json.dumps(index, indent=2).encode()
    with ZipFile(output, "x") as archive:
        for name, data in sorted(content.items()):
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--environments", action="store_true")
    args = parser.parse_args()
    build(args.output, environments=args.environments)
