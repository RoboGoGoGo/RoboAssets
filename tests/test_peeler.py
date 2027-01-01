"""VARDAGEN. The visible parts are identical for a free grip and a guided draw."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.peeler import ANGLE, VARDAGEN
from roboassets.collection.tool_contact import contact_mesh, shells
from roboassets.exchange import _glb

STUDIO = Path(__file__).parents[1] / "studio"


def replay():
    return json.loads((STUDIO / "data/peel-tests.json").read_bytes())[VARDAGEN]


def test_free_peeler_and_fixed_grip_share_the_same_pressings():
    pytest.importorskip("trimesh")
    free = ra.simulation_asset(VARDAGEN)
    rig = ra.load(VARDAGEN, fidelity="L2")
    assert free.movable and free.compound and not free.joints
    assert not rig.movable and rig.fidelity == "L2"
    assert _glb(free) == _glb(rig)
    info = ra.model_info(VARDAGEN)
    assert info["object_type"] == "peeler"
    assert info["size_mm"] == [27.32, 180.0, 16.9] and info["mass_g"] == 26
    assert info["blade"]["slot_mm"] == [4.98, 50.0]
    assert ra.ParallelGrip().bind(ra.surface_grasp(VARDAGEN)).span == pytest.approx(
        0.02284, abs=0.000001
    )
    points = ra.Place("tool", rig).interaction_points()
    np.testing.assert_allclose(points["edge"] * 1000, info["blade"]["center_mm"])
    np.testing.assert_allclose(points["tip"] * 1000, [0, 90, 5.84])
    j = rig.joints[0]
    assert j.name == "swivel" and not j.spring and j.travel == ANGLE
    np.testing.assert_allclose(info["mechanism"]["pivot_mm"], np.array(j.pivot) * 1000)
    assert rig == ra.ggg.loads(ra.ggg.dumps(rig, inline=True))
    raw = (STUDIO / "public/tools" / (VARDAGEN + ".ggg")).read_bytes()
    data = replay()
    assert data["sha256"] == hashlib.sha256(raw).hexdigest() and ra.ggg.loads(raw) == rig
    assert data["swivel"] == {
        "name": j.name,
        "axis": list(j.axis),
        "pivot": list(j.pivot),
        "travel": j.travel,
        "members": ["sculpt_1", "sculpt_2"],
    }
    assert (
        data["surface"]
        == hashlib.sha256(_glb(ra.load_variant("potato", data["potato"]))).hexdigest()
    )


def test_pierced_bearings_and_slotted_blade():
    pytest.importorskip("fcl")
    tm = pytest.importorskip("trimesh")
    rig = ra.load(VARDAGEN, fidelity="L2")
    meshes = shells(rig)
    visible = []
    for p in rig.parts:
        if p.visible:
            v, f, *_ = meshes[p.name]
            visible.append(tm.Trimesh(v + p.center, f, process=False))
    handle, pin, blade = visible
    assert all(m.is_volume for m in visible)
    assert [m.euler_number for m in visible] == [-4, 2, 0]
    pivot = tm.collision.CollisionManager()
    pivot.add_object("spindle", pin)
    assert pivot.in_collision_single(blade)
    fixed = tm.collision.CollisionManager()
    fixed.add_object("handle", handle)
    for angle in np.linspace(0, ANGLE, 51):
        transform = rig.joints[0].transform(angle)
        assert fixed.min_distance_single(pin, transform=transform) > 0.00025
        assert fixed.min_distance_single(blade, transform=transform) > 0.00072
    gauge = tm.creation.box([0.0047, 0.047, 0.016]).apply_translation([0, 0.05338, 0.00845])
    fixed = tm.collision.CollisionManager()
    fixed.add_object("blade", blade)
    assert fixed.min_distance_single(gauge) > 0.00013
    fixed.add_object("contacts", tm.Trimesh(*contact_mesh(VARDAGEN), process=False))
    assert fixed.min_distance_single(gauge) > 0.00013
    assert fixed.in_collision_single(gauge.apply_translation([0.0003, 0, 0]))


def test_native_spindle_stops_and_reset():
    pytest.importorskip("robophysics")
    rig = ra.load(VARDAGEN, fidelity="L2")
    w = ra.make_world([ra.Place("tool", rig, (0, 0, 0.05))], dt=0.0002)

    def advance(effort):
        return w.step({w.key("tool.swivel", "effort"): effort}, steps=350)[
            w.key("tool.swivel", "q")
        ]

    assert advance(0) == pytest.approx(0.0)
    assert 0 < advance(0.00003) < ANGLE
    assert advance(0.00012) == pytest.approx(ANGLE)
    assert advance(-0.00012) == pytest.approx(0.0)
    advance(0.00012)
    w.reset()
    assert advance(0) == pytest.approx(0.0)


@pytest.mark.parametrize("friction", [0.07, 0.17, 0.51])
def test_separated_skin_rides_up_the_rotating_blade(friction):
    pytest.importorskip("mujoco")
    from examples.guide_peel import simulate

    result = simulate(friction=friction)
    samples = np.asarray(result["samples"])
    assert samples.shape == (87, 36)
    assert result["penetrationMm"] < 0.05
    assert 0 < result["peakN"] < 0.15
    assert result["tipMm"] > 7.0
    assert samples[-1, 0] == pytest.approx(33.0, abs=0.01)
    assert samples[0, 2] - samples[-1, 2] > 0.25
    assert 0 < samples[:, 2].min() < samples[:, 2].max() < ANGLE
    assert samples[-1, 3] > 2.0
    if friction == 0.17:
        # Different hardware may resolve simultaneous contacts in a different order.
        saved = np.array(replay()["samples"])
        np.testing.assert_allclose(samples[:, 0], saved[:, 0], atol=0.03)
        np.testing.assert_allclose(samples[:, 2], saved[:, 2], atol=0.01)
        assert result["tipMm"] == pytest.approx(replay()["tipMm"], abs=0.3)
