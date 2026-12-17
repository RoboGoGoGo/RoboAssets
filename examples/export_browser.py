"""Bundle the built viewer, renders and downloadable models as one offline HTML file."""

import base64
import io
import json
import zlib
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image

import roboassets as ra

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BUILD = ROOT / "build"
BROWSER = ROOT / "browser"


def encode(data):
    return base64.b64encode(data).decode("ascii")


def preview(image):
    image.thumbnail((144, 112), Image.Resampling.LANCZOS)
    target = io.BytesIO()
    image.save(target, "WEBP", quality=76)
    return encode(target.getvalue())


def joint(model, j):
    return {
        "name": j.name,
        "axis": j.axis,
        "travel": j.travel,
        "pivot": j.pivot,
        "members": [p.name for p in model.parts if p.visible and p.link == j.name],
    }


def package():
    from everyday import render, rg

    result = []
    renderer = rg.Renderer(960, 720, shadow_size=512)
    for kind, items, place, filename in (
        ("Rooms", ra.ENVIRONMENTS, ra.place_environment, "environments.zip"),
        ("Sets", ra.SETS, ra.place_set, "everyday.zip"),
    ):
        with ZipFile(DOCS / filename) as archive:
            records = json.loads(archive.read("index.json"))["sets"]
            for name in items:
                print(f"Rendering {name}", flush=True)
                places = place(name)
                bounds = np.stack([p.bounds for p in places])
                rows = records[name]
                result.append(
                    {
                        "name": name,
                        "kind": kind,
                        "parts": [p.asset.name for p in places],
                        "size": dimensions(bounds[:, 1].max(0) - bounds[:, 0].min(0)),
                        "image": preview(render(renderer, places)),
                        "file": encode(zlib.compress(archive.read(f"sets/{name}.glb"))),
                        "native": encode(
                            json.dumps(
                                {"units": "metres, radians", "up": "Z", "instances": rows}, indent=2
                            ).encode()
                        ),
                    }
                )
    with ZipFile(DOCS / f"visuals-{version('roboassets')}.zip") as archive:
        for family in dict.fromkeys(e.family for e in ra.search()):
            with Image.open(DOCS / "catalog" / (family + ".jpg")) as sheet:
                cols = sheet.width // 240
                for i, entry in enumerate(ra.search(family=family)):
                    x, y = (i % cols) * 240, (i // cols) * 233
                    if y + 200 > sheet.height:
                        raise ValueError(f"Regenerate catalog image for {family}")
                    model = ra.load(entry.name)
                    native = ra.ggg.dumps(model, inline=True)
                    if ra.ggg.loads(native) != model:
                        raise ValueError(entry.name)
                    result.append(
                        dict(
                            **asdict(entry),
                            kind="Models",
                            codes=[m.text for m in model.markings if m.style == "barcode"],
                            size=dimensions(np.ptp(model.bounds, axis=0)),
                            joints=[joint(model, j) for j in model.joints],
                            image=preview(sheet.crop((x, y, x + 240, y + 200))),
                            file=encode(zlib.compress(archive.read(f"{family}/{entry.name}.glb"))),
                            native=encode(native),
                        )
                    )
    return result


def dimensions(extent):
    return [round(float(x) * 1000, 1) for x in extent]


def main():
    records = package()
    data = json.dumps(records, separators=(",", ":")).replace("<", "\\u003c")
    (BUILD / "library.json").write_text(data)
    bundle()


def bundle():
    licenses = "\n".join(
        (BROWSER / "node_modules" / name / "LICENSE").read_text() for name in ("three", "fflate")
    )
    html = (BROWSER / "index.html").read_text().replace("{{licenses}}", licenses)
    html = html.replace("{{version}}", version("roboassets"))
    html = html.replace(
        "/* viewer-bundle */", (BUILD / "viewer.js").read_text().replace("</script", "<\\/script")
    )
    html = html.replace("{{library}}", (BUILD / "library.json").read_text())
    with ZipFile(DOCS / f"browser-{version('roboassets')}.zip", "w") as archive:
        for name in ("LICENSE", "LICENSE-CONTENT"):
            archive.writestr(ZipInfo(name), (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo("RoboAssets.html"), html.encode(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    main()
