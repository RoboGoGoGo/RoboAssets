"""Package the installed catalog for offline browsing, verifying every pinned record."""

import argparse
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import roboassets as ra


def build(output):
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as temp:
        folder = Path(temp) / "catalog"
        ra.ggg.build_catalog(folder)
        with ra.ggg.Catalog(folder) as catalog:
            expected = {f"core/design/{e.family}/{e.name}" for e in ra.search()}
            expected.update(f"core/reference/{key}" for key in ra.REFERENCES)
            if set(catalog.search()) != expected or len(catalog) != len(expected):
                raise ValueError("Incomplete catalog")
            for key in expected:
                name = key.rsplit("/", 1)[1]
                original = (
                    ra.reference(name) if key.startswith("core/reference/") else ra.load(name)
                )
                if catalog[key] != original:
                    raise ValueError(f"Unexpected model for {key}")
        with ZipFile(output, "x", compression=ZIP_DEFLATED) as bundle:
            for path in sorted(folder.rglob("*.ggg")):
                bundle.writestr(
                    ZipInfo(path.relative_to(temp).as_posix()),
                    path.read_bytes(),
                    compress_type=ZIP_DEFLATED,
                )
            bundle.writestr(ZipInfo("LICENSE-CONTENT"), (root / "LICENSE-CONTENT").read_bytes())
            for notice in ("mobile_dual_arm.NOTICE.txt", "panda.NOTICE.txt"):
                bundle.writestr(
                    ZipInfo(notice), (root / "src/roboassets/data" / notice).read_bytes()
                )
            bundle.writestr(ZipInfo("LICENSE"), (root / "LICENSE").read_bytes())
            bundle.writestr(
                ZipInfo("README.txt"),
                (
                    f"RoboAssets {version('roboassets')} offline catalog\n"
                    "RoboGoGoGo RoboAssets contributors, CC BY 4.0\n"
                    "https://github.com/RoboGoGoGo/RoboAssets\n\n"
                    "Install the matching RoboAssets package for these pinned recipes.\n"
                    "Run Python from the extracted directory.\n\n"
                    "from roboassets import ggg\n"
                    "with ggg.Catalog('catalog') as objects:\n"
                    "    print(list(objects.search(family='oral_care')))\n"
                ).encode(),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
