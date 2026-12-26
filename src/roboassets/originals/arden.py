from ..model import Asset, Finish, Joint, Marking, Site
from .drawing import BLACK, BRASS, NICKEL, RUBBER, Drawing, Original, metres


def build():
    """Counter-rotating kitchen sheeter. Nominal nip is two millimetres."""
    d = Drawing()
    b = d.block
    enamel = Finish((37, 94, 79), 0.235, 0.34)
    steel = Finish((200, 196, 182), 0.28, 0.86, "brushed")
    wood = Finish((161, 84, 42), 0.35, 0, "oak_cross")
    b("sole", RUBBER, (0, 0, 4), (217, 152, 8), 3.8, solid=True)
    b("bed", enamel, (0, 0, 14), (224, 157, 12), 5.5, solid=True)
    b("tray", steel, (0, -4, 21), (151, 140, 2), 0.8, solid=True)
    joints = []
    for i, side in enumerate((-1, 1)):
        end = "left" if i == 0 else "right"
        x = 92 * side
        b(end + "_foot", enamel, (x, 0, 28), (29, 135, 16), 6, solid=True)
        b(end + "_cheek", enamel, (x, 0, 83), (25, 108, 108), 10, solid=True)
        b(end + "_gasket", BLACK, (105 * side, 0, 89), (2, 94, 81), 0.9)
        b(end + "_panel", steel, (107 * side, 0, 89), (2, 91, 78), 0.9)
        b(end + "_heel", enamel, (x, 0, 138), (24, 107, 9), 4)
        for k, y in enumerate((-40, 40)):
            for j, z in enumerate((58, 120)):
                b(f"{end}_stud_{k}_{j}", NICKEL, (side * 108.6, y, z), (1.4, 6, 6), 0.5, axis="x")
        for k, y in enumerate((-21, 21)):
            b(f"{end}_bearing_{k}", BLACK, (side * 77.5, y, 104), (4, 35, 35), 1.2, axis="x")
            b(f"{end}_cover_{k}", enamel, (side * 110, y, 104), (5, 31, 31), 1.6, axis="x")
            b(f"{end}_bush_{k}", NICKEL, (side * 113, y, 104), (2, 21, 21), 0.8, axis="x")
    for key, sign in (("crank", -1), ("idler", 1)):
        y = 21 * sign
        b(key + "_drum", steel, (0, y, 104), (151, 40, 40), 0.8, axis="x", link=key)
        d.round_contact(key, steel, (0, y, 104), 20, 151, 0, 473)
        b(key + "_shaft", NICKEL, (0, y, 104), (234, 10, 10), 1, axis="x", link=key)
        for i, x in enumerate((-65, 65)):
            b(f"{key}_ring_{i}", BLACK, (x, y, 104), (0.85, 40.15, 40.15), 0.2, axis="x", link=key)
        b(key + "_index", BLACK, (-117.1, y, 104), (0.3, 2.1, 7), link=key)
        point = (196, y, 40) if key == "crank" else (0, y, 123.94)
        joints.append(
            Joint(
                key,
                (sign, 0, 0),
                6.283185307179586,
                metres(point),
                metres((0, y, 104)),
                damping=0.014,
                resistance=0.05,
            )
        )
    b("hub", NICKEL, (122, -21, 104), (14, 26, 26), 2.3, axis="x", link="crank", grams=21)
    b("throw", enamel, (130, -21, 72), (8, 18, 80), 3.7, link="crank", grams=40)
    b("stud", NICKEL, (135, -21, 104), (2, 10, 10), 0.7, axis="x", link="crank")
    b("shank", NICKEL, (145, -21, 40), (24, 9, 9), 0.9, axis="x", link="crank", grams=10)
    b("handle", wood, (190, -21, 40), (70, 26, 26), 5, axis="x", link="crank", grams=28)
    for i, x in enumerate((156, 222)):
        b(f"ferrule_{i}", BRASS, (x, -21, 40), (5, 24, 24), 0.7, axis="x", link="crank")
    b("maker", BRASS, (0, -78.7, 14), (70, 1.6, 10), 0.7)
    return Asset(
        "arden_countertop_pasta_roller",
        d.parts,
        joints,
        markings=(Marking("logo", "maker", "ARDEN", "front", (0.83, 0.8), style="badge"),),
        sites=(Site("grip", "handle", ("turn", "roll"), (0, 0, -1)),),
    )


design = Original(
    "arden_countertop_pasta_roller",
    build,
    family="pasta_cutters",
    environment="kitchen",
    interactions=("turn", "roll"),
    materials=("steel", "rubber", "wood"),
    mechanisms=("hinge",),
    notes=(
        "Arden countertop pasta roller. Turn the crank one revolution forward or back. "
        "Studio and Python L2 couple the steel drums. Native L0 exposes independent joints."
        " Fixed gap and countertop mount. No dough deformation."
    ),
    behavior="paired",
    mapped=True,
)
