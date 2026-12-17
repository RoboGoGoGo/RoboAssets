"""Platform signs, dock faces and the freight crate are individual assets."""

import numpy as np
import pytest

import roboassets as ra
from roboassets.site_equipment import SITE_EQUIPMENT


@pytest.mark.parametrize("name", SITE_EQUIPMENT)
def test_site_fixture(name):
    model = ra.load(name)
    assert ra.ggg.loads(ra.ggg.dumps(model, inline=True)) == model
    assert model.bounds[0, 2] == pytest.approx(0)
    assert model.movable == (name == "banded_freight_crate")
    front = {p.name for p in model.parts if p.visible}
    assert all(mark.part in front for mark in model.markings)
    assert all(mark.face == "front" for mark in model.markings)


def test_pallet_fits_banded_crate():
    crate = ra.load("banded_freight_crate", fidelity="L1")
    pallet = ra.load("stringer_export_pallet", fidelity="L1")
    clearance = np.ptp(pallet.bounds, axis=0) - np.ptp(crate.bounds, axis=0)
    assert np.all(clearance[:2] > 0.15)
    assert pallet.bounds[1, 2] == pytest.approx(0.129)


def test_ticket_interface():
    sites = ra.Place("kiosk", ra.load("ticket_machine")).interaction_points()
    assert sites["payment"][2] > sites["ticket"][2] > 0
    assert sites["payment"][1] < 0 and sites["ticket"][1] < 0
