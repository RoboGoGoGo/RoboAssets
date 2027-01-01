"""Stamped cutlery shares one set of steel sections across models and kitchens."""

import json
from itertools import pairwise
from xml.etree import ElementTree as ET

import numpy as np
import pytest

import roboassets as ra
from roboassets import flatware
from roboassets.collection.tool_contact import TOOLS
from roboassets.exchange import portable_shapes


@pytest.mark.parametrize(
    "name,length,span,end",
    (("dinner_fork", 177.8, 6.96, "tines"), ("butter_spreader", 165.1, 5.96, "blade")),
)
def test_handle_sites_scale_and_lift(name, length, span, end):
    info = ra.model_info(name)
    assert info["size_mm"][1] == length
    assert info["mass_source"] == "estimated"
    assert info["grip_width_mm"] == span
    assert "grasp" in info["interactions"]
    assert "grasp" in next(e.interactions for e in ra.search() if e.name == name)
    for scale in (1.0, 1.27):
        ref = ra.customize(ra.reference(name), scale=scale)
        sites = ra.Place("tool", ref).interaction_points()
        assert set(sites) == {"grip", end, "grasp_left", "grasp_right"}
        assert sites[end][1] > sites["grip"][1]
        np.testing.assert_allclose(
            [sites["grasp_left"], sites["grasp_right"]],
            np.array(info["grip_points_mm"]) * scale / 1000,
            atol=6e-7 * scale,
        )
        assert len(flatware.shells(ref)) == len(ref.parts) - 1
        assert ra.ggg.loads(ra.ggg.dumps(ref, inline=True)) == ref

    for model in (ra.load(name), ra.simulation_asset(name), ra.reference(name)):
        if model.fidelity == "L1":
            assert model.compound
        trial = ra.ParallelGrip().bind(model)
        assert trial.span * 1000 == pytest.approx(span)
        assert trial.left[2] > 0.006
        frames = trial.cycle()
        assert frames[280].state == "holding" and frames[280].height == pytest.approx(0.08)
        assert frames[-1].state == "released" and frames[-1].height == 0
        assert trial.reset() == frames[0]
        blocked = ra.ParallelGrip(opening=trial.span - 0.0005).bind(model)
        assert all(frame.state == "blocked" for frame in blocked.cycle())


@pytest.mark.parametrize("name", flatware.PRESSED)
def test_closed_surfaces_and_contacts(name):
    tm = pytest.importorskip("trimesh")
    model = ra.reference(name)
    shells = flatware.shells(model)
    bodies = {}
    for part in model.parts:
        if not part.visible:
            continue
        v, f, n, _ = shells[part.name]
        np.testing.assert_allclose(np.linalg.norm(n, axis=1), 1)
        mesh = tm.Trimesh(v + part.center, f, process=False)
        assert mesh.is_volume and mesh.area_faces.min() > 0
        bodies[part.name] = mesh
    metal = tm.util.concatenate(list(bodies.values()))
    np.testing.assert_allclose(metal.bounds, model.bounds, atol=1e-10)
    points = ra.Place("steel", model).interaction_points()
    for site in model.sites:
        _, errors, _ = tm.proximity.closest_point_naive(bodies[site.part], [points[site.name]])
        assert errors[0] < 1e-7
    # A 12 mm contact pad touches each flat and should not intersect the
    # wider part of the handle before arriving at the marked sites.
    x, y, z = points["grasp_right"]
    inside = metal.vertices[abs(metal.vertices[:, 1] - y) <= 0.0060001]
    assert np.max(inside[:, 0]) == pytest.approx(x)
    assert np.min(inside[:, 0]) == pytest.approx(points["grasp_left"][0])
    assert z > 0.006 and abs(metal.center_mass[1] - y) < 0.0005
    assert ra.model_info(name)["mass_g"] == pytest.approx(metal.volume * 7.75e6, abs=0.06)
    # The polished boundary must not produce a bright transverse stripe.
    for i in range(1, 3 if name == "dinner_fork" else 2):
        a, b = (shells[f"body_{j}"][2] for j in (i - 1, i))
        n = flatware._rings(name)[f"body_{i}"].shape[1]
        np.testing.assert_allclose(a[-n:], b[n : 2 * n])


@pytest.mark.parametrize("name", flatware.PRESSED)
def test_contact_mesh_and_settling(name):
    pytest.importorskip("robophysics")
    model = ra.reference(name)
    solid = flatware.solid(model)
    assert solid.volume * 7.75e6 == pytest.approx(ra.model_info(name)["mass_g"], abs=0.1)
    shape = flatware.contact_strips(model)
    assert sum(len(s) - 1 for s in shape) == len(solid.parts)
    portable = list(portable_shapes(model, model.parts))
    assert len(portable) == 2 * len(solid.parts)
    for physical in (True, False):
        sections = [piece for piece, flag, _, _ in portable if flag == physical]
        assert len(sections) == len(solid.parts)
        assert all(np.min(p.size) > 0 for p in sections)
    if name == "dinner_fork":
        # Beyond the short common bowl an object can pass between the tines.
        tines = shape[-4:]
        assert all(np.min(right[:, 0, 0] - left[:, 1, 0]) > 0 for left, right in pairwise(tines))
        assert all(s[-1, :, 2].min() > 0.016 for s in tines)
    p = ra.Place("tool", model, (0, 0, 0.01), yaw=0.437)
    w = ra.make_world([p])
    initial = p.interaction_points(w)
    w.step(steps=60)
    for key, point in p.interaction_points(w).items():
        np.testing.assert_allclose(point, initial[key] - [0, 0, 0.01], atol=0.0003)
    w.reset()
    for key, point in p.interaction_points(w).items():
        np.testing.assert_allclose(point, initial[key], atol=1e-10)


def test_studio_uses_native_contact_sections():
    from examples.export_kitchen_items import FLATWARE
    from examples.export_kitchen_items import flatware as published

    assert json.loads(FLATWARE.read_bytes()) == published()


@pytest.mark.parametrize("name", [*flatware.PRESSED, *sorted(TOOLS)])
def test_clamp_real_handle_and_release(tmp_path, name):
    """The payload is free. Only friction on moving pads should lift it."""
    mj = pytest.importorskip("mujoco")
    asset = ra.simulation_asset(name) if name in TOOLS else ra.reference(name)
    path = tmp_path / f"{name}.xml"
    ra.export(asset, path)
    root = ET.parse(path).getroot()
    root.find("compiler").set("inertiafromgeom", "auto")
    ET.SubElement(root, "option", timestep=".0005", cone="elliptic", impratio="10")
    world = root.find("worldbody")
    ET.SubElement(world, "geom", type="plane", size="1 1 .01", name="floor", solref=".003 1")
    for piece in world.find("body").findall("geom"):
        if piece.get("group") == "3":
            piece.set("solref", ".003 1")
            piece.set("solimp", ".95 .99 .0002")
    drive = ET.SubElement(root, "actuator")
    for pad in ("left", "right"):
        jaw = ET.SubElement(world, "body", name=pad, gravcomp="1")
        for i, axis in enumerate(("1 0 0", "0 1 0", "0 0 1")):
            key = pad + str(i)
            ET.SubElement(jaw, "joint", name=key, type="slide", axis=axis)
            ET.SubElement(drive, "position", joint=key, kp="16000", kv="72")
        ET.SubElement(
            jaw,
            "geom",
            name=pad,
            type="box",
            mass=".085",
            size=".002 .006 .006",
            friction=".8 .002 .0001",
            condim="4",
            solimp=".95 .99 .0002",
            solref=".003 1",
            priority="1",
        )
    m = mj.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))
    d = mj.MjData(m)
    grip = ra.ParallelGrip().bind(asset)

    def target(gap, height):
        delta = np.array([gap + 0.002, 0, 0])
        return np.r_[grip.left - delta, grip.right + delta] + np.tile([0, 0, height], 2)

    def move(gap, height, steps):
        before = d.ctrl.copy()
        after = target(gap, height)
        for t in np.linspace(0, 1, steps):
            d.ctrl[:] = before + (after - before) * (0.5 - 0.5 * np.cos(np.pi * t))
            mj.mj_step(m, d)

    d.qpos[2] = 0.0002
    d.qpos[-6:] = d.ctrl[:] = target(0.009, 0.028)
    move(0.009, 0, 500)
    move(-0.0005, 0, 480)
    mj.mj_step(m, d, 100)
    move(-0.0005, 0.08, 760)
    mj.mj_step(m, d, 160)
    np.testing.assert_allclose(d.qpos[:3], [0, 0, 0.08], atol=0.0004)
    for pad in ("left", "right"):
        assert m.geom(pad).id in d.contact.geom
    move(-0.0005, 0, 760)
    move(0.009, 0, 340)
    move(0.009, 0.028, 320)
    np.testing.assert_allclose(d.qpos[:3], 0, atol=0.0004)
    assert m.geom("floor").id in d.contact.geom
    assert not any(m.geom(p).id in d.contact.geom for p in ("left", "right"))
