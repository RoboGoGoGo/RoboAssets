import json
from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra


@pytest.mark.parametrize("name", ra.REFERENCES)
def test_reference_objects(name):
    model = ra.reference(name)
    assert model.sites and model.affordances()
    assert ra.Asset.loads(model.dumps()) == model
    assert ra.Asset.loads(ra.customize(model, scale=0.9).dumps()) == ra.customize(model, scale=0.9)
    p = ra.Place("a", model, (0.2, -0.3, 0.4), yaw=0.83)
    initial = p.interaction_points()
    assert set(initial) == {s.name for s in model.sites}
    pytest.importorskip("robophysics")
    if model.fidelity == "L3":
        assert ra.deformable(p) is not None
        return
    w = ra.make_world([p], dt=0.002)
    for key, point in p.interaction_points(w).items():
        np.testing.assert_allclose(point, initial[key], atol=1e-9)
    w.step(steps=3)
    w.reset()
    assert p.state(w)


def test_labels_persistence_and_validation():
    m = ra.reference("milk_carton", language="es", texts={"label": "LECHE"})
    assert m.markings[0].text == "LECHE" and m.markings[0].language == "es"
    assert m.parts == ra.reference("milk_carton").parts
    spec = json.loads(m.dumps())
    assert spec["schema"] == "roboassets/5"
    spec["schema"] = "roboassets/4"
    with pytest.raises(ValueError):
        ra.Asset.loads(json.dumps(spec))
    with pytest.raises(ValueError):
        replace(m, markings=(ra.Marking("sample", "missing", "milk"),))
    with pytest.raises(ValueError):
        replace(m, sites=m.sites * 2)
    with pytest.raises(ValueError):
        ra.reference("door", texts={"wrong": "AB"})
    with pytest.raises(ValueError):
        ra.Marking("test", "panel", "AB", size=(1.2, 0.3))
    with pytest.raises(ValueError):
        ra.Site("bad", "panel", ("open",), (1, 2, 3))


def test_label_masks_and_pixels():
    pytest.importorskip("PIL")
    pytest.importorskip("robographics")
    pytest.importorskip("robophysics")
    from roboassets.printing import texture

    p = ra.Place("box", ra.reference("water_bottle"))
    v = ra.Visuals([p])
    ident = v.labels["box.print.label"]
    from types import SimpleNamespace

    raster = np.zeros((11, 9), int)
    assert not v.annotations(SimpleNamespace(instance=raster))
    raster[2:9, 3:7] = ident
    region = v.annotations(SimpleNamespace(instance=raster))["box.print.label"]
    assert region["box"] == [3, 2, 7, 9] and region["pixels"] == 28
    m = p.asset.markings[0]
    assert not np.array_equal(texture(m, 1), texture(m, 1, wear=0.9, seed=17))
    assert not ra.Visuals([p], label_resolution=0).markings
    far = ra.Visuals([p], background=("box",))
    assert not far.markings
    assert far.scene.triangle_count < v.scene.triangle_count
    with pytest.raises(ValueError):
        ra.Visuals([p], background=("missing",))


def test_microwave_and_display():
    pytest.importorskip("robophysics")
    m = ra.Device("microwave")
    m.press("1", force=0.001)
    assert m.remaining == 0
    m.press("1")
    assert m.snapshot().asset.markings[0].text == "00:01"
    assert m.press("GO")["load.current"] > 0
    assert m.step({"door": 4}, steps=100)["load.current"] == 0
    assert not m.running
    m.reset()
    assert m.screen == "00:00"
    m.press("1")
    m.press("GO")
    state = m.step(steps=550)
    assert m.remaining == 0 and not m.running and state["load.current"] == 0
    assert state["inside.temperature"] > 293.15


def test_typing_and_touch():
    pytest.importorskip("robophysics")
    k = ra.Device("keyboard")
    k.press("A")
    k.press("space")
    k.press("key_3_0")
    k.press("B")
    assert k.text == "a B"
    p = ra.Device("smartphone")
    p.touch(0.45, 0.94)
    assert p.touch(0.4, 0.44).startswith("Messages")
    assert "Messages" in p.snapshot().asset.markings[0].text


def test_latched_door_and_site_tracking():
    pytest.importorskip("robophysics")
    p = ra.Place("d", ra.reference("door"), yaw=0.45)
    w = ra.make_world([p])
    before = p.interaction_points()
    w.step({w.key("d.door", "effort"): 18}, steps=20)
    assert p.state(w)["door.q"] == 0
    w.step({w.key("d.release", "effort"): 20}, steps=80)
    assert p.state(w)["door.q"] > 0.05
    assert np.linalg.norm(before["panel"] - p.interaction_points(w)["panel"]) > 0.02


@pytest.mark.parametrize("name", ["frying_pan", "mug"])
def test_handles_affect_mass_and_keep_interior_open(name):
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame

    a = ra.reference(name)
    assert body_frame(a)[0][0, 3] > 0
    assert ra.reference(name, fidelity="L3").radial.capacity > 0
    p = ra.Place("v", a)
    ball = ra.Place("ball", ra.load("table_tennis_ball"), (0, 0, 0.13))
    w = ra.make_world([p, ball], dt=0.002)
    s = w.step(steps=145)
    assert s[w.key("ball.body", "position")][2] == pytest.approx(
        a.radial.sections[0][0] + 0.02, abs=0.001
    )


def test_reference_index():
    assert len(set(ra.REFERENCES)) == len(ra.REFERENCES) >= 200
    assert ra.references() == ra.REFERENCES
    for name in ra.REFERENCES:
        model = ra.reference(name)
        assert name in ra.references(fidelity=model.fidelity, printed=bool(model.markings))
        assert all(name in ra.references(action=action) for action in model.affordances())


def test_task_controls_and_sites():
    pytest.importorskip("robophysics")
    button = ra.Device("doorbell_button", texts={"label": "RING"})
    assert button.step({"control": 24}, steps=60)["load.current"] > 0
    assert button.step({"control": 0}, steps=120)["load.current"] == 0
    safe = ra.Device("key_safe")
    assert safe.step({"door": 3}, steps=20)["door.q"] == 0
    before = safe.place.interaction_points(safe.world)
    assert safe.step({"release": 24}, steps=80)["door.q"] > 0.02
    assert np.linalg.norm(safe.place.interaction_points(safe.world)["door"] - before["door"]) > 0.01
    safe.reset()
    assert safe.place.state(safe.world)["door.q"] == 0
