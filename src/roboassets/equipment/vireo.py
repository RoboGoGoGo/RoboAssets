from .bench import Bench, DrawingReview, brass, ink, ivory, rubber, steel, teal

review = DrawingReview(
    "Vireo screw cap tightener",
    "Turn the eccentric knob to spin the chuck and captive screw cap. Reverse to unwind. The bottle is a fixed specimen. Threads, seal compression and torque sensing are omitted.",
    "hopfen_crown_capper",
    "Rotary cap engagement under a cantilever spindle. Hopfen presses a crown vertically using a lever and carriage.",
    ("steel", "brass", "rubber", "polymer"),
)


def build():
    d = Bench()
    b = d.part
    d.feet(65, 72)
    b("base", teal, (0, 0, 16), (157, 176, 22), 8, solid=True)
    b("socket", steel, (0, -22, 28), (100, 100, 9), 3, "z", solid=True)
    b("pad", rubber, (0, -22, 34), (88, 88, 6), 2, "z", solid=True)
    b("upright", ink, (0, 65, 147), (45, 34, 248), 6, solid=True)
    b("inset", steel, (0, 47, 149), (22, 3, 209), 1)
    for i in range(9):
        b(f"notch_{i}", ink, (0, 45, 59 + i * 20), (13, 1.5, 2), 0.6)
    b("head_body", teal, (0, 46, 260), (46, 75, 32), 6, solid=True)
    d.turn(
        "bearing",
        brass,
        0,
        -22,
        [(11, 241), (29, 241), (32, 244), (32, 276), (28, 280), (11, 280), (11, 241)],
    )
    b("sample", ivory, (0, -22, 103), (74, 74, 132), 11, "z", solid=True)
    b("label", teal, (0, -22, 101), (75, 75, 57), 1, "z")
    for i, z in enumerate((78, 124)):
        b(f"edge_{i}", brass, (0, -22, z), (76, 76, 3), 1, "z")
    b("shoulder", ivory, (0, -22, 165), (60, 60, 22), 9, "z", solid=True)
    b("mouth", ivory, (0, -22, 180), (33, 33, 18), 2, "z", solid=True)
    b("closure", brass, (0, -22, 197), (40, 40, 15), 2, "z", "turn", 11)
    b("chuck", ink, (0, -22, 213), (56, 56, 25), 4, "z", "turn", 120)
    b("shaft", steel, (0, -22, 260), (20, 20, 80), 1, "z", "turn", 83)
    b("crank", teal, (38, -22, 299), (99, 19, 12), 4, link="turn", mass=54)
    b("nut", brass, (0, -22, 306), (14, 14, 6), 1, "z", "turn")
    b("spigot", steel, (76, -22, 313), (10, 10, 21), 1, "z", "turn", 8)
    b("knob", ink, (76, -22, 339), (28, 28, 46), 9, "z", "turn", 27)
    b("dot", brass, (76, -22, 362), (10, 10, 2), 0.8, "z", "turn")
    d.motion("turn", "knob", (0, 0, 1), 540, ("tighten", "loosen"), pivot=(0, -22, 260))
    return d.model("vireo_screw_cap_tightener")
