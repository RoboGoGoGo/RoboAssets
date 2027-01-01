"""A replacement must preserve the task noun, fit, identities and replay geometry."""

import csv
import json
import xml.etree.ElementTree as ET
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pytest

import roboassets as ra
from roboassets.fresh import _FAMILY, _ITEMS, slot_choices
from roboassets.fruit_surface import surface
from roboassets.kitchen_design import ORDER, SIZES, plan_seed
from roboassets.surface_maps import surface_key

STUDIO = Path(__file__).resolve().parents[1] / "studio"


def test_whole_foods_cover_the_stock_index():
    items = json.loads((STUDIO / "data/kitchen-items.json").read_text())
    for model, info in items.items():
        if model in _FAMILY or info["family"] in ("produce", "fresh_produce"):
            assert slot_choices(ra.load(model, fidelity="L1")), model
    # A meridian can describe several varieties of one crop. It must not
    # accidentally replace a different food when their everyday names overlap.
    families = {}
    for sample in _ITEMS:
        assert families.setdefault(sample.shape, sample.food) == sample.food


def test_market_recipe_keeps_old_pins_and_installs_only_the_requested_food():
    folder = STUDIO.parent / "examples"
    old = json.loads((folder / "townhouse-stock.json").read_text())
    # Expanding the catalog cannot silently add the new second-shelf fruit
    # to a kitchen with six explicitly named specimens.
    assert len(old["produce"]) == 6
    original = ra.kitchen(**old)
    assert {p.name: p.asset.specimen for p in original.places if p.asset.specimen} == old["produce"]
    saved = json.loads((folder / "townhouse-market.json").read_text())
    room = ra.kitchen(**saved)
    assert room.recipe() == saved
    assert len(saved["produce"]) == 8
    assert {p.name: p.asset.specimen for p in room.places if p.asset.specimen} == saved["produce"]
    assert saved["produce"]["apple"] == "gold_kiwi"
    assert saved["produce"]["shallot"] == "brown_cap"
    options = ra.kitchen_options(**saved)
    assert {s["key"] for s in options["apple"]["specimens"]} == {"gold_kiwi", "green_kiwi"}
    assert options["apple"]["installed"] == "kiwi"


def test_food_filters_and_seed_order():
    tomatoes = ra.alternatives("tomato")
    assert len(tomatoes) == 12
    assert all(t.food == "tomato" for t in tomatoes)
    assert len({t.key for t in _ITEMS}) == len(_ITEMS)
    assert ra.alternatives("tomato_juice") == ra.alternatives("tomato", state="sliced") == ()
    assert ra.alternatives("granny_smith") == (ra.specimen_info("green_apple"),)
    fit = {"grasp_mm": (38, 54), "max_size_mm": [56, 57, 64], "max_mass_g": 85, "color": "red"}
    subset = ra.alternatives("tomato", **fit)
    assert {t.key for t in subset} == {"baby_roma", "campari", "roma", "vine"}
    assert {ra.pick_specimen("tomato", i, slot="pick", **fit) for i in range(4)} == set(subset)
    assert ra.pick_specimen("salad_tomato", 9, key="vine", **fit).key == "vine"
    for args in (
        {"grasp_mm": (63, 44)},
        {"grasp_mm": (0, float("inf"))},
        {"max_size_mm": (100, 100)},
        {"max_mass_g": float("nan")},
        {"max_mass_g": False},
        {"key": "green_apple"},
        {"key": "missing"},
        {"grasp_mm": (78, 82)},
        {"key": "roma", "shape": "round"},
    ):
        with pytest.raises(ValueError):
            ra.pick_specimen("tomato", 4, **args)


@pytest.mark.parametrize("item", _ITEMS, ids=lambda x: x.key)
def test_whole_produce(item):
    a = item.build()
    assert a.specimen == item.key and a.fidelity == "L1" and a.movable
    assert a.parts[0].mass_source.source == "estimated"
    assert a.parts[0].mass * 1000 == pytest.approx(item.mass_g)
    if item.loft:
        assert a.compound and a.radial is None
    else:
        assert a.radial.contoured and a.radial.capacity == 0
    assert np.ptp(a.bounds, axis=0) * 1000 == pytest.approx(item.size_mm)
    assert a.bounds[0, 2] == pytest.approx(0)
    assert item.build(fidelity="L0") == replace(a, radial=None, compound=False)
    assert ra.Asset.loads(a.dumps()) == a
    assert ra.ggg.loads(ra.ggg.dumps(a)) == a
    contact = ra.Place("fruit", a).interaction_points()
    assert set(contact) == {"left_side", "right_side"}
    assert surface_key(a, a.parts[0]) is None
    vertices = []
    for part in a.parts[1:]:
        assert surface_key(a, part) == item.key
        v, f, n, uv, (base, *_) = surface(item.key, part)
        vertices.append(v + part.center)
        assert np.all(np.abs(v) <= part.half + 1e-8)
        assert np.isfinite(v).all() and np.isfinite(n).all()
        assert np.linalg.norm(n, axis=1) == pytest.approx(np.ones(len(n)))
        assert uv.shape == (len(v), 2) and base.dtype == np.uint8
        p, q, r = np.moveaxis(v[f], 1, 0)
        assert np.all(np.linalg.norm(np.cross(p - q, r - q), axis=1) > 1e-15)
        if part.name == "skin":
            for sign, name in ((-1, "left_side"), (1, "right_side")):
                if item.loft:
                    assert contact[name][1] * 2000 == pytest.approx(sign * item.diameter_mm)
                    assert contact[name][2] * 1000 == pytest.approx(item.grip_height_mm)
                else:
                    assert contact[name] * 1000 == pytest.approx(
                        [sign * item.diameter_mm / 2, 0, item.grip_height_mm]
                    )
                assert min(np.linalg.norm(v + part.center - contact[name], axis=1)) < 1e-8
    points = np.vstack(vertices)
    np.testing.assert_allclose([points.min(0), points.max(0)], a.bounds, atol=1e-6)


@pytest.mark.parametrize("item", [s for s in _ITEMS if s.bulb], ids=lambda s: s.key)
def test_rootlets_cross_the_base_and_clear_the_counter(item):
    """Check both ends of every clipped root against the actual underside."""
    parts = {p.name: p for p in item.build().parts}
    skin, roots = parts["skin"], parts["roots"]
    points, _, _, uv, _ = surface(item.key, roots)
    points = points + roots.center
    assert np.min(points[:, 2]) > 0
    for coarse in (True, False):
        v, f, *_ = surface(item.key, skin, coarse)
        triangles = (v + skin.center)[f]
        # Project the low triangles onto the support plane. Heights at the
        # two ends of the root follow from the barycentric coordinates.
        low = triangles[:, :, 2].min(axis=1) <= points[:, 2].max()
        a, b, c = triangles[low].transpose(1, 0, 2)
        base = np.stack((b - a, c - a), axis=2)[:, :2, :]
        inside = np.abs(np.linalg.det(base)) > 1e-16
        inv = np.linalg.inv(base[inside])
        a, b, c = a[inside], b[inside], c[inside]
        for cap in (0, 1):
            ends = np.unique(points[uv[:, 1] == cap], axis=0)
            assert len(ends)
            d = ends[:, None, :] - a
            u, w = np.einsum("fij,rfj->irf", inv, d[:, :, :2])
            face = (u >= -1e-8) & (w >= -1e-8) & (u + w <= 1 + 1e-8)
            height = u * (b - a)[:, 2] + w * (c - a)[:, 2]
            clearance = np.max(np.where(face, d[:, :, 2] - height, -np.inf), axis=1)
            assert np.all(np.isfinite(clearance))
            if cap == 0:
                assert np.all(clearance > 0)
            else:
                assert np.all(clearance < 0)


def _radial_distance(surface_vertices, faces, endpoints):
    # The shell is star-shaped about its centre. In triangle coordinates
    # the sum of the three weights is the distance along the ray, normalized
    # by the intersection with that triangle.
    triangles = surface_vertices[faces]
    inv = np.linalg.inv(triangles.transpose(0, 2, 1))
    for p in endpoints:
        weights = np.einsum("kij,j->ki", inv, p)
        ratio = np.min(weights[np.all(weights >= -1e-8, axis=1)].sum(axis=1))
        yield np.linalg.norm(p) * (1 - 1 / ratio)


def test_loose_coconut_coir_crosses_the_shell():
    spec = ra.specimen_info("brown_coconut")
    _, skin, coir = spec.build().parts
    for coarse in (True, False):
        points, _, _, uv, _ = surface(spec.key, coir, coarse)
        shell, faces, *_ = surface(spec.key, skin, coarse)
        for cap in (0, 1):
            ends = np.unique(points[uv[:, 1] == cap], axis=0)
            clearance = np.array(list(_radial_distance(shell, faces, ends)))
            assert len(ends) == 277
            if cap == 0:
                assert clearance.max() < -0.0005
            else:
                assert clearance.min() > 0.0005


def test_filled_hulls_are_convex_and_versioned():
    for rows in (((1, 2, 0), (2, 4, 0)), ((1, 2, 0), (2, 1, 0.5))):
        with pytest.raises(ValueError):
            ra.Radial(1, rows)
    with pytest.raises(ValueError):
        ra.Radial(0, ((0, 2, 0), (2, 2, 0)))
    a = ra.specimen_info("campari").build()
    assert "roboassets/8" in a.dumps()
    with pytest.raises(ValueError):
        ra.Asset.loads(a.dumps().replace("roboassets/8", "roboassets/5"))
    with pytest.raises(ValueError):
        replace(a, name="lime")
    with pytest.raises(ValueError):
        replace(a, specimen="roma")
    with pytest.raises(ValueError):
        replace(a, radial=ra.specimen_info("honey").build().radial)
    assert "specimen" not in ra.load("tomato").dumps()


def test_layout_stores_multiple_specimens_of_one_catalog_object(tmp_path):
    path = tmp_path / "market.zip"
    places = tuple(
        ra.Place(f"tomato_{i}", ra.specimen_info(key).build(), (i * 0.2, 0, 0))
        for i, key in enumerate(("roma", "fluted", "roma"))
    )
    ra.save_layout(path, "board", places)
    with ZipFile(path) as archive:
        rows = json.loads(archive.read("index.json"))["sets"]["board"]
        assert len({row["sha256"] for row in rows}) == 2
        for place, row in zip(places, rows, strict=True):
            assert row["name"] == place.name and row["asset"] == "tomato"
            blob = archive.read(f"objects/tomato/{row['sha256']}.ggg")
            assert sha256(blob).hexdigest() == row["sha256"]
            assert ra.ggg.loads(blob) == place.asset


def test_physical_rest_and_density():
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame

    board = ra.Asset(
        "board", [ra.Part("top", (0, 0, -0.01), (1, 1, 0.02), ra.Finish((98, 90, 81)))]
    )
    for row in _ITEMS:
        fruit = row.build()
        pose, shape = body_frame(fruit)
        count = sum(1 for _, pieces in row.loft.sweeps(row) for _ in pieces) if row.loft else 1
        assert len(shape.parts) == count and np.all(shape.inertia > 0)
        if row.food == "bell_pepper":
            # The convex collision shape spans the deep spaces between lobes.
            # Compare the mass of this hollow crop with the actual outer skin.
            points, faces, *_ = surface(row.key, fruit.parts[1])
            a, b, c = points[faces].transpose(1, 0, 2)
            volume = np.sum(a * np.cross(b, c)) / 6
            assert 0.72 * shape.volume < volume < shape.volume
            assert 650 < fruit.parts[0].mass / volume < 775
        elif row.food == "broccoli":
            # The envelope spans air between separate stems under the crown.
            assert 230 < fruit.parts[0].mass / shape.volume < 590
        elif row.food == "cauliflower":
            # A trimmed curd is denser than a loose, long-stemmed crown.
            assert 350 < fruit.parts[0].mass / shape.volume < 670
        else:
            assert 700 < fruit.parts[0].mass / shape.volume < 1150
        world = ra.make_world([ra.Place("food", fruit), ra.Place("board", board)], dt=0.002)
        pos = world.step(steps=75)[world.key("food.body", "position")]
        assert pos == pytest.approx(pose[:3, 3], abs=0.0001), row.key


@pytest.mark.parametrize("item", [i for i in _ITEMS if i.loft], ids=lambda s: s.key)
def test_elliptical_contacts_distinguish_grip_from_length(item):
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame, detailed

    asset = item.build()
    assert asset == detailed(item.build(fidelity="L0"))
    assert asset.supports_detail and item.size_mm[0] != item.diameter_mm
    pose, hull = body_frame(asset)
    points = np.vstack([vertices for vertices, *_ in hull.parts])
    vertices = points @ pose[:3, :3].T + pose[:3, 3]
    np.testing.assert_allclose([vertices.min(0), vertices.max(0)], asset.bounds, atol=1e-9)
    if item.loft.axis == "x":
        # A tapered root whose mass falls beyond the part resting on the
        # counter will rock away from the recorded orientation.
        support = vertices[abs(vertices[:, 2]) < 1e-9, 0]
        assert support.min() < pose[0, 3] < support.max()
    for pt in ra.Place("sample", asset).interaction_points().values():
        assert np.linalg.norm(vertices - pt, axis=1).min() < 1e-9
        for coarse in (True, False):
            skin = asset.parts[1]
            v = surface(item.key, skin, coarse)[0]
            assert np.linalg.norm(v + skin.center - pt, axis=1).min() < 1e-9
    limit = item.diameter_mm
    assert item.key in ra.variants_for(item.food, grasp_mm=(0, limit))
    assert item.key not in ra.variants_for(item.food, grasp_mm=(0, limit - 1))
    for axis in range(3):
        size = list(item.size_mm)
        size[axis] -= 1
        assert item.key not in ra.variants_for(item.food, max_size_mm=size)


@pytest.mark.parametrize("item", ra.alternatives("banana"), ids=lambda s: s.key)
def test_banana_collision_leaves_room_under_both_ends(item):
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame

    pose, hull = body_frame(item.build())

    # An 8 mm bead on the board clears both tips. A single convex hull of
    # the entire body would fill the inside of the bend above the middle.
    def distance(fraction, height):
        world = np.array([fraction * item.size_mm[0], 0, height]) / 1000
        local = pose[:3, :3].T @ (world - pose[:3, 3])
        return hull.distance(local)[0] * 1000

    for end in (-0.45, 0.45):
        assert distance(end, 4) > 4
    assert distance(0.03, 4) < 0
    ends = item.loft.coordinates(item)[[0, -1]]
    chord_height = ends[:, :, 2].max(axis=1).mean() * 1000
    assert distance(0, chord_height) > 4


@pytest.mark.parametrize("item", ra.alternatives("ginger"), ids=lambda s: s.key)
def test_ginger_shoots_join_the_root_and_clear_the_grip(item):
    from roboassets.produce_loft import SIDES

    body = item.loft.coordinates(item) * 1000
    center, _ = item.loft.grip(item)
    for branch, part in zip(item.loft.branches, item.build().parts[2:], strict=True):
        # Every vertex of the collision joint must sit inside the parent's
        # flat face. The overlapping visual join is not a second solid.
        side = SIDES // 4 * branch.sign
        rings = branch.coordinates(item, SIDES) * 1000
        x, y, z = rings[0].T

        def edge(index, dim, points=x):
            return np.interp(points, body[:, 0, 0], body[:, index, dim])

        np.testing.assert_allclose(y, edge(side, 1), atol=1e-8)
        a, b = edge(side - 1, 2), edge(side + 1, 2)
        assert np.all(z > np.minimum(a, b) + 2)
        assert np.all(z < np.maximum(a, b) - 2)
        # A 12 mm pad on either side can reach the grasp points.
        assert np.min(abs(rings[:, :, 0] - center)) > 6
        for coarse in (True, False):
            skin = surface(item.key, part, coarse)[0] + part.center
            assert np.min(abs(skin[:, 0] * 1000 - center)) > 6


@pytest.mark.parametrize(
    "item", [*ra.alternatives("broccoli"), *ra.alternatives("cauliflower")], ids=lambda s: s.key
)
def test_outer_leaves_do_not_pierce_the_head(item):
    pytest.importorskip("fcl")
    import trimesh

    parts = {p.name: p for p in item.build().parts}
    crown = parts.get("florets", parts["skin"])
    leaf = parts["leaves"]
    for coarse in (True, False):
        v, f, *_ = surface(item.key, crown, coarse)
        bodies = trimesh.collision.CollisionManager()
        bodies.add_object("head", trimesh.Trimesh(v + crown.center, f, process=False))
        v, f, *_ = surface(item.key, leaf, coarse)
        points = v + leaf.center
        if item.food == "cauliflower":
            # The bottom of each blade grows out of the trimmed base.
            f = f[points[f, 2].mean(1) > 0.27 * item.body_mm / 1000]
        assert len(f) > 0
        assert not bodies.in_collision_single(trimesh.Trimesh(points, f, process=False))


@pytest.mark.parametrize("item", ra.alternatives("broccoli"), ids=lambda s: s.key)
def test_broccoli_grip_is_below_the_forks(item):
    # A parallel gripper can approach the bare stalk horizontally. The
    # shopper still needs enough clearance for the entire head on a shelf.
    x, y, z = item.size_mm
    assert y > 85 > item.diameter_mm
    fits = ra.variants_for("broccoli", grasp_mm=(0, 85))
    assert item.key in fits
    assert item.key not in ra.variants_for("broccoli", max_size_mm=(x, 85, z))
    rings = item.loft.coordinates(item) * 1000
    levels = rings[:, 0, 2]
    lo, hi = item.grip_height_mm - 6, item.grip_height_mm + 6
    # Every convex section along the 12 mm pad stays inside the opening.
    for level in (lo, hi):
        assert 2 * np.interp(level, levels, rings[:, :, 1].max(1)) == pytest.approx(
            item.diameter_mm
        )
    _, stalk, *growth = item.build().parts
    for coarse in (True, False):
        points = 1000 * (surface(item.key, stalk, coarse)[0] + stalk.center)
        near = points[(points[:, 2] >= lo) & (points[:, 2] <= hi)]
        assert np.max(abs(near[:, 1])) * 2 == pytest.approx(item.diameter_mm)
        for part in growth:
            v = surface(item.key, part, coarse)[0] + part.center
            assert v[:, 2].min() * 1000 > hi


@pytest.mark.parametrize("item", ra.alternatives("sweet_corn"), ids=lambda s: s.key)
def test_corn_kernel_rows_reach_the_grip_in_both_camera_meshes(item):
    skin = item.build().parts[1]
    for coarse in (True, False):
        points = (surface(item.key, skin, coarse)[0] + skin.center) * 1000
        # Ignore the duplicated meridian at the end of this UV ring.
        ring = points[abs(points[:, 2] - item.grip_height_mm) < 1e-5][:-1]
        r = np.linalg.norm(ring[:, :2], axis=1)
        grooves = (r < np.roll(r, 1)) & (r <= np.roll(r, -1))
        assert np.count_nonzero(grooves) == item.ribs
        assert 0.95 < np.ptp(r) < 1.5


def test_bent_mango_exchange_keeps_the_sections_and_their_offsets(tmp_path):
    pytest.importorskip("robophysics")
    spec = ra.specimen_info("ataulfo")
    asset = spec.build()
    rings = spec.loft.coordinates(spec)
    for suffix in ("urdf", "sdf"):
        path = tmp_path / f"mango.{suffix}"
        ra.export(asset, path)
        tree = ET.parse(path)
        for tag in ("visual", "collision"):
            boxes = tree.findall(f".//{tag}")
            assert len(boxes) == len(rings) - 1
            for i, box in enumerate(boxes):
                if suffix == "urdf":
                    pos = box.find("origin").get("xyz")
                    size = box.find("geometry/box").get("size")
                else:
                    pos = box.findtext("pose")
                    size = box.findtext("geometry/box/size")
                center = np.fromstring(pos, sep=" ")[:3]
                half = np.fromstring(size, sep=" ") / 2
                section = rings[i : i + 2]
                np.testing.assert_allclose(center - half, section.min(axis=(0, 1)), atol=1e-10)
                np.testing.assert_allclose(center + half, section.max(axis=(0, 1)), atol=1e-10)

    path = tmp_path / "mango.xml"
    ra.export(asset, path)
    tree = ET.parse(path)
    assert tree.find("asset/mesh[@name='surface_skin']") is not None
    convex = [g.get("mesh") for g in tree.findall(".//geom") if g.get("contype") != "0"]
    assert convex == ["convex_0", "convex_1", "convex_2"]


def test_market_model_uses_the_same_pepper_in_and_out_of_a_kitchen():
    key = "green_bell"
    assert ra.model_info("bell_pepper") == ra.model_info("pbr_bell_pepper")
    assert ra.variants_for("bell_pepper") == ra.variants_for("pbr_bell_pepper")
    assert ra.variants_for("bell_pepper", grasp_mm=(81, 85)) == (key,)
    original = ra.load("pbr_bell_pepper", fidelity="L1")
    assert not original.specimen
    kitchen = ra.kitchen_recipe(404750, stock="produce", density="cluttered")
    slot = "wash_sink_1"
    assert ra.kitchen_options(**kitchen)[slot]["installed"] == original.name
    pinned = ra.swap_specimen(kitchen, key, slot=slot)
    assert pinned == {**kitchen, "produce": {slot: key}}
    asset = next(p.asset for p in ra.kitchen(**pinned).places if p.name == slot)
    assert asset == ra.load_variant("bell_pepper", key)
    assert asset.name == original.name
    assert ra.load(original.name, fidelity="L1") == original
    with pytest.raises(ValueError):
        ra.load_variant("bell_pepper", "green_apple")


def test_playback_moves_the_skin_calyx_and_stem_of_only_the_selected_tomato():
    pytest.importorskip("robophysics")
    rg = pytest.importorskip("robographics")
    places = [
        ra.Place("first", ra.specimen_info("vine").build()),
        ra.Place("second", ra.specimen_info("roma").build(), (0.1, 0.1, 0)),
    ]
    view = ra.Visuals(places)
    assert set(view.labels) == {"first.body", "second.body"}
    assert view.labels["first.body"] != view.labels["second.body"]
    batch = rg.WorldBatch([view.scene])
    world = ra.make_world(places)
    start = world.observe()
    view.update(world, start)
    baseline = batch.transforms()
    key = world.key("first.body", "position")
    moved = {**start, key: start[key] + [0.02, 0, 0.1]}
    view.update_placements(world, ("first",), moved)
    shifts = (batch.transforms() - baseline)[:, :3, 3]
    np.testing.assert_allclose(shifts, [[0.02, 0, 0.1]] * 3 + [[0, 0, 0]], atol=1e-7)


@pytest.mark.parametrize("mapped", [True, False])
def test_skin_camera_negotiates_supported_material_maps(mapped, monkeypatch):
    """An older camera package still receives the previous mesh and textures."""
    import sys
    from types import SimpleNamespace

    from roboassets.surface_maps import camera_surface

    def mesh(p, f, n, **maps):
        return maps

    if mapped:
        mesh.supports_normal_maps = True
    camera = SimpleNamespace(Mesh=mesh, Material=lambda color, gloss: gloss)
    monkeypatch.setitem(sys.modules, "robographics", camera)
    item = ra.specimen_info("persian")
    part = next(p for p in item.build().parts if p.name == "skin")
    _, _, _, uv, (color, normal, roughness) = surface(item.key, part)
    assert normal is not None and np.ptp(normal[..., 0]) > 0
    maps, gloss = camera_surface.__wrapped__(item.key, part, False)
    np.testing.assert_array_equal(maps["texture"], color)
    np.testing.assert_array_equal(maps["metallic_roughness"], roughness)
    np.testing.assert_allclose(maps["uv"], np.column_stack([uv[:, 0], 1 - uv[:, 1]]))
    assert gloss == pytest.approx(part.finish.roughness / 0.8)
    if mapped:
        np.testing.assert_array_equal(maps["normal_map"], normal)
    else:
        assert "normal_map" not in maps


def test_studio_artifacts():
    info = json.loads((STUDIO / "data/produce.json").read_text())
    assert info["slots"] == {
        k: [row.key for row in slot_choices(ra.load(k, fidelity="L1"))] for k in _FAMILY
    }
    for row in _ITEMS:
        spec = info["items"][row.key]
        assert row.metadata().items() <= spec.items()
        for ext, expected in spec["sha256"].items():
            data = (STUDIO / f"public/produce/{row.key}.{ext}").read_bytes()
            assert sha256(data).hexdigest() == expected
            if ext == "ggg":
                assert ra.ggg.loads(data) == row.build()
        for suffix in ("", "-top"):
            assert (STUDIO / f"public/produce/{row.key}{suffix}.webp").read_bytes()[:4] == b"RIFF"


def test_single_food_export_preserves_other_releases(tmp_path, monkeypatch):
    from examples import export_fresh

    # Simulate a previous release from another exporter. Only the selected
    # food can acquire new download bytes and hashes.
    apple = ra.specimen_info("gala")
    lime = ra.specimen_info("persian")
    monkeypatch.setattr(export_fresh, "_ITEMS", (apple, lime))
    folder = tmp_path / "public"
    index = tmp_path / "index.json"
    assert export_fresh.build(folder, index) == 2
    original = json.loads(index.read_bytes())
    original["slots"] = dict(reversed(original["slots"].items()))
    pinned = folder / "persian.glb"
    pinned.write_bytes(b"prior release")
    original["items"]["persian"]["sha256"]["glb"] = sha256(pinned.read_bytes()).hexdigest()
    index.write_text(json.dumps(original))
    (folder / "gala.glb").unlink()
    assert export_fresh.build(folder, index, food="apple") == 1
    assert json.loads(index.read_bytes()) == original
    assert list(json.loads(index.read_bytes())["items"]) == ["gala", "persian"]
    assert list(json.loads(index.read_bytes())["slots"]) == list(original["slots"])
    assert pinned.read_bytes() == b"prior release"
    # A new family can be added without rewriting existing families.
    del original["slots"]["apple"]
    index.write_text(json.dumps(original))
    assert export_fresh.build(folder, index, food="apple") == 1
    assert json.loads(index.read_bytes())["slots"]["apple"]
    assert pinned.read_bytes() == b"prior release"
    with pytest.raises(ValueError, match="Unknown whole food"):
        export_fresh.build(folder, index, food="gala")
    pinned.write_bytes(b"untracked change")
    with pytest.raises(ValueError, match="persian.glb"):
        export_fresh.build(folder, index, food="apple")


def test_variety_review_matches_downloads_and_reference_images():
    reviews = STUDIO.parent / "docs/reviews"
    rows = []
    for records, references in (
        ("tomatoes", "tomato-photos"),
        ("varieties", "variety-photos"),
        ("market-produce", "market-photos"),
        ("fresh-stock", "fresh-stock-photos"),
    ):
        with (reviews / f"{references}.csv").open() as stream:
            photos = list(csv.DictReader(stream))
        with (reviews / f"{records}.csv").open() as stream:
            group = list(csv.DictReader(stream))
        ids = {photo["id"] for photo in photos}
        assert len(ids) == len(photos)
        assert ids == {ref for row in group for ref in row["photos"].split()}
        for image in photos:
            assert len(bytes.fromhex(image["sha256"])) == 32
            assert image["page"].startswith("https://")
            if "url" in image:
                assert image["url"].startswith("https://")
        rows.extend(group)

    assert sorted(row["key"] for row in rows) == sorted(s.key for s in _ITEMS)
    for food in {s.food for s in _ITEMS}:
        gallery = reviews.parent / "fresh.webp" if food == "tomato" else reviews / f"{food}.webp"
        assert gallery.read_bytes()[:4] == b"RIFF"
    for row in rows:
        sample = ra.specimen_info(row["key"])
        assert row["food"] == sample.food
        assert row["shape"] == sample.shape
        assert row["color"] == sample.color
        assert int(row["diameter_mm"]) == sample.diameter_mm
        assert int(row["height_mm"]) == sample.size_mm[2]
        if "model" in row:
            assert row["model"] == sample.model
            assert (int(row["x_mm"]), int(row["y_mm"])) == sample.size_mm[:2]
        assert int(row["mass_g"]) == sample.mass_g
        assert int(row["grip_span_mm"]) == sample.diameter_mm
        assert float(row["grip_height_mm"]) == pytest.approx(sample.grip_height_mm)
        assert row["photos"] and row["visual_review"]
        assert row["grip_85mm"] == ("blocked" if sample.diameter_mm > 85 else "released")
        assert row["review_notes"] and float(row["skin_cm3"]) > 0
        for suffix, column in [
            (".ggg", "ggg"),
            (".glb", "glb"),
            (".webp", "side"),
            ("-top.webp", "top"),
        ]:
            data = (STUDIO / "public/produce" / (sample.key + suffix)).read_bytes()
            assert sha256(data).hexdigest() == row[column + "_sha256"]


def test_full_size_specimens_touch_the_named_support_in_their_studio_kitchens():
    kitchens = json.loads((STUDIO / "data/produce-kitchens.json").read_text())
    assert set(kitchens) == {item.food for item in _ITEMS}
    plans = [ra.kitchen_recipe(row["seed"]) for row in kitchens.values()]
    templates = {template for template, _ in ORDER}
    assert len({row["template"] for row in plans}) == min(len(templates), len(plans))
    assert len({(row["template"], row["size"]) for row in plans}) == min(len(ORDER), len(plans))
    excluded = []
    for food, recipe in kitchens.items():
        slot = recipe.pop("slot")
        if recipe.pop("swap"):
            recipe["swaps"] = {slot: ra.models_for(food)[0]}
        options = ra.kitchen_options(**recipe)[slot]
        parent, surface_name = options["support"]
        for sample in ra.alternatives(food):
            if not any(row["key"] == sample.key for row in options["specimens"]):
                excluded.append(sample.key)
                continue
            room = ra.kitchen(**recipe, produce={slot: sample.key})
            places = {p.name: p for p in room.places}
            support = places[parent]
            top = next(part for part in support.asset.parts if part.name == surface_name)
            height = support.center[2] + top.center[2] + top.half[2]
            obj = places[slot]
            assert obj.asset.specimen == sample.key
            # Use the actual visible vertices. A protruding root or short body
            # can pass a check that only compares the proxy bounding boxes.
            points = np.vstack(
                [surface(sample.key, part)[0] + part.center for part in obj.asset.parts[1:]]
            )
            world = points @ obj.root[:3, :3].T + obj.center
            assert world[:, 2].min() == pytest.approx(height, abs=1e-6), sample.key
            assert np.ptp(world[:, 2]) * 1000 == pytest.approx(sample.size_mm[2], abs=0.001)
            for site in obj.interaction_points().values():
                assert np.linalg.norm(world - site, axis=1).min() < 1e-7, sample.key
    assert excluded == ["beefsteak"]


def test_kitchen_choices_and_validation():
    r = ra.kitchen_recipe(
        706812,
        template="townhouse_bar",
        size="standard",
        stock="breakfast",
        density="tidy",
        household=87,
        placement=19,
        produce=True,
    )
    room = ra.kitchen(**r)
    assert room.recipe() == r
    assert ra.kitchen(**json.loads(json.dumps(r))).places == room.places
    assert room.produce["tomato"] == "vine"
    changed = dict(r["produce"], tomato="roma")
    assert ra.kitchen(**{**r, "produce": changed}).produce == changed
    for invalid in (
        {"tomato": "eureka"},
        {"tomato": "beefsteak"},
        {"tomato": "missing"},
        {"unknown": "roma"},
        {"sink": "honey"},
        {"tomato": None},
        "true",
        1,
    ):
        with pytest.raises(ValueError):
            ra.kitchen(**{**r, "produce": invalid})


@pytest.mark.parametrize("size", SIZES)
def test_size_override_uses_the_installed_household(size):
    recipe = ra.kitchen_recipe(302 * 751, template="split_level", size=size, produce=True)
    assert ra.kitchen(**recipe).recipe() == recipe
    plain = ra.kitchen(**{**recipe, "produce": None})
    assert set(recipe["produce"]) == {p.name for p in plain.places if slot_choices(p.asset)}


def test_stock_substitution_stays_inside_each_slot():
    for i, (template, size) in enumerate(ORDER):
        seed = plan_seed(i, (i * 37) % 256)
        options = {
            "template": template,
            "size": SIZES[size],
            "density": "cluttered",
            "stock": "produce",
        }
        plain = ra.kitchen(seed, **options)
        fresh = ra.kitchen(seed, **options, produce=True)
        assert "produce" not in plain.recipe()
        assert fresh.produce
        for a, b in zip(plain.places, fresh.places, strict=True):
            if a.name in fresh.produce:
                assert a.name == b.name and a.asset.name == b.asset.name
                assert a.center == b.center and a.yaw == b.yaw
                assert np.all(a.bounds[0] <= b.bounds[0] + 1e-9)
                assert np.all(a.bounds[1] >= b.bounds[1] - 1e-9)
                assert a.bounds[0, 2] == pytest.approx(b.bounds[0, 2])
            else:
                assert a == b


@pytest.mark.parametrize(
    "item",
    _ITEMS,
    ids=lambda s: s.key,
)
def test_whole_fruit_surface_and_guided_grasp(item):
    asset = item.build()
    for part in asset.parts[1:]:
        for coarse in (True, False):
            xyz, faces, normals, _, _ = surface(item.key, part, coarse)
            # A tightly curled tip can turn back through the blade. Both
            # camera meshes must keep the authored outward orientation.
            a, b, c = np.moveaxis(xyz[faces], 1, 0)
            outward = np.cross(b - a, c - a)
            assert np.all((outward * normals[faces].mean(axis=1)).sum(axis=1) > 0)
            assert np.all(np.abs(xyz) <= part.half + 1e-9)
    grip = ra.ParallelGrip().bind(asset)
    assert grip.span * 1000 == pytest.approx(item.diameter_mm)
    assert grip.left[2] * 1000 == pytest.approx(item.grip_height_mm)
    frames = grip.cycle()
    if item.diameter_mm > 85:
        assert all(frame.state == "blocked" and frame.height == 0 for frame in frames)
        assert grip.reset() == frames[0]
        # Leave 5 mm of approach clearance on either side. Only change
        # opening, so the wider trial must still carry the declared mass.
        grip = ra.ParallelGrip(opening=grip.span + 0.01).bind(asset)
        frames = grip.cycle()
    assert frames[280].state == "holding"
    assert frames[280].height == pytest.approx(0.08)
    assert frames[-1].state == "released" and frames[-1].height == 0
    assert grip.reset() == frames[0]


@pytest.mark.parametrize("specimen", ra.alternatives("tomato"), ids=lambda entry: entry.key)
def test_tomato_contact_follows_the_equator_and_replays_earlier_polygons(specimen):
    asset = specimen.build()
    assert asset.radial.sides == 32
    error_mm = specimen.diameter_mm / 2 * (1 - np.cos(np.pi / asset.radial.sides))
    assert error_mm < 0.224
    old = replace(asset, radial=replace(asset.radial, sides=16))
    data = ra.ggg.dumps(old, inline=True)
    assert ra.ggg.loads(data) == old
    with pytest.raises(ValueError, match="Specimen"):
        replace(asset, radial=replace(asset.radial, sides=12))
