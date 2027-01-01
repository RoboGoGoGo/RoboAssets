"""Check the surfaces shipped in the visual archive, including every stock width."""

import csv
import io
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import craft, daily, habitat, living, operate, originals
from roboassets.glassware import PICARDIE
from roboassets.grip import _PAIRS
from roboassets.series import MODULES, RECIPES

trimesh = pytest.importorskip("trimesh")
fcl = pytest.importorskip("fcl")
DOCS = Path(__file__).resolve().parents[1] / "docs"


@pytest.fixture(scope="module")
def model_files():
    release = version("roboassets")
    with (
        ZipFile(DOCS / f"visuals-{release}.zip") as designs,
        ZipFile(DOCS / f"sizes-{release}.zip") as alternates,
        ZipFile(DOCS / f"retail-{release}.zip") as retail,
    ):
        yield {
            name: archive
            for archive in (designs, alternates, retail)
            for name in archive.namelist()
            if name.endswith(".glb")
        }


def _surface(scene, name):
    pose, geometry = scene.graph[name]
    mesh = scene.geometry[geometry]
    # Smooth corners and flat caps may share positions but have separate normals.
    mesh.merge_vertices(merge_tex=True, merge_norm=True, digits_vertex=8)
    assert mesh.is_volume and mesh.area_faces.min() > 0, name
    points = (mesh.vertices @ pose[:3, :3].T + pose[:3, 3]) * 1000
    surface = fcl.BVHModel()
    surface.beginModel(len(mesh.faces), len(points))
    surface.addSubModel(np.ascontiguousarray(points), np.asarray(mesh.faces, dtype=np.int32))
    surface.endModel()
    return fcl.CollisionObject(surface), points.min(0), points.max(0)


def _connected(scene, names):
    # Test the triangle surfaces, including curved shoulders and recessed
    # plates. A shared bounding box alone can hide a gap under a handle.
    meshes, lo, hi = zip(*(_surface(scene, name) for name in names), strict=True)
    tolerance = 0.01  # mm, allowing for float32 positions in the archive
    near = (np.array(lo)[:, None] <= np.array(hi) + tolerance).all(axis=2)
    near = near & near.T
    pending = [0]
    unseen = set(range(1, len(names)))
    while pending:
        i = pending.pop()
        for j in unseen.intersection(np.flatnonzero(near[i])):
            if fcl.distance(meshes[i], meshes[j]) <= tolerance:
                unseen.remove(j)
                pending.append(j)
    return [names[i] for i in sorted(unseen)]


def _distance(scene, name, point):
    """Distance in metres from a Z-up asset point to a Y-up glTF mesh."""
    pose, key = scene.graph[name]
    gltf = point[[0, 2, 1]] * [1, 1, -1]
    local = (gltf - pose[:3, 3]) @ pose[:3, :3]
    _, distance, _ = trimesh.proximity.closest_point_naive(scene.geometry[key], [local])
    return distance[0]


def _check_grasps(scene, model):
    parts = {p.name: p for p in model.parts if p.visible}
    sites = {s.name: s for s in model.sites}
    points = ra.Place("unit", model).interaction_points()
    # Validate named surface contacts on every axis, including vertical ones
    # that cannot be used by the horizontal guided-lift controller.
    left, right = next(pair for pair in _PAIRS if set(pair) <= points.keys())
    assert all("grasp" in sites[key].actions for key in (left, right)), model.name
    delta = points[right] - points[left]
    axis = delta / np.linalg.norm(delta)
    for key, direction in ((left, -axis), (right, axis)):
        point = points[key]
        face = sites[key].part
        assert _distance(scene, face, point) < 1e-5, (model.name, key, face)
        # A small probe just outside the contact must clear the curved shell
        # and any trim. This is a local surface check, independent of hand size.
        center = point + 0.0005 * direction
        for name, part in parts.items():
            if name != face and not part.profile:
                assert not np.all(abs(point - part.center) < part.half - 1e-8), (
                    model.name,
                    key,
                    name,
                )
            if np.all(abs(center - part.center) <= part.half + 0.0005):
                assert _distance(scene, name, center) > 0.00044, (model.name, key, name)


@pytest.mark.parametrize("family", [*RECIPES.facets, *MODULES.facets])
def test_watertight_parts_and_connected_links(model_files, family):
    for entry in ra.search(family=family):
        path = f"{family}/{entry.name}.glb"
        glb = model_files[path].read(path)
        scene = trimesh.load_scene(io.BytesIO(glb), file_type="glb", process=False)
        model = ra.load(entry.name)
        if model.movable:
            _check_grasps(scene, model)
        links = defaultdict(list)
        for part in model.parts:
            # Printed decals are intentionally separate, open surfaces.
            if part.visible:
                links[part.link].append(part.name)
        for link, names in links.items():
            detached = _connected(scene, names)
            assert not detached, (entry.name, link, detached)


def test_retail_grasps_and_shells(model_files):
    for path, archive in model_files.items():
        if Path(archive.filename).name.startswith("retail-"):
            name = Path(path).stem
            # Check both revisions with the contact sites supplied alongside
            # each mesh. The new glass has a different wall and grasp height.
            model = ra.load(name)
            if name in PICARDIE:
                from roboassets.exchange import _glb

                current = trimesh.load_scene(
                    io.BytesIO(_glb(model)), file_type="glb", process=False
                )
                _check_grasps(current, model)
                assert not _connected(current, [p.name for p in model.parts if p.visible]), name
                model = ra.ggg.loads(archive.read(path.removesuffix(".glb") + ".ggg"))
                assert model.name == name
            scene = trimesh.load_scene(
                io.BytesIO(archive.read(path)), file_type="glb", process=False
            )
            _check_grasps(scene, model)
            assert not _connected(scene, [p.name for p in model.parts if p.visible]), model.name


def test_revised_studio_shells_stay_connected():
    from roboassets.exchange import _glb
    from roboassets.trim import UPHOLSTERY

    for name in (*ra.ROAD_IDS, *sorted(UPHOLSTERY)):
        asset = ra.load(name)
        scene = trimesh.load_scene(io.BytesIO(_glb(asset)), file_type="glb", process=False)
        detached = _connected(scene, [part.name for part in asset.parts if part.visible])
        assert not detached, (name, detached)


@pytest.mark.parametrize("pack", ["home200", "spaces200", "objects200", *daily.PACKS])
def test_assemblies_stay_connected(pack):
    from roboassets.collection import HOME200, OBJECTS200, SPACES200

    if pack in daily.PACKS:
        designs = {name: daily.DESIGNS[name] for name in daily.PACKS[pack]}
    else:
        designs = {"home200": HOME200, "spaces200": SPACES200, "objects200": OBJECTS200}[pack]
    with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as archive:
        for name, (family, *_) in designs.items():
            scene = trimesh.load_scene(
                io.BytesIO(archive.read(f"{family}/{name}.glb")), file_type="glb", process=False
            )
            detached = _connected(scene, scene.graph.nodes_geometry)
            assert not detached, (name, detached)


@pytest.mark.parametrize(
    "pack",
    [
        "access200",
        "motion200",
        *originals.PACKS,
        *living.PACKS,
        *habitat.PACKS,
        *craft.PACKS,
        *operate.PACKS,
    ],
)
def test_motion_links_stay_connected(pack):
    """Moving fronts have intentional clearance. Test each link as its own assembly."""
    from roboassets.collection import ACCESS200, MOTION200

    packs = {
        "access200": ACCESS200,
        "motion200": MOTION200,
        **originals.PACKS,
        **living.PACKS,
        **habitat.PACKS,
        **craft.PACKS,
        **operate.PACKS,
    }
    with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as archive:
        for name in packs[pack]:
            family = ra.design_for(name).family
            scene = trimesh.load_scene(
                io.BytesIO(archive.read(f"{family}/{name}.glb")), file_type="glb", process=False
            )
            links = defaultdict(list)
            for part in ra.load(name).parts:
                if part.visible:
                    links[part.link].append(part.name)
            for link, members in links.items():
                detached = _connected(scene, members)
                assert not detached, (name, link, detached)


def test_ikea_revisions_stay_connected():
    with (DOCS / "ikea-review.csv").open(encoding="utf-8") as stream:
        reviewed = {r["id"] for r in csv.DictReader(stream)}
    with (DOCS / "reviews/ikea-149.csv").open(encoding="utf-8") as stream:
        reviewed.update(r["id"] for r in csv.DictReader(stream))
    packs = defaultdict(list)
    with (DOCS / "ikea.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row["id"] in reviewed:
                packs[row["archive"]].append(row)
    for pack, rows in packs.items():
        with ZipFile(DOCS / pack) as archive:
            for row in rows:
                name = row["id"]
                scene = trimesh.load_scene(
                    io.BytesIO(archive.read(row["glb"])), file_type="glb", process=False
                )
                links = defaultdict(list)
                for part in ra.load(name).parts:
                    if part.visible:
                        links[part.link].append(part.name)
                for link, members in links.items():
                    detached = _connected(scene, members)
                    assert not detached, (name, link, detached)
