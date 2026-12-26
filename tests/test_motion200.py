"""Exercise actual anchored links, including the storage space behind the fronts."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection import ACCESS200, ARTICULATED, MOTION200


@pytest.mark.parametrize("pack,total", [(MOTION200, 572), (ACCESS200, 726)])
def test_motion_coverage(pack, total):
    counts = [len(ra.load(name).joints) for name in pack]
    assert len(counts) == 200 and min(counts) >= 1
    assert sum(counts) == total


@pytest.mark.parametrize("name", ARTICULATED)
def test_independent_travel(name):
    unit = ra.Place("sample", ra.load(name))
    a = unit.asset
    assert not a.movable and a.joints
    assert set(ARTICULATED[name][2].mechanisms) == {
        "hinge" if j.pivot else "slide" for j in a.joints
    }
    for j in a.joints:
        # A full revolution returns to the start. Check the swept handle at
        # half travel too, and allow the short strokes of sewing controls.
        reach = max(
            np.linalg.norm(unit.handle(j.name, j.travel * f) - unit.handle(j.name))
            for f in (0.5, 1.0)
        )
        assert reach > (0.01 if name.endswith("_sewing_desk") else 0.04)
        moving = [p for p in a.parts if p.link == j.name and p.collision]
        other = [p for p in a.parts if p.link != j.name and p.collision]
        mc, mh, oc, oh = [
            np.asarray([getattr(p, k) for p in ps])
            for ps in (moving, other)
            for k in ("center", "half")
        ]
        for q in np.linspace(0, j.travel, 15):
            t = j.transform(q)
            r = t[:3, :3]
            dist = (mc @ r.T + t[:3, 3])[:, None] - oc
            # Every hinge is parallel to a coordinate axis. Both boxes share
            # that axis, so their face normals cover all separating axes.
            overlap = np.all(abs(dist) < (mh @ abs(r.T))[:, None] + oh - 1e-7, axis=2)
            overlap &= np.all(abs(dist @ r) < mh[:, None] + oh @ abs(r) - 1e-7, axis=2)
            assert not overlap.any(), (name, j.name, q)


@pytest.mark.parametrize("name", ARTICULATED)
def test_open_close_reset(name):
    pytest.importorskip("robophysics")
    unit = ra.Place("fixture", ra.simulation_asset(name))
    world = ra.make_world([unit])
    for direction in (1, -1):
        commands = {
            world.key("fixture." + j.name, "effort"): direction
            * (650 if j.name == "desktop_1" else 90)
            for j in unit.asset.joints
        }
        state = world.step(commands, steps=200)
        for j in unit.asset.joints:
            q = state[world.key("fixture." + j.name, "q")]
            assert q == pytest.approx(j.travel if direction == 1 else 0), (name, j.name, direction)
    world.step(dict.fromkeys(commands, 10), steps=5)
    world.reset()
    for j in unit.asset.joints:
        assert world.observe()[world.key("fixture." + j.name, "q")] == 0


def test_drawer_retains_payload():
    """Catch a falling ball, close the drawer and bring the ball back out."""
    pytest.importorskip("robophysics")
    chest = ra.Place("chest", ra.load("pbr_rast_compact"))
    ball = ra.Place("ball", ra.load("table_tennis_ball"), (0, -0.29, 1.75))
    world = ra.make_world([chest, ball], dt=0.002)
    drawer = chest.asset.joints[-1]
    floor = min(
        (p for p in chest.asset.parts if p.link == drawer.name and p.collision),
        key=lambda p: p.center[2],
    )
    effort = world.key("chest." + drawer.name, "effort")
    position = world.key("chest." + drawer.name, "q")
    # Reach the stop before impact and allow the ball to settle.
    world.step({effort: 60}, steps=150)
    for force, steps, target in [(0, 350, drawer.travel), (-6, 400, 0), (6, 400, drawer.travel)]:
        state = world.step({effort: force}, steps=steps)
        assert state[position] == pytest.approx(target)
        _, y, z = state[world.key("ball.body", "position")]
        assert abs(y + target - floor.center[1]) < floor.half[1] - 0.019
        assert z == pytest.approx(floor.center[2] + floor.half[2] + 0.02, abs=0.001)


@pytest.mark.parametrize("name", ["pbr_trofast_pine_six", "pbr_jonaxel_mesh_four"])
def test_top_bin_catches_and_returns_payload(name):
    """Drop a ball after the rim clears the frame, then close and retrieve it."""
    pytest.importorskip("robophysics")
    unit = ra.Place("fixture", ra.load(name))
    slide = unit.asset.joints[-1]
    floor = min(
        (p for p in unit.asset.parts if p.link == slide.name and p.collision),
        key=lambda p: p.center[2],
    )
    x, y, z = floor.center
    surface = z + floor.half[2]
    ball = ra.Place("ball", ra.load("table_tennis_ball"), (x, y - slide.travel, surface + 0.69))
    world = ra.make_world([unit, ball], dt=0.002)
    effort = world.key("fixture." + slide.name, "effort")
    position = world.key("fixture." + slide.name, "q")
    world.step({effort: 24}, steps=132)
    for force, steps, stop in [(0, 350, slide.travel), (-4, 550, 0), (4, 550, slide.travel)]:
        state = world.step({effort: force}, steps=steps)
        assert state[position] == pytest.approx(stop)
        bx, by, bz = state[world.key("ball.body", "position")]
        assert abs(bx - x) < floor.half[0] - 0.019
        assert abs(by + stop - y) < floor.half[1] - 0.019
        assert bz == pytest.approx(surface + 0.02, abs=0.001)


def test_desktop_carries_ball_in_both_directions():
    pytest.importorskip("robophysics")
    desk = ra.Place("desk", ra.load("pbr_bollsidan_lift"))
    (joint,) = desk.asset.joints
    weight = sum(p.mass for p in desk.asset.parts if p.link == joint.name) * 9.81
    ball = ra.Place("ball", ra.load("table_tennis_ball"), (0, 0, 0.72))
    world = ra.make_world([desk, ball], dt=0.002)
    effort = world.key("desk." + joint.name, "effort")
    position = world.key("desk." + joint.name, "q")
    # Let the ball land before applying an effort just above the moving weight.
    for force, steps, rise in [(0, 150, 0), (weight + 6, 790, 0.378), (weight - 3, 1350, 0)]:
        state = world.step({effort: force}, steps=steps)
        assert state[position] == pytest.approx(rise)
        assert state[world.key("ball.body", "position")] == pytest.approx(
            (0, 0, 0.671 + rise), abs=0.001
        )
