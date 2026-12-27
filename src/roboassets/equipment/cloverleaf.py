from .bench import Bench, DrawingReview, brass, oak, rubber, steel, walnut

review = DrawingReview(
    "Cloverleaf butter churn",
    "Cycle the vertical dasher in the stave barrel. The bearing, hoops and barrel are fixed. Contact bands approximate the curved wall. The paddle moves inside the vessel. No cream or phase change is simulated.",
    "vesper_coffee_press",
    "A four-wing dasher reciprocates through a narrow bearing in a banded barrel. There is no coffee basket, pump or discharge spout.",
    ("wood", "steel", "brass"),
)


def build():
    d = Bench()
    b = d.part
    b("mat", rubber, (0, 0, 3), (158, 158, 6), 2, "z", solid=True)
    b("floor", walnut, (0, 0, 12), (169, 169, 15), 3, "z", solid=True)
    d.turn(
        "barrel",
        oak,
        0,
        0,
        [
            (82, 10),
            (87, 16),
            (94, 91),
            (94, 148),
            (83, 238),
            (80, 244),
            (72, 244),
            (78, 146),
            (78, 92),
            (72, 10),
            (82, 10),
        ],
    )
    for i, (z, r) in enumerate(((27, 89), (94, 95), (143, 95), (226, 86))):
        d.turn(
            f"hoop_{i}",
            steel,
            0,
            0,
            [(r - 2, z - 7), (r + 2, z - 7), (r + 2, z + 7), (r - 2, z + 7), (r - 2, z - 7)],
        )
        b(f"buckle_{i}", brass, (0, -r - 1, z), (24, 5, 14), 2)
        for k in range(2):
            b(f"rivet_{i}_{k}", walnut, ((-1) ** k * 7, -r - 4, z), (4, 3, 4), 1, "y")
    for i, s in enumerate((-1, 1)):
        b(f"brace_{i}", walnut, (s * 52, 0, 248), (61, 99, 11), 3, solid=True)
    # Approximate the stave profile with overlapping strips in each height band.
    for i, (low, high, bore, rim) in enumerate(
        (
            (17, 55, 76, 87),
            (55, 92, 78, 90),
            (92, 146, 78, 94),
            (146, 191, 78, 88),
            (191, 222, 76, 84),
            (222, 241, 74, 81),
        )
    ):
        d.sleeve(f"wall_{i}", oak, bore, rim, low, high)
    d.sleeve("bearing", brass, 12, 19, 236, 261)
    d.turn(
        "collar", brass, 0, 0, [(12, 236), (26, 236), (26, 253), (19, 261), (12, 261), (12, 236)]
    )
    b("rod", oak, (0, 0, 271), (20, 20, 228), 2, "z", "churn")
    d.round_contact("churn", oak, (0, 0, 271), 10, 228, 2, 82)
    b("hub", brass, (0, 0, 164), (34, 34, 32), 4, "z", "churn", 62)
    for i, (x, y, z) in enumerate(((106, 17, 158), (17, 106, 170))):
        b(f"blade_{i}", walnut, (0, 0, z), (x, y, 10), 3, link="churn", mass=15)
    b("grip", walnut, (0, 0, 390), (126, 29, 29), 9, "x", "churn", 66)
    for i, x in enumerate((-48, 48)):
        b(f"cap_{i}", brass, (x, 0, 390), (5, 30, 30), 2, "x", "churn")
    d.motion("churn", "grip", (0, 0, -1), 106, ("push", "pull"), friction=4)
    return d.model("cloverleaf_butter_churn")
