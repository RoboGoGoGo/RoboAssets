"""The focused preflight measures current geometry without touching a release."""

from dataclasses import replace

import pytest

import roboassets as ra
from examples.inspect_models import build_model, drawer_check, kitchen_checks
from roboassets.kitchen_design import ORDER, slots


def test_local_rebuild_saves_rest_geometry_and_records_the_selected_pose(tmp_path):
    pytest.importorskip("trimesh")
    (entry,) = ra.search("pbr_garlic_press")
    row = build_model(entry, tmp_path, "L2", {"lever": 0.6})
    assert row["triangles"] > 0
    assert row["joints"][0]["name"] == "lever"
    assert row["joints"][0]["members"]
    assert row["joints"][0]["fraction"] == 0.6
    assert (tmp_path / (entry.name + ".glb")).read_bytes().startswith(b"glTF")
    model = ra.ggg.loads((tmp_path / (entry.name + ".ggg")).read_bytes())
    assert model == ra.load(entry.name, fidelity="L2")
    with pytest.raises(ValueError, match="Joints available"):
        build_model(entry, tmp_path, "L2", {"unknown": 1})


def test_inspect_drawers_flags_intersection_and_support_errors():
    name = "pbr_garlic_press"
    plan = ORDER[0]
    inventory = slots(*plan)
    slot, press = next((s, p) for s in inventory for p in s.choices if p.asset.name == name)
    unit, link = slot.carrier
    owner = next(s.choices[0] for s in inventory if s.choices[0].name == unit)
    assert drawer_check(press, owner, link, [press])["gap_mm"] < 0
    raised = replace(press, center=(*press.center[:2], press.center[2] + 0.002))
    assert drawer_check(raised, owner, link, [])["support_error_mm"] == 2
    results = kitchen_checks([name, "missing"], [plan])
    assert results[name]["drawer_checks"] > 0 and not results[name]["flagged"]
    assert results[name]["closest"]["gap_mm"] > 0
    assert results["missing"]["placements"] == 0
