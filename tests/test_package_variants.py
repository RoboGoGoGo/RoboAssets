"""Check single-package variants against the release used by Studio."""

import json
from collections import Counter
from importlib.metadata import version
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.daily import MODELS, PACKS
from roboassets.grip import _surface_pairs

GROCERIES = PACKS["groceries200"]


def test_every_package_has_an_object_type_and_a_single_model_description():
    for key in GROCERIES:
        product = MODELS[key]
        group = ra.object_type(key)
        assert group and key in ra.variants_for(group)
        info = ra.model_info(group, variant=key)
        assert info["brand"] == product.brand and info["label"] == product.label.strip()
        assert info["state"] == "packaged" and info["shape"]
        for color in ("color", "accent_color"):
            code = info[color]
            assert len(code) == 7 and code[0] == "#" and int(code[1:], 16) >= 0
        assert info["size_mm"] == [product.width, product.depth, product.height]
        assert info["mass_g"] == product.grams
    assert set(ra.variants_for("soda_bottle")).isdisjoint(ra.variants_for("soda_can"))
    assert ra.object_type("pbr_graza_drizzle_glass_1_bottle") == "cooking_oil"
    assert ra.object_type("pbr_french_s_tomato_ketchup_squeeze_bottle_20_0_oz") == "ketchup"
    assert "tomato_juice" not in ra.models_for("tomato")


def test_packaged_grip_width_and_holding_capacity_are_distinct():
    counts = Counter()
    for key in GROCERIES:
        selection = ra.load_variant(ra.object_type(key), key)
        trial = ra.ParallelGrip().bind(selection)
        assert trial.span * 1000 == pytest.approx(ra.model_info(key)["grip_width_mm"], abs=0.00051)
        assert trial.fits == (key in ra.variants_for(key, grasp_mm=(0, 85)))
        frames = trial.cycle()
        state = frames[280].state
        counts[state] += 1
        if trial.fits:
            assert frames[-1].state == "released"
            if state == "slipping":
                assert MODELS[key].grams == 1249
                assert ra.ParallelGrip(force=11).bind(selection).cycle()[280].state == "holding"
            assert trial.reset().state == "open"
        else:
            assert state == "blocked"
    assert counts == {"holding": 164, "blocked": 32, "slipping": 4}


def test_grips_meet_the_package_and_narrow_contacts_clear_capsules():
    tm = pytest.importorskip("trimesh")
    path = Path(__file__).parents[1] / "docs" / f"groceries200-{version('roboassets')}.zip"
    narrow = set(GROCERIES).intersection(_surface_pairs())
    assert len(narrow) == 86
    with ZipFile(path) as archive:
        assert {row["name"] for row in json.loads(archive.read("index.json"))["models"]} == set(
            GROCERIES
        )
        for key in GROCERIES:
            data = archive.read(f"packaged_groceries/{key}.glb")
            mesh = tm.load_scene(
                BytesIO(data), file_type="glb", process=False, skip_materials=True
            ).to_mesh()
            mesh.vertices = mesh.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
            mesh.update_faces(mesh.nondegenerate_faces(height=1e-6))
            points = np.asarray(ra.model_info(key)["grip_points_mm"])
            _, distances, _ = tm.proximity.closest_point_naive(mesh, points)
            assert max(distances) <= (0.01 if key in narrow else 1), (key, distances)
            if key in narrow:
                assert not ra.ParallelGrip().bind(ra.load(key)).fits
                assert ra.ParallelGrip().bind(ra.surface_grasp(key)).fits
                assert points[0, 1] < points[1, 1]
                # Sample a 12 mm pad centered on each face, away from seams and pods.
                offsets = [[x, 0, z] for x in (-6, 0, 6) for z in (-6, 0, 6)]
                samples = (points[:, None] + offsets).reshape(-1, 3)
                _, distances, _ = tm.proximity.closest_point_naive(mesh, samples)
                assert max(distances) < 1, (key, distances)
