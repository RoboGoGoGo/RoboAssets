import json

import numpy as np
import pytest

import roboassets as ra
from roboassets.catalog import STEEL


def test_schema():
    for asset in [
        ra.table(),
        ra.storage(),
        ra.storage(drawers=4),
        ra.storage(appliance=True, finish=STEEL, height=2),
        *(ra.item(n) for n in ("carton", "can", "cup", "plate", "fruit", "bottle")),
    ]:
        assert ra.Asset.loads(asset.dumps()) == asset
        assert np.all(np.ptp(asset.bounds, axis=0) > 0)
        assert asset.bounds[0, 2] == pytest.approx(0, abs=0.001)
    raw = json.loads(ra.storage().dumps())
    raw["asset"]["joints"][0]["handle"] = [4, 4, 4]
    with pytest.raises(ValueError):
        ra.Asset.loads(json.dumps(raw))
    for build in (
        lambda: ra.storage(drawers=10),
        lambda: ra.item("other"),
        lambda: ra.Part("x", (0, 0, 0), (-1,), STEEL),
    ):
        with pytest.raises(ValueError):
            build()


def test_limits_and_render_binding():
    pytest.importorskip("robophysics")
    pytest.importorskip("robographics")
    for model in (ra.storage(), ra.storage(drawers=3)):
        joint = model.joints[0]
        unit = ra.Place("fixture", model, (0.3, 0.1, 0), 0.4)
        places = [unit]
        world = ra.make_world(places)
        visual = ra.Visuals(places)
        name = "fixture." + joint.name
        action = world.key(name, "effort")
        state = world.step({action: 30.0}, steps=110)
        q = state[world.key(name, "q")]
        assert q == pytest.approx(joint.travel)
        visual.update(world, state)
        poses = [matrix[:3, 3] for matrix, _ in visual._groups[name]]
        assert min(np.linalg.norm(x - unit.handle(joint.name, q)) for x in poses) < 1e-7
        assert world.step({action: -30.0}, steps=140)[world.key(name, "q")] == pytest.approx(
            0, abs=1e-8
        )
        world.reset()
        assert world.time == 0


def test_free_body_settles_on_support():
    pytest.importorskip("robophysics")
    w = ra.make_world(
        [ra.Place("bench", ra.table()), ra.Place("citrus", ra.item("fruit"), (0, 0, 0.95))]
    )
    state = w.step(steps=100)
    assert state[w.key("citrus.body", "position")][2] == pytest.approx(0.801, abs=1e-4)
    assert np.linalg.norm(state[w.key("citrus.body", "velocity")]) < 1e-4
    assert w.contacts


def test_shared_geometry():
    pytest.importorskip("robographics")
    a = ra.storage()
    v = ra.Visuals([ra.Place("left", a), ra.Place("right", a, (1, 0, 0))])
    assert len(set(v.labels.values())) == 4
    assert v.scene.mesh_count <= len(a.parts)
