"""Compare native kitchen cameras against the exact GLBs distributed by Studio."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import robographics as rg
from export_kitchen_studio import model_files
from PIL import Image
from render_fresh import area_view

import roboassets as ra
from roboassets import collection
from roboassets.kitchen_stock import article

ROOT = Path(__file__).resolve().parents[1]
LIGHT = rg.Light(
    direction=(-0.53, -0.62, 1),
    radius=0.65,
    intensity=2.55,
    softness=1.9,
    fill=(0.19, 0.21, 0.23),
    reflection=1.09,
)


def compare():
    """One layout with the prior camera shapes above and the new meshes below."""
    objects = [
        ("bell_pepper", -0.426, -0.025, 0.1),
        ("cucumber", -0.215, 0.061, -0.09),
        ("carrot", -0.241, -0.055, 0.08),
        ("olipop_classic_grape", -0.011, -0.033, 0.32),
        ("cast_iron_skillet", 0.306, 0, 0.07),
    ]
    places = [ra.Place(name, article("pbr_" + name), (x, y, 0), yaw) for name, x, y, yaw in objects]
    for index, p in enumerate(places):
        for q in places[:index]:
            if np.all(np.minimum(p.bounds[1], q.bounds[1]) > np.maximum(p.bounds[0], q.bounds[0])):
                raise ValueError(f"Comparison objects overlap: {p.name} and {q.name}")
    camera = rg.Camera((0.04, -1.3, 1.2), (0.04, 0, 0.028), ortho_height=0.367, exposure=1.15)
    renderer = rg.Renderer(1696, 552, shadow_size=2048)
    sheet = Image.new("RGB", (1696, 1106), "white")
    for y, detail in [(0, False), (554, True)]:
        view = ra.Visuals(places, light=LIGHT, kitchen_detail=detail, label_resolution=0)
        view.scene.add(
            rg.box((2, 2, 0.02)),
            rg.Material((215, 213, 208), 0.67),
            rg.pose((0, 0, -0.01)),
            instance=99,
        )
        sheet.paste(area_view(renderer, view, camera), (0, y))
    sheet.save(ROOT / "docs/kitchen-cameras.webp", quality=96)


def check(renderer, asset, path):
    native = ra.Visuals(
        [ra.Place("item", asset)], light=LIGHT, label_resolution=0, kitchen_detail=True
    )
    model = rg.load_asset(path)
    if not native.kitchen_detail or native.scene.part_count != len(model.parts):
        raise ValueError(f"Missing authored kitchen mesh for {asset.name}")
    np.testing.assert_allclose(asset.bounds, model.bounds, atol=1e-6)
    reference = rg.Scene(LIGHT)
    for piece in model.parts:
        reference.add(piece.mesh, piece.material, piece.local, instance=1)
    lo, hi = asset.bounds
    center = (hi + lo) / 2
    span = max(hi - lo)
    for eye in [(0.53, -1, 0.51), (-0.49, 0.46, 1.72)]:
        camera = rg.Camera(
            tuple(center + np.array(eye) * max(0.67, span * 2)),
            tuple(center),
            ortho_height=max(span * 1.25, 0.04),
            exposure=1.16,
        )
        actual = renderer.render(native.scene, camera)
        expected = renderer.render(reference, camera)
        a, b = actual.instance != 0, expected.instance != 0
        mask = a & b
        if not mask.any() or (a ^ b).sum() > 0.002 * b.sum():
            raise ValueError(f"Silhouette mismatch for {asset.name}")
        rgb = np.abs(actual.rgb[mask].astype(float) - expected.rgb[mask]).mean()
        depth = np.abs(actual.depth[mask] - expected.depth[mask])
        if rgb > 1.5 or np.percentile(depth, 95) > 1e-5:
            raise ValueError(f"Material or depth mismatch for {asset.name}")
        yield int((a ^ b).sum()), rgb, depth.max()


def audit():
    """Compare the released kitchen and catalog meshes without rewriting the illustration."""
    results = []
    camera_renderer = rg.Renderer(480, 404)
    with ZipFile(ROOT / "studio/public/kitchens.zip") as release, TemporaryDirectory() as folder:
        glb = Path(folder) / "item.glb"
        for name, data in model_files(release):
            if name in collection.VISUALS:
                glb.write_bytes(data)
                results.extend(check(camera_renderer, article(name), glb))
    errors = np.asarray(results)
    print(f"{len(results) // 2} kitchen models, {len(results)} views")
    print(
        f"{errors[:, 0].sum():.0f} mask differences, worst mean RGB error {errors[:, 1].max():.4f}"
    )
    print(f"Largest depth difference {errors[:, 2].max() * 1000:.6f} mm")


if __name__ == "__main__":
    compare()
    audit()
