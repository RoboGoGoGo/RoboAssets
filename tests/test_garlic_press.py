"""KONCIS free tool, hinged linkage and measured pre-crushed garlic replay."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import koncis_press as press
from roboassets.collection.tool_contact import _faces
from roboassets.model_info import item_info

KEY = press.KONCIS
STUDIO = Path(__file__).parents[1] / "studio"


def test_select_by_use_and_hold_across_both_tubes():
    asset = ra.load_variant("garlic_press", KEY, fidelity="L1")
    assert asset.movable and asset.compound
    info = ra.model_info("garlic_press", variant=KEY)
    assert info["size_mm"] == pytest.approx([51.09, 159.57, 31.92], abs=0.01)
    assert info["mass_g"] == 122 and info["mass_source"] == "estimated"
    assert info["die"] == {
        "hole_count": 52,
        "inside_mm": 27.72,
        "bore_mm": 1.96,
        "thickness_mm": 0.92,
    }
    assert info["mechanism"]["withdrawal_deg"] == 158
    assert info["mechanism"]["basket_travel_mm"] == 54
    assert KEY in ra.variants_for("garlic_press", interaction="press", grasp_mm=(41, 45))
    assert KEY not in ra.variants_for("garlic_press", max_mass_g=121)
    assert KEY not in ra.variants_for("garlic_press", grasp_mm=(0, 44))
    assert asset.sites[0].part != asset.sites[1].part
    grip = ra.ParallelGrip().bind(asset)
    assert grip.span == pytest.approx(0.044027, abs=1e-6)
    assert grip.cycle()[280].height == pytest.approx(0.08, abs=0.0001)

    resized = item_info(ra.customize(asset, scale=1.25))
    assert resized["die"]["bore_mm"] == 2.45
    assert "press" not in resized["interactions"] and "mechanism" not in resized


def test_strainer_has_52_through_holes_and_solid_webs():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("rtree")
    members = [tm.Trimesh(*mesh, process=False) for _, _, mesh in press.surfaces()]
    assert all(m.is_volume for m in members)
    assert sum(m.volume for m in members) * 0.0079 == pytest.approx(122, abs=0.5)
    patches = [p for p, i in press.sections() if i == 7]
    offsets = np.cumsum([0, *map(len, patches)])[:-1]
    indices = [_faces(len(p) // 2) + i for p, i in zip(patches, offsets, strict=True)]
    contacts = tm.Trimesh(np.vstack(patches), np.vstack(indices), process=False)
    ports = press.outlets() + [press.CY, 0]
    start = press._yz(press.FRONT - 0.9, ports)
    through = np.tile([1.0, 0, 0], (len(ports), 1))
    for m in members[7], contacts:
        assert not m.ray.intersects_any(start, through).any()
        assert m.ray.intersects_any(start + [0, 1.25, 0], through).all()
        middle = press._yz(press.FRONT + 0.46, ports)
        assert tm.proximity.closest_point(m, middle)[1].min() > 0.88


def test_moving_piston_clears_the_rim_even_at_the_start_of_withdrawal():
    tm = pytest.importorskip("trimesh")
    pytest.importorskip("fcl")
    # The worst collision with the basket was partway through extraction.
    basket = tm.collision.CollisionManager()
    basket.add_object("basket", tm.Trimesh(*press.surfaces()[7][2], process=False))
    plate = tm.Trimesh(*press.surfaces()[16][2], process=False)
    for angle, distances in [(q, [0]) for q in np.linspace(0, press.TRAVEL, 41)] + [
        (press.REMOVE_AT, np.linspace(0, 54, 55)),
        (press.TRAVEL, np.linspace(0, 54, 12)),
    ]:
        rot, shift = press.pose("piston", angle)
        transform = np.eye(4)
        transform[:3, :3] = rot
        for slide in distances:
            transform[:3, 3] = shift - [slide, 0, 0]
            assert basket.min_distance_single(plate, transform) > 0.24
    with pytest.raises(ValueError, match="Open"):
        press.coordinates(np.deg2rad(155), 0.013)


def test_native_drive_both_ways_and_reset():
    pytest.importorskip("robophysics")
    a = ra.load_variant("garlic_press", KEY, fidelity="L2")
    assert not a.movable
    with pytest.raises(ValueError, match="linkage"):
        replace(a, joints=(replace(a.joints[0], travel=1.0), *a.joints[1:]))
    w = ra.make_world([ra.Place("press", a, (0.07, -0.1, 0.1), yaw=0.28)])

    def pose(s):
        return [s[w.key("press." + j.name, "q")] for j in a.joints]

    def drive(torque, force, steps):
        s = w.step(
            {
                w.key("press.lever", "effort"): torque,
                w.key("press.basket", "effort"): force,
            },
            steps=steps,
        )
        return pose(s)

    assert drive(0, 2, 4) == [0, 0, 0]
    assert drive(0.23, 0, 78) == pytest.approx([press.TRAVEL, press.SWIVEL, 0])
    assert drive(0, 1.5, 17) == pytest.approx([press.TRAVEL, press.SWIVEL, press.REMOVAL])
    limit = press.REMOVE_AT
    assert drive(-0.23, 0, 42) == pytest.approx(
        [limit, limit * press.SWIVEL / press.TRAVEL, press.REMOVAL]
    )
    assert drive(0, -1.5, 17)[2] == pytest.approx(0)
    assert drive(-0.23, 0, 78) == pytest.approx([0, 0, 0])
    drive(0.23, 0, 40)
    assert pose(w.reset()) == [0, 0, 0]


def test_local_contact_velocity_at_a_moving_pin():
    fixture = pytest.importorskip("robophysics.fixture")
    root = ra.Place("press", press.press_rig(), (0.07, -0.1, 0.1), yaw=0.28).root
    j = press.linkage()[1]
    a = root[:3, :3] @ j.handle + root[:3, 3]
    probe = fixture.Fixture(
        [fixture.Fixed(a, radius=0.003)],
        [0.012],
        root[:3, :3] @ j.axis,
        [0, j.travel],
        pivot=root[:3, :3] @ j.pivot + root[:3, 3],
    )
    press.guide_fixture(probe, root)

    def position(q):
        t, r = probe.transform(q)
        return r @ a + t

    for q in np.linspace(0.01, press.SWIVEL - 0.01, 18):
        probe.q = q
        dx = (position(q + 1e-7) - position(q - 1e-7)) / 2e-7
        np.testing.assert_allclose(probe.jacobian(position(q)), dx, atol=1e-6)


@pytest.mark.parametrize("extension", ["xml", "sdf", "urdf", "usda"])
def test_nested_export(tmp_path, extension):
    if extension == "usda":
        pytest.importorskip("pxr")
    rig = press.press_rig()
    path = tmp_path / ("press." + extension)
    report = ra.export(rig, path)
    assert ra.import_asset(path) == rig
    assert any("controller" in s for s in report.losses)
    if extension == "xml":
        markup = ET.parse(path)
        assert len(markup.findall(".//geom[@group='3']")) == 823
        assert markup.find(".//body[@name='lever']/body[@name='piston']") is not None
    elif extension == "urdf":
        assert ET.parse(path).find(".//joint[@name='piston']/parent").get("link") == "lever"


def test_replay_matches_the_shipped_mechanism_and_displaced_volume():
    raw = (STUDIO / "public/tools" / (KEY + ".ggg")).read_bytes()
    data = json.loads((STUDIO / "data/press-tests.json").read_text())[KEY]
    assert ra.ggg.loads(raw) == ra.load(KEY, fidelity="L2")
    assert data["sha256"] == hashlib.sha256(raw).hexdigest()
    assert len(data["paste"]["holes"]) == 52
    assert data["paste"]["retained"] == pytest.approx(143.138, abs=0.001)
    expected = np.array(data["samples"])
    assert expected.shape == (281, 6)
    assert expected[:, -1].min() == 0 and np.all(np.diff(expected[:, -1]) >= 0)
    assert expected[-1, -1] == pytest.approx(2124.55, abs=0.01)
    assert expected[-1, 2] == pytest.approx(0.054, abs=2e-6)
    assert max(expected[expected[:, 0] < press.REMOVE_AT, 2]) < 1e-6
    pytest.importorskip("mujoco")
    from examples import guide_press

    _, error, samples, _, held = guide_press.review()
    assert max(error.values()) < 0.0001
    assert held == pytest.approx(data["paste"]["retained"])
    np.testing.assert_allclose(samples, expected, atol=1e-4)
