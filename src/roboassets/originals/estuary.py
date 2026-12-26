"""Estuary. Concentric monitor routing, trim and mute controls."""

from math import cos, pi, sin

from ..dynamics import Spring
from ..model import Asset, Finish, Joint, Marking, Part, Site
from .drawing import BLACK, NICKEL, RUBBER, Drawing, Original, metres


def build():
    d = Drawing()
    b = d.block
    orange = Finish((220, 89, 31), 0.31)
    bronze = Finish((151, 105, 70), 0.32, 0.81, "brushed")
    dusk = Finish((50, 51, 67), 0.35, 0.5)
    ivory = Finish((236, 225, 204), 0.35)
    b("sole", RUBBER, (0, 0, 2), (83, 4), 1.8, solid=True)
    d.turn(
        "skirt",
        dusk,
        0,
        0,
        [(0, 4), (80, 4), (85, 5), (88, 9), (88, 27), (87, 30), (82, 34), (0, 34)],
    )
    d.round_contact("fixed", dusk, (0, 0, 19), 87, 30, 2, 0)
    b("inlay", bronze, (0, 0, 32), (85, 3), 1.35)
    b("plate", BLACK, (0, 0, 34), (82, 2), 0.9, solid=True)
    b("reading", dusk, (0, -68, 35), (70, 18, 2), 0.94)
    b("lens", orange, (0, -56, 35), (29, 3, 2), 0.88)
    marks = [Marking("state", "reading", "A 00", "top", (0.92, 0.84), style="display")]
    for i, title in enumerate("ABCD"):
        a = i * pi / 3
        x, y = -71 * cos(a), 71 * sin(a)
        b(f"disc_{i}", ivory, (x, y, 37.6), (10, 6), 1.6)
        marks.append(Marking(f"text_{i}", f"disc_{i}", title, "top", (0.49, 0.63), style="key"))
        b(f"tick_{i}", ivory, (-56 * cos(a), 56 * sin(a), 35.2), (1.3, 1), 0.43)
    # The two recessed rings share a center, with separate radial and axial clearances.
    for key, mat, path, r, n, h, z in [
        (
            "bus",
            bronze,
            [(51, 35.5), (52, 37), (52, 47), (50, 50), (37, 50), (36, 49), (36, 35.5), (51, 35.5)],
            44,
            32,
            14,
            42.5,
        ),
        (
            "gain",
            dusk,
            [(33, 36), (34, 37), (34, 59), (32, 62), (17, 62), (16, 61), (16, 36), (33, 36)],
            25,
            24,
            25,
            48.5,
        ),
    ]:
        d.parts.append(Part.revolved(key + "_ring", [metres(v) for v in path], mat, key))
        for j in range(n):
            a = 2 * pi * j / n
            d.parts.append(
                Part(
                    f"{key}_pad_{j}",
                    metres((r * cos(a), r * sin(a), z)),
                    metres((9, 9, h)),
                    mat,
                    key,
                    0.004,
                    visible=False,
                )
            )
    for j in range(16):
        a = 2 * pi * j / 16
        b(f"stud_{j}", bronze, (51 * cos(a), 51 * sin(a), 42.6), (3, 10.3), 1.42, link="bus")
    b("pointer", orange, (-45, 0, 50.8), (15, 6, 2), 0.94, link="bus")
    for j in range(54):
        a = 2 * pi * j / 54
        b(f"flute_{j}", BLACK, (33.8 * cos(a), 33.8 * sin(a), 55), (1.25, 9), 0.6, link="gain")
    b("indicator", ivory, (-24, 0, 62.3), (12, 2.4, 1), 0.49, link="gain")
    b("bore", BLACK, (0, 0, 45), (12, 20), 1.8, solid=True)
    b("key", orange, (0, 0, 64), (14, 11), 2, link="mute")
    d.round_contact("mute", orange, (0, 0, 64), 14, 11, 2, 21)
    marks.append(Marking("cut", "key", "MUTE", "top", (0.81, 0.4), style="key"))
    # Permanent rear stereo terminals.
    b("jack_block", dusk, (0, 84, 18), (92, 27, 28), 6, solid=True)
    for i in range(4):
        for j, mat in enumerate((orange, ivory)):
            x = -38 + 22 * i + 10 * j
            b(f"socket_{i}_{j}", NICKEL, (x, 99, 17), (9, 8, 9), 1, axis="y")
            b(f"port_{i}_{j}", mat, (x, 103, 17), (7, 2, 7), 0.65, axis="y")
            b(f"hole_{i}_{j}", BLACK, (x, 104, 17), (4, 0.6, 4), 0.29, axis="y")
    return Asset(
        "estuary_monitor_router",
        d.parts,
        [
            Joint(
                "bus",
                (0, 0, -1),
                pi,
                (-0.045, 0, 0.049),
                (0, 0, 0.043),
                damping=0.009,
                resistance=0.025,
            ),
            Joint(
                "gain",
                (0, 0, -1),
                1.5 * pi,
                (-0.024, 0, 0.061),
                (0, 0, 0.049),
                damping=0.006,
                resistance=0.013,
            ),
            Joint(
                "mute",
                (0, 0, -1),
                0.003,
                (0, 0, 0.069),
                damping=0.6,
                resistance=0.11,
                spring=Spring(480, rest=-0.001),
            ),
        ],
        sites=[
            Site("select", "bus_ring", ("turn",)),
            Site("adjust", "gain_ring", ("turn",)),
            Site("cutoff", "key", ("press",)),
        ],
        markings=marks,
    )


design = Original(
    "estuary_monitor_router",
    build,
    family="electronics",
    environment="recording_studio",
    interactions=("turn", "press", "route", "mute"),
    materials=("steel", "polymer", "rubber"),
    mechanisms=("hinge", "slide"),
    mapped=True,
    fine_turning=True,
    coated_parts=("skirt", "jack_block"),
    notes="Estuary monitor router. Set the outer ring at A, B, C or D. The inner ring sets a shared 0 to 100 relative trim and the central key toggles mute. Studio opens the circuit between stations. Native rings move independently with segmented contacts. Rear sockets are decorative. No sound or signal processing.",
)
