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
    assert turntable("mark_0", 0.5)[1] == 140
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


def test_honey_gate_opens_a_clear_path_into_the_tank():
    model = equipment.garnet.build()
    parts = {p.name: p for p in model.parts}
    gate = model.joints[0]
    cover = parts["cover"]
    center = np.array(cover.center)
    # At rest the round shutter covers all four corners of the square throat.
    for x in (-0.014, 0.014):
        for z in (0.215, 0.243):
            assert np.linalg.norm(center[[0, 2]] - [x, z]) < cover.half[0]
    jamb = parts["jamb_1"]
    assert center[1] + cover.half[1] == pytest.approx(jamb.center[1] - jamb.half[1])
    # Check the entire open throat from in front of the handle to the tank interior.
    low = np.array([-0.014, -0.15, 0.215])
    high = np.array([0.014, 0, 0.243])
    matrix = gate.transform(gate.travel)
    for part in parts.values():
        xyz, half = np.array(part.center), np.array(part.half)
        if part.link == gate.name:
            xyz = (matrix @ [*xyz, 1])[:3]
            half = abs(matrix[:3, :3]) @ half
        assert np.any(xyz - half >= high - 1e-9) or np.any(xyz + half <= low + 1e-9), part.name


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


@pytest.mark.parametrize(
    "drawing,prefix,bore,rim",
    [
        (equipment.maris, "liner_", 13, 19),
        (equipment.pippin, "die_", 18, 25),
        (equipment.tambour, "shell_", 82, 86),
        (equipment.tambour, "liner_", 7.5, 16),
        (equipment.cloverleaf, "bearing_", 12, 19),
        *[
            (equipment.cloverleaf, f"wall_{i}_", a, b)
            for i, (a, b) in enumerate([(76, 87), (78, 90), (78, 94), (78, 88), (76, 84), (74, 81)])
        ],
    ],
)
def test_guide_covers_all_directions_and_leaves_bore_open(drawing, prefix, bore, rim):
    parts = [p for p in drawing.build().parts if p.name.startswith(prefix)]
    assert parts and all(p.collision and not p.visible and p.link == "fixed" for p in parts)
    center = np.array([p.center[:2] for p in parts]) * 1000
    half = np.array([p.half[:2] for p in parts]) * 1000
    nearest = np.maximum(abs(center) - half, 0)
    assert np.linalg.norm(nearest, axis=1).min() == pytest.approx(bore)
    angle = np.radians(np.arange(360))
    assert np.linalg.norm(abs(center) + half, axis=1).max() <= rim + 1e-7
    samples = np.column_stack((np.sin(angle), np.cos(angle))) * ((bore + rim) / 2)
    assert (abs(samples[:, None] - center) <= half + 1e-7).all(axis=2).any(axis=1).all()


def test_lift_seats_crown_without_moving_the_bell():
    capper = fixture(equipment.pippin)
    assert capper("handle")[1] + 13 < capper("bed")[1] - 73
    for fraction in np.linspace(0, 1, 53):
        seat = capper("seat", fraction)
        crown = capper("crown", fraction)
        assert np.allclose(crown[:2], seat[:2])
        assert seat[2] - 6 - (crown[2] + 4) == pytest.approx(52 * (1 - fraction))
        assert capper("handle", fraction)[2] == pytest.approx(49 + 52 * fraction)
        for i in range(21):
            assert np.linalg.norm(capper(f"pleat_{i}", fraction)[:2]) + 1.25 < 18


def test_supported_press_and_captive_drawer():
    press = fixture(equipment.silken)
    assert press("plate", 0)[2] - 6 - (press("end_0")[2] + 41) == 58
    for f in np.linspace(0, 1, 51):
        assert press("plate", f)[2] - 6 == pytest.approx(194 - 131 * f)
        for i in (0, 1):
            rail = press(f"rail_{i}")
            shoe = press(f"shoe_{i}", f)
            assert abs(shoe[2] - rail[2]) + 9 < 96
            assert abs(shoe[0] - rail[0]) - 17.5 - 6 == pytest.approx(1.5)
            assert shoe[2] - 9 > 136
            for j in (0, 1):
                assert abs(press(f"flange_{i}_{j}", f)[1] - rail[1]) - 4.5 - 6 == 1.5

    tea = fixture(equipment.camellia)
    assert tea("cup", 0)[1] + 34 == tea("stop_1")[1] - 2
    assert tea("cup")[1] - 34 == tea("stop_0")[1] + 2
    for i in (0, 1):
        keeper = tea(f"keeper_{i}")
        assert keeper[2] - 1.5 - (tea("cup")[2] + 3.5) == 0.5
        assert 32 < abs(keeper[0] - tea("cup")[0]) - 1.75 < 34
        assert abs(tea(f"guide_{i}")[2] - tea("ram")[2]) - 3 - 6 == 1
        assert abs(tea(f"cheek_{i}")[1] - tea("ram")[1]) - 3 - 6 == 1


def test_decorating_and_leveling_datums():
    table = fixture(equipment.icing)
    assert table("tip")[1] + 6 < table("mark_0", 0)[1]
    assert table("mark_0", 0)[1] == -140
    assert table("bearing")[2] + 7 == table("disc")[2] - 6
    assert np.allclose(table("mark_0", 0), table("mark_0", 1))
    assert table("mark_0", 0.25)[0] == 140
    level = fixture(equipment.lento)
    assert level("board", 0)[1] + 122 == -10
    assert level("board")[1] - 122 == 10
    top = level("board")[2] + 7.5
    assert level("handle", 0)[2] - 12.5 > top + 100
    for f in np.linspace(0, 1, 41):
        assert level("wire", f)[2] - top == pytest.approx(14.5 + 80 * f)
        for i in (0, 1):
            shoe = level(f"shoe_{i}", f)
            track = level(f"track_{i}")
            assert shoe[0] == track[0] and shoe[2] - 4.5 == track[2] + 4.5
            assert abs(shoe[1]) + 73.5 < 217


def test_trivet_shoes_retain_rails_through_extension():
    trivet = fixture(equipment.cirque)
    for i in range(2):
        for j in range(2):
            rail = trivet(f"rail_{j}")
            for f in np.linspace(0, 1, 27):
                shoe = trivet(f"keeper_{i}_{j}", f)
                assert abs(shoe[0]) + 1.5 <= 61.5
                assert shoe[1] == rail[1]
                assert rail[2] - 4 - (shoe[2] + 1.1) == pytest.approx(0.5)
                for k in (0, 1):
                    cheek = trivet(f"cheek_{i}_{j}_{k}", f)
                    assert abs(cheek[1] - rail[1]) - 1.5 - 6.5 == 0.5


def test_sifter_has_a_contact_grid_below_both_wipers():
    model = equipment.tambour.build()
    mesh = [p for p in model.parts if p.name.startswith(("warp_", "weft_"))]
    assert len(mesh) == 54 and all(p.visible and p.collision for p in mesh)
    top = max(p.center[2] + p.half[2] for p in mesh)
    for part in model.parts:
        if part.name.startswith("wiper_"):
            assert part.center[2] - part.half[2] - top == pytest.approx(0.00125)
