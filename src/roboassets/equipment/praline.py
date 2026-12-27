from .bench import Bench, DrawingReview, brass, ivory, steel, teal, walnut

review = DrawingReview(
    "Praline chocolate ejector mold",
    "Lift the two end tabs together to raise all twelve cavity floors to the rim. Return the insert for filling. No chocolate or release forces.",
    "ice_cube_tray",
    "A rigid divided mold has a common lift frame underneath individual rising square plugs. The ice tray is a passive shell.",
    ("wood", "steel", "brass", "polymer"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(93, 66, 6, 22)
    b("base", walnut, (0, 0, 11), (211, 153, 12), 4, solid=True)
    for i, s in enumerate((-1, 1)):
        for j, k in enumerate((-1, 1)):
            b(f"leg_{i}_{j}", teal, (s * 94, k * 63, 37), (17, 20, 47), 3, solid=True)
            b(f"pin_{i}_{j}", brass, (s * 94, k * 63, 72), (10, 10, 4), 1.7, "z")
            b(f"post_{i}_{j}", teal, (s * 94, k * 63, 65), (17, 20, 14), 2, solid=True)
        b(f"handle_{i}", teal, (s * 118, 0, 48), (17, 104, 13), 4, link="eject", mass=49)
        b(f"arm_{i}", brass, (s * 91, 0, 25), (57, 13, 9), 2, link="eject", mass=37)
        b(f"stem_{i}", steel, (s * 118, 0, 35), (10, 10, 26), 2, "z", "eject", mass=11)
    for x in range(5):
        b(f"rib_{x}", teal, (40 * x - 80, 0, 61), (6, 126, 22), 1.7, solid=True)
    for y in range(4):
        b(f"bar_{y}", teal, (0, 40 * y - 60, 61), (173, 6, 22), 1.7, solid=True)
    b("carrier", steel, (0, 0, 23), (155, 112, 8), 2, link="eject", mass=184)
    for i in range(12):
        x, y = (i % 4) * 40 - 60, (i // 4) * 40 - 40
        b(f"column_{i}", steel, (x, y, 38), (12, 12, 26), 2, "z", "eject", mass=14)
        b(f"plug_{i}", ivory, (x, y, 51), (32, 32, 5), 1.5, link="eject", mass=8)
    d.motion("eject", "handle_0", (0, 0, 1), 19, ("lift", "return"), friction=6)
    return d.model("praline_chocolate_ejector_mold")
