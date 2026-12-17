"""Build a portable directory of selected assets with a machine-readable loss report."""

import argparse
import json
from pathlib import Path

import roboassets as ra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--models", nargs="+", choices=ra.REFERENCES, default=ra.REFERENCES)
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=("ggg", "glb", "urdf", "xml", "sdf", "usda", "json"),
        default=("glb", "urdf", "xml", "sdf", "usda"),
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    index = {}
    for name in args.models:
        model = ra.reference(name)
        target = args.output / name
        target.mkdir()
        files = {}
        for ext in args.formats:
            path = target / (name + "." + ext)
            report = ra.export(model, path)
            if ra.import_asset(path) != model:
                raise ValueError(f"Cannot restore {path.name}")
            files[report.format] = {"file": path.name, "losses": report.losses}
        index[name] = {"files": files, "fidelity": model.fidelity, "actions": model.affordances()}
    doc = {
        "source": "https://github.com/RoboGoGoGo/RoboAssets",
        "attribution": "RoboGoGoGo RoboAssets contributors",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "models": index,
    }
    (args.output / "index.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
