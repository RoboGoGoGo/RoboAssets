"""Working clearances and endpoints in millimetres from the actual joint transforms."""

import numpy as np
import pytest

from roboassets import equipment


def fixture(drawing):
    model = drawing.build()
    parts = {p.name: p for p in model.parts}
    joints = {j.name: j for j in model.joints}

    def position(name, fraction=1):
        p = parts[name]
        xyz = np.array(p.center)
        if p.link in joints:
            j = joints[p.link]
            xyz = (j.transform(fraction * j.travel) @ [*xyz, 1])[:3]
        return np.round(xyz * 1000, 6)

    return position


def test_pressing_surfaces_and_feed_depths():
    ricer = fixture(equipment.maris)
    assert ricer("plate", 0)[2] - 5 - ricer("rim_0")[2] - 4.5 > 40
    assert ricer("plate")[2] - 5 - ricer("die_row_6")[2] - 1.5 == 1.5
    assert ricer("pad")[2] - 9.5 > 176
    nut = fixture(equipment.hazel)
    assert nut("tooth_0")[2] - 2 > nut("serration_0")[2] + 3.8
    assert nut("tooth_2")[2] - nut("tooth_2", 0)[2] > 30
    tofu = fixture(equipment.silken)
    assert tofu("plate")[2] - 6 - tofu("drain_0")[2] - 3 == 2
    assert tofu("pull")[1] < -150
    bagel = fixture(equipment.bryn)
    assert bagel("edge", 0)[2] > bagel("rim_0")[2]
    assert 23 < bagel("edge")[2] - 1.5 < bagel("rail_0")[2]
    fry = fixture(equipment.lotte)
    for i in range(5):
        for j in range(5):
            x, y, z = fry(f"peg_{i}_{j}")
            assert x + 10.5 > fry("vertical_0")[0] + 6
            assert y - 5.5 > fry(f"vertical_{i}")[1] + 0.7
            assert y + 5.5 < fry(f"vertical_{i + 1}")[1] - 0.7
            assert z - 5.5 > fry(f"horizontal_{j}")[2] + 0.7
            assert z + 5.5 < fry(f"horizontal_{j + 1}")[2] - 0.7


def test_rotating_tools_and_guides():
    cap = fixture(equipment.vireo)
    assert np.allclose(cap("closure"), cap("mouth") + [0, 0, 17])
    assert cap("knob")[0] == -cap("knob", 0)[0]
    turntable = fixture(equipment.icing)
    assert turntable("mark_0", 0.5)[1] == -140
    rack = fixture(equipment.fettuccia)
    for i in range(4):
        assert rack(f"end_{i}")[2] == 330 + 25 * i
        for j in range(i):
            assert np.linalg.norm(rack(f"end_{i}") - rack(f"end_{j}")) > 280
    churn = fixture(equipment.cloverleaf)
    assert churn("blade_0")[2] - 5 > churn("floor")[2] + 7.5
    assert churn("grip")[2] - 14.5 > 261
    sift = fixture(equipment.tambour)
    assert sift("sweep")[2] - 5.5 > sift("weft_12")[2] + 0.75
    assert sift("wiper_1", 0.25)[1] == 50
    spit = fixture(equipment.saffron)
    assert spit("prong_0_0", 0.5)[2] == spit("prong_0_1", 0)[2]
    assert spit("basin")[1] < -90
    gate = fixture(equipment.garnet)
    assert np.linalg.norm((gate("cover") - gate("opening"))[[0, 2]]) > 43
    assert np.allclose(gate("cover", 0)[[0, 2]], gate("opening")[[0, 2]])


def test_adjustments_retain_alignment():
    trivet = fixture(equipment.cirque)
    assert trivet("edge_1")[0] - trivet("edge_0")[0] == 198
    assert trivet("finger_0_0")[0] + 64 > trivet("finger_1_0")[0] - 64
    level = fixture(equipment.lento)
    assert level("wire")[2] - level("wire", 0)[2] == 80
    assert level("board", 0.5)[1] == level("wire")[1]
    stand = fixture(equipment.scripta)
    assert stand("tip_1")[0] - stand("tip_0")[0] == 52
    foil = fixture(equipment.ribbon)
    assert foil("knife")[0] - foil("knife", 0)[0] == 282
    assert foil("guide_0")[1] < foil("knife")[1] < foil("guide_1")[1]
    fish = fixture(equipment.minnow)
    assert fish("grip_1")[2] > 300
    assert fish("rim_1_1")[2] == fish("rim_1_1", 0)[2]
    mold = fixture(equipment.praline)
    for k in range(12):
        assert mold(f"plug_{k}")[2] + 2.5 == pytest.approx(mold("rib_1")[2] + 11, abs=0.6)
    tea = fixture(equipment.camellia)
    assert 1 < tea("pad")[0] - 6 - tea("screen_3")[0] - 3.5 < 4
    assert tea("cup")[1] == -63
