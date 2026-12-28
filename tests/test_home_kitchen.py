"""Check the independent room bodies, fixture travel and Panda mounting frames."""

import io
from itertools import combinations, pairwise
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pytest
from test_robot_rooms import _boxes

import roboassets as ra
from roboassets.architecture import FIXTURES
from roboassets.kitchens import KITCHENS
from roboassets.robots.mobile_panda import MOUNT
from roboassets.room_poses import _mug_approach


@pytest.fixture(params=KITCHENS)
def places(request):
    name = request.param
    assert name in ra.ENVIRONMENTS
    assert ra.environment_info(name)["robots"] == ["mobile_panda"]
    return ra.place_environment(name, robot="preset")


def test_catalog_and_drive(places):
    unit = next(p for p in places if p.name == "mobile_panda")
    assert ra.load("mobile_panda", fidelity="L1") == unit.asset
    assert {p.asset.name for p in places} <= {e.name for e in ra.search()}
    dock, q = _mug_approach(unit)["At counter"]
    moved = ra.robots.drive(unit, q["left_wheel"], q["right_wheel"])
    np.testing.assert_allclose(moved.root, dock.root)
    np.testing.assert_allclose(dock.center, (unit.root @ [0, -0.42, 0, 1])[:3])


def _obstacles(places, exclude):
    blocks = []
    owners = []
    for p in places[1:]:
        if p.name != exclude:
            blocks.append(_boxes(p))
            owners.extend([p.name] * len(blocks[-1][0]))
    return *map(np.concatenate, zip(*blocks, strict=True)), np.array(owners)


def _hits(obstacles, rotation, center, half):
    # Compare projections on the world and moving box axes. For a hinge
    # around a room axis this covers all separating directions.
    c, h, names = obstacles
    near = np.all(abs(center - c) < h + abs(rotation) @ half - 1e-6, axis=1)
    if not near.any():
        return set()
    contacts = np.all(
        abs((center - c[near]) @ rotation) < h[near] @ abs(rotation) + half - 1e-6, axis=1
    )
    return set(names[near][contacts])


def test_individual_fixture_sweeps(places):
    _fixture_sweeps(places, doors_only=False)


def test_open_cabinets_together(places):
    """Check moving fronts against one another throughout the Studio pose."""
    cabinets = [p for p in places if p.asset.name == "cabinet"]
    for first, second in combinations(cabinets, 2):
        a, b = first.asset.joints[0], second.asset.joints[0]
        parts = [p for p in first.asset.parts if p.link == a.name]
        obstacles = (
            np.array([p.center for p in parts]),
            np.array([p.half for p in parts]),
            np.array([p.name for p in parts]),
        )
        for t in np.linspace(0, 1, 41):
            # Express the second door in the first door's moving frame.
            relative = np.linalg.inv(first.root @ a.transform(t * a.travel)) @ (
                second.root @ b.transform(t * b.travel)
            )
            rot = relative[:3, :3]
            for part in second.asset.parts:
                if part.link == b.name:
                    center = rot @ part.center + relative[:3, 3]
                    hits = _hits(obstacles, rot, center, part.half)
                    assert not hits, (first.name, second.name, t, part.name, hits)


@pytest.mark.parametrize("name", sorted(set(ra.ENVIRONMENTS) - set(KITCHENS)))
def test_architectural_sweeps(name):
    # Table settings, pantry supplies and prep tools also need clearance
    # around the moving appliances in the food-service rooms.
    stocked = {
        "restaurant_kitchen",
        "breakfast_buffet",
        "espresso_bar",
        "robot_cafe",
        "studio_apartment",
    }
    _fixture_sweeps(ra.place_environment(name, robot="preset"), doors_only=name not in stocked)


def _fixture_sweeps(places, *, doors_only, carriers=None):
    for p in places:
        if not p.asset.joints or (doors_only and p.asset.name not in FIXTURES):
            continue
        for j in p.asset.joints:
            cargo = [q for q in places if carriers and carriers.get(q.name) == (p.name, j.name)]
            obstacles = _obstacles([q for q in places if q not in cargo], p.name)
            payload = [
                (np.linalg.inv(p.root) @ q.root, b)
                for q in cargo
                for b in q.asset.parts
                if b.visible
            ]
            parts = [b for b in p.asset.parts if b.link == j.name]
            for t in np.linspace(0, j.travel, 41):
                matrix = p.root @ j.transform(t)
                rot = matrix[:3, :3]
                for local, b in payload:
                    world = matrix @ local
                    hits = _hits(
                        obstacles, world[:3, :3], world[:3, :3] @ b.center + world[:3, 3], b.half
                    )
                    assert not hits, (p.name, j.name, b.name, hits)
                for b in parts:
                    hits = _hits(obstacles, rot, rot @ b.center + matrix[:3, 3], b.half)
                    assert not hits, (p.name, j.name, hits)


def test_approach_and_contacts(places):
    model = ra.robots.load_robot("mobile_panda")
    fixed = ra.robots.load_robot("panda_arm")
    for axis, ref in zip(model.joints[3:], fixed.joints, strict=True):
        assert (axis.name, axis.axis, axis.lower, axis.upper, axis.reference, axis.mass) == (
            ref.name,
            ref.axis,
            ref.lower,
            ref.upper,
            ref.reference,
            ref.mass,
        )
        shift = np.array(MOUNT) + [0, model.interaction_points()["left_axle"][1], 0]
        np.testing.assert_allclose(axis.origin, ref.origin + shift)
        np.testing.assert_allclose(axis.inertial.center, ref.inertial.center + shift)
    steps = _mug_approach(next(p for p in places if p.name == model.asset.name))
    obstacles = _obstacles(places, model.asset.name)
    for (p0, q0), (p1, q1) in pairwise(steps.values()):
        for t in np.linspace(0, 1, 30):
            q = {k: (1 - t) * q0.get(k, 0) + t * q1.get(k, 0) for k in q0.keys() | q1.keys()}
            tf = model.part_poses(q)
            root = (1 - t) * p0.root + t * p1.root
            for b in model.asset.parts:
                if not b.visible:
                    continue
                m = root @ tf[b.name]
                hits = _hits(obstacles, m[:3, :3], m[:3, 3], b.half)
                if hits:
                    assert hits == {"cortado_mug"} and b.name in ("left_pad", "right_pad")
    dock, q = steps["Grasp pose"]
    points = model.interaction_points(q)
    mug = next(p for p in places if p.name == "cortado_mug")
    for side in ("left", "right"):
        xyz = dock.root @ np.r_[points[side + "_contact"], 1]
        np.testing.assert_allclose(xyz[:3], mug.interaction_points()[side + "_side"], atol=1e-9)


def test_urdf_clearance():
    mj = pytest.importorskip("mujoco")
    robot = ra.robots.load_robot("mobile_panda")
    assert len(ElementTree.fromstring(robot.urdf()).findall("joint")) == 12
    model = mj.MjModel.from_xml_string(robot.urdf().decode())
    data = mj.MjData(model)

    def check(q):
        for axis in robot.joints:
            data.joint(axis.name).qpos[0] = q.get(axis.name, 0)
        mj.mj_forward(model, data)
        for hit in data.contact:
            assert hit.dist >= -1e-6, [model.geom(i).name for i in hit.geom]

    for height in np.linspace(0, 0.34, 35):
        check({"torso": height})
    for (_, q0), (_, q1) in pairwise(_mug_approach(ra.Place("mobile_panda", robot.asset)).values()):
        for t in np.linspace(0, 1, 41):
            check({k: (1 - t) * q0.get(k, 0) + t * q1.get(k, 0) for k in q0.keys() | q1.keys()})


@pytest.mark.parametrize("side, direction", [("left", 1), ("right", -1)])
@pytest.mark.parametrize("kind", ["cabinet", "refrigerator"])
def test_handed_storage(side, direction, kind):
    default = ra.load(kind)
    placed = ra.Place("test", ra.create(kind, hinge=side, pull_height=0.694))
    (joint,) = placed.asset.joints
    pull = next(b for b in placed.asset.parts if b.name == "door_pull")
    assert joint.pivot[0] * direction < 0 < joint.handle[0] * direction
    assert joint.axis[2] == -direction
    assert joint.handle[2] == pytest.approx(0.694)
    assert pull.center == joint.handle and pull.link == joint.name and pull.collision
    assert placed.handle("door", joint.travel)[1] < placed.handle("door")[1]
    recipe = ra.ggg.recipe(design=kind, hinge=side, pull_height=0.694)
    assert ra.ggg.loads(recipe) == placed.asset
    assert ra.ggg.loads(ra.ggg.dumps(placed.asset, inline=True)) == placed.asset
    assert ra.load(kind) == default
    with pytest.raises(ValueError, match="Pull"):
        ra.create(kind, pull_height=0.10)


def test_installed_hardware(places):
    cabinets = [p for p in places if p.asset.name == "cabinet"]
    assert {np.sign(p.asset.joints[0].handle[0]) for p in cabinets} == {-1, 1}
    fridge = next(p for p in places if p.name == "refrigerator")
    assert fridge.asset.behavior == "refrigerator"
    assert len(fridge.asset.joints) >= 2
    for p in cabinets:
        assert p.handle("door")[2] == pytest.approx(0.694)


_COOKWARE = {
    "pbr_frying_pan": "turn_0",
    "pbr_cast_iron_skillet": "turn_0",
    "pbr_steel_wok": "turn_0",
    "pbr_enameled_dutch_oven": "turn_0",
    "pbr_hemlagad_saucepan": "sculpt_0",
}


@pytest.mark.parametrize("room", [*KITCHENS, "restaurant_kitchen"])
def test_round_cookware_in_download(room):
    """Compare diameters through the actual mesh, including diagonal directions."""
    trimesh = pytest.importorskip("trimesh")
    with ZipFile(Path(__file__).resolve().parents[1] / "docs/environments.zip") as archive:
        scene = trimesh.load_scene(io.BytesIO(archive.read(f"sets/{room}.glb")), file_type="glb")
    angles = np.linspace(0, np.pi, 32, endpoint=False)
    directions = np.stack((np.cos(angles), np.sin(angles)))
    for name, part in _COOKWARE.items():
        if name == "pbr_steel_wok" and room == "restaurant_kitchen":
            continue
        transform, key = scene.graph[f"{name}.{part}"]
        vertices = trimesh.transform_points(scene.geometry[key].vertices, transform)
        # glTF is Y-up. A square looks circular on the two cardinal axes alone.
        diameters = np.ptp(vertices[:, [0, 2]] @ directions, axis=0)
        assert diameters.min() > 0.99 * diameters.max(), name


def test_cookware_and_storage(places):
    """Check the centre of each pan, independent of handle length and orientation."""
    oven = next(p for p in places if p.name == "oven")
    zones = [part for part in oven.asset.parts if part.name in {"zone_0", "zone_3"}]
    cookware = {p.asset.name: p for p in places if p.asset.name in _COOKWARE}
    assert cookware.keys() == _COOKWARE.keys()
    occupied = set()
    for design, pan in cookware.items():
        assert pan.asset.movable and "grasp" in pan.asset.affordances()
        body = next(part for part in pan.asset.parts if part.name == _COOKWARE[design])
        assert body.size[0] == pytest.approx(body.size[1])
        centre = (np.linalg.inv(oven.root) @ pan.root @ [*body.center, 1])[:2]
        if pan.bounds[0, 2] < 0.9:
            assert any(
                np.all(cab.bounds[0] <= pan.bounds[0]) and np.all(pan.bounds[1] <= cab.bounds[1])
                for cab in places
                if cab.asset.name == "cabinet"
            )
            continue
        zone = next(z for z in zones if np.allclose(z.center[:2], centre))
        assert zone.name not in occupied
        occupied.add(zone.name)
        assert pan.bounds[0, 2] == pytest.approx(zone.center[2] + zone.half[2])
    assert occupied == {"zone_0", "zone_3"}


def test_refrigerator_shelves_stocked(places):
    fridge = next(p for p in places if p.name == "refrigerator")
    floor = "base" if fridge.asset.name == "refrigerator_top_freezer" else "floor_partition"
    levels = [
        part
        for part in fridge.asset.parts
        if part.name == floor or part.name.removeprefix("shelf_").isdigit()
    ]
    for level in levels:
        top = level.center[2] + level.half[2]
        goods = [
            p
            for p in places
            if p.asset.movable
            and np.isclose(p.bounds[0, 2], top)
            and np.all(fridge.bounds[0] <= p.bounds[0])
            and np.all(p.bounds[1] <= fridge.bounds[1])
        ]
        assert len(goods) >= 2, level.name
