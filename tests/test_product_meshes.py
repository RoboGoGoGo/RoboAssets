"""Check the surfaces shipped in the visual archive, including every stock width."""

import csv
import io
from collections import defaultdict
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import craft, daily, habitat, living, operate, originals
from roboassets.collection.tongs import TONGS
from roboassets.collection.y_peeler import OXO as Y_PEELER
from roboassets.glassware import PICARDIE
from roboassets.grip import _PAIRS
from roboassets.series import MODULES, RECIPES
from roboassets.workbench import INDEX as ORIGINALS
from roboassets.workbench import volumes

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


@pytest.fixture(scope="module")
def series_names():
    families = defaultdict(set)
    for series in (RECIPES, MODULES):
        for key, recipe in series.items():
            families[recipe.family].add(key)
    return families


def test_workbench_matches_visible_link_review():
    """Preserve the open issues by link and GLB hash. Flag new ones separately."""
    with (DOCS / "reviews/workbench-links.csv").open(encoding="utf-8") as stream:
        review = {(r["id"], r["link"]): r for r in csv.DictReader(stream)}
    for volume, designs in volumes().items():
        with ZipFile(DOCS / f"{volume}-{version('roboassets')}.zip") as archive:
            for design in designs:
                name = design.name
                glb = archive.read(f"{design.family}/{name}.glb")
                scene = trimesh.load_scene(io.BytesIO(glb), file_type="glb", process=False)
                links = defaultdict(list)
                for p in ra.load(name).parts:
                    if p.visible:
                        links[p.link].append(p.name)
                for link, members in links.items():
                    issue = review.pop((name, link), None)
                    if issue:
                        assert issue["glb_sha256"] == sha256(glb).hexdigest()
                        if issue["check"] == "closed volume":
                            with pytest.raises(AssertionError):
                                _surface(scene, issue["parts"])
                            continue
                        assert issue["check"] == "separate surfaces"
                    expected = issue["parts"].split() if issue else []
                    assert _connected(scene, members) == expected, (name, link)
    assert not review


def test_pipit_guide_and_drawer_clearance():
    name = "pipit_cherry_pitter"
    model = ra.load(name)
    with ZipFile(DOCS / f"workbench-{version('roboassets')}.zip") as archive:
        glb = archive.read(f"prep_utensils/{name}.glb")
    scene = trimesh.load_scene(io.BytesIO(glb), file_type="glb", process=False)
    links = defaultdict(list)
    for part in model.parts:
        if part.visible:
            links[part.link].append(part.name)
    assert set(links) == {"fixed", "punch", "tray"}
    for members in links.values():
        assert not _connected(scene, members)
    # The punch tip stays above the whole tray even at the bottom of its
    # stroke (test_pipit_stroke_return_and_tray). Check each moving link
    # against the fixed assembly in the Y-up download at 1 mm intervals.
    frame = [_surface(scene, key)[0] for key in links["fixed"]]
    for joint in model.joints:
        axis = np.array(joint.axis)[[0, 2, 1]] * [1, 1, -1]
        travel = round(joint.travel * 1000)
        for key in links[joint.name]:
            moving = _surface(scene, key)[0]
            for mm in range(travel + 1):
                moving.setTranslation(mm * axis)
                assert all(fcl.distance(moving, fixed) > 0.3 for fixed in frame), (key, mm)


@pytest.mark.parametrize("family", [*RECIPES.facets, *MODULES.facets])
def test_watertight_parts_and_connected_links(model_files, series_names, family):
    # This archive covers the width series. Workbench also contains independent
    # machines in three of these families, shipped in its own volumes.
    series = RECIPES if family in RECIPES.facets else MODULES
    entries = ra.search(family=family)
    presets = [e for e in entries if e.name in series]
    assert {e.name for e in presets} == series_names[family]
    assert {e.name for e in entries if e.name not in series} == {
        key for key, design in ORIGINALS.items() if design.family == family
    }
    for entry in presets:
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
    from roboassets.exchange import _glb

    for path, archive in model_files.items():
        if Path(archive.filename).name.startswith("retail-"):
            name = Path(path).stem
            # Check both revisions with the contact sites supplied alongside
            # each mesh. The new glass has a different wall and grasp height.
            model = ra.load(name)
            if name in PICARDIE:
                current = trimesh.load_scene(
                    io.BytesIO(_glb(model)), file_type="glb", process=False
                )
                _check_grasps(current, model)
                assert not _connected(current, [p.name for p in model.parts if p.visible]), name
                model = ra.ggg.loads(archive.read(path.removesuffix(".glb") + ".ggg"))
                assert model.name == name
            data = archive.read(path)
            scene = trimesh.load_scene(io.BytesIO(data), file_type="glb", process=False)
            _check_grasps(scene, model)
            if name != Y_PEELER:
                assert not _connected(scene, [p.name for p in model.parts if p.visible]), name
            else:
                # The blade runs freely between the bearings. Use the native
                # link membership for the same GLB even in the rigid archive.
                model = ra.load(name, fidelity="L2")
                assert _glb(model) == data
                for pin, bearing in (("sculpt_5", "sculpt_2"), ("sculpt_7", "sculpt_3")):
                    gap = fcl.distance(_surface(scene, pin)[0], _surface(scene, bearing)[0])
                    assert 0.20 < gap < 0.22
                for link in ("fixed", "swivel"):
                    names = [p.name for p in model.parts if p.visible and p.link == link]
                    assert not _connected(scene, names), (name, link)


def test_revised_studio_shells_stay_connected():
    from roboassets.exchange import _glb
    from roboassets.trim import UPHOLSTERY

    for name in (*ra.ROAD_IDS, *sorted(UPHOLSTERY)):
        asset = ra.load(name)
        scene = trimesh.load_scene(io.BytesIO(_glb(asset)), file_type="glb", process=False)
        detached = _connected(scene, [part.name for part in asset.parts if part.visible])
        assert not detached, (name, detached)


def _check_moving_tool(name, scene, data):
    """Rigid surfaces touch within a link and clear their moving neighbors."""
    from roboassets.exchange import _glb

    model = ra.load(name, fidelity="L2")
    assert _glb(model) == data
    links = defaultdict(list)
    for p in model.parts:
        if p.visible:
            links[p.link].append(p.name)
    assert links.keys() == {"fixed", *(j.name for j in model.joints)}
    assert set(scene.graph.nodes_geometry) == {part for parts in links.values() for part in parts}
    for link, parts in links.items():
        assert not _connected(scene, parts), (name, link)

    surfaces = {part: _surface(scene, part)[0] for part in scene.graph.nodes_geometry}

    def check_gap(first, second, lower, upper):
        gap = min(
            fcl.distance(surfaces[a], surfaces[b]) for a in links[first] for b in links[second]
        )
        assert lower < gap < upper, (name, first, second, gap)

    if name in TONGS:
        for arm in ("left", "right"):
            check_gap(arm, "fixed", 0.18, 0.31)
            check_gap(arm, "release", 0.04, 0.12)
    else:
        assert name == "pbr_garlic_press"
        check_gap("lever", "fixed", 0.10, 0.12)


def test_studio_tool_bearings():
    from roboassets.collection import STUDIO200

    with ZipFile(DOCS / f"studio200-{version('roboassets')}.zip") as archive:
        for name in ("pbr_serving_tongs", "pbr_garlic_press"):
            data = archive.read(f"{STUDIO200[name][0]}/{name}.glb")
            scene = trimesh.load_scene(io.BytesIO(data), file_type="glb", process=False)
            _check_moving_tool(name, scene, data)


@pytest.mark.parametrize("pack", ["home200", "spaces200", "objects200", *daily.PACKS])
def test_assemblies_stay_connected(pack):
    from roboassets.collection import HOME200, OBJECTS200, SPACES200

    if pack in daily.PACKS:
        designs = {name: daily.DESIGNS[name] for name in daily.PACKS[pack]}
    else:
        designs = {"home200": HOME200, "spaces200": SPACES200, "objects200": OBJECTS200}[pack]
    with ZipFile(DOCS / f"{pack}-{version('roboassets')}.zip") as archive:
        for name, (family, *_) in designs.items():
            data = archive.read(f"{family}/{name}.glb")
            scene = trimesh.load_scene(io.BytesIO(data), file_type="glb", process=False)
            if name in TONGS:
                _check_moving_tool(name, scene, data)
            else:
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
