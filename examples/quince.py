"""Quince, a counter-mounted wire cheese cutter. Dimensions in millimetres."""

from math import radians

from roboassets.model import Asset, Finish, Joint, Site
from roboassets.originals.drawing import BRASS, NICKEL, RUBBER, Drawing, metres


def build():
    d = Drawing()
    b = d.block
    oak = Finish((185, 128, 76), 0.46, pattern="oak")
    end = Finish((116, 67, 41), 0.42, pattern="oak_cross")
    enamel = Finish((26, 83, 87), 0.28, 0.32)
    cream = Finish((241, 224, 186), 0.31)
    steel = Finish((171, 182, 187), 0.29, 0.78, "brushed")
    # The wire passes 2 mm below the deck in a 3 mm open kerf.
    for side in (-1, 1):
        for edge in (-1, 1):
            b(
                f"foot_{side + 1}_{edge + 1}",
                RUBBER,
                (side * 95, edge * 61, 2.5),
                (22, 22, 5),
                1.7,
                axis="z",
                solid=True,
            )
    b("plinth", end, (0, 0, 12), (230, 158, 14), 5, solid=True)
    b("feed", oak, (-48.25, 0, 21.5), (133.5, 158, 5), 1.8, solid=True)
    b("table", oak, (68.25, 0, 21.5), (93.5, 158, 5), 1.8, solid=True)
    for i, x in enumerate((-98, -94, -77)):
        b(f"inlay_{i}", end, (x, 0, 24), (1.8 if i else 3, 154, 0.18), 0.08)
    # Two proud runners guide the fence feet. Their top plates leave the scale clear.
    for i, y in enumerate((-58, 58)):
        b(f"runner_{i}", steel, (53, y, 25), (58, 4, 2), 0.35, solid=True)
        for j, x in enumerate((26, 80)):
            b(f"stop_{i}_{j}", BRASS, (x, y, 27), (3, 6, 6), 0.8, solid=True)
        for j, dy in enumerate((-3.8, 3.8)):
            b(f"jaw_{i}_{j}", enamel, (34, y + dy, 26.8), (12, 3, 4.8), 0.7, link="fence", grams=4)
        b(f"bridge_{i}", enamel, (34, y, 30), (12, 11, 3.5), 1, link="fence", grams=6)
        b(f"rivet_{i}", BRASS, (36, y, 32), (4, 4, 1.3), 0.6, axis="z", link="fence")
    b("gauge", enamel, (26, 0, 37.5), (4, 130, 14), 1.5, link="fence", grams=62)
    b("lip", enamel, (26, 0, 27.8), (4, 100, 6.6), 0.65, link="fence", grams=12)
    b("tab", enamel, (34, 0, 39), (15, 34, 11), 3, link="fence", grams=17)
    for i in range(3):
        b(f"rib_{i}", cream, (31 + 3.5 * i, 0, 44.5), (1.4, 22, 0.85), 0.4, link="fence")
    b("rule", BRASS, (45, -71, 24), (47, 11, 0.6), 0.23)
    for mm in range(4, 39):
        length = 7 if mm % 10 == 0 else 5 if mm % 5 == 0 else 2.5
        b(f"tick_{mm}", RUBBER, (20 + mm, -66 - length / 2, 24.4), (0.4, length, 0.23), 0.1)
    b("index", cream, (24.5, -67, 32), (1, 6, 2), 0.45, link="fence")
    # Cantilever hinge behind the board. The side arm swings outside the fence track.
    b("mount", enamel, (97, 82, 9.5), (28, 28, 9), 3.8, solid=True)
    for i, x in enumerate((88, 106)):
        b(f"ear_{i}", enamel, (x, 90, 21), (5, 14, 21), 2.4, solid=True)
        b(f"fastener_{i}", BRASS, (x, 76, 24), (6, 6, 1.8), 0.8, axis="z")
    b("pin", NICKEL, (96, 91, 22), (33, 5, 5), 1, axis="x")
    b("pivot", steel, (97, 91, 22), (11, 10, 10), 1, axis="x", link="bow", grams=8)
    b("wire_anchor", BRASS, (50, 91, 22), (65, 7, 7), 1.7, axis="x", link="bow", grams=20)
    b("spine", enamel, (97, -3, 31), (11, 184, 11), 3.8, link="bow", grams=78)
    for i, y in enumerate((-91, 91)):
        b(f"lug_{i}", steel, (97, y, 26), (10, 10, 14), 2, link="bow", grams=8)
        b(f"nut_{i}", BRASS, (20, y, 22), (9, 7, 9), 1.8, axis="y", link="bow", grams=4)
    b("wire", NICKEL, (20, 0, 22), (0.6, 182, 0.6), axis="y", link="bow", grams=0.4)
    b("crosspiece", steel, (58, -91, 22), (86, 8, 8), 2.9, link="bow", grams=28)
    b("grip", enamel, (61, -101, 22), (58, 21, 16), 7.5, link="bow", grams=31)
    b("grip_inset", cream, (61, -102, 29.9), (38, 9, 1), 0.45, link="bow")
    return Asset(
        "quince_wire_cheese_cutter",
        d.parts,
        (
            Joint(
                "bow",
                (-1, 0, 0),
                radians(82),
                metres((61, -101, 22)),
                metres((97, 91, 22)),
                damping=0.035,
                resistance=0.24,
            ),
            Joint("fence", (1, 0, 0), 0.034, metres((34, 0, 44)), damping=2.5, resistance=2),
        ),
        sites=(
            Site("slice", "grip", ("lift", "press"), (0, 0, 1)),
            Site("thickness", "tab", ("slide",), (1, 0, 0)),
        ),
    )


if __name__ == "__main__":
    import base64
    import json
    import zlib
    from pathlib import Path

    from export_browser import joint

    from roboassets import ggg
    from roboassets.exchange import _glb

    model = build()
    native = ggg.dumps(model, inline=True)
    assert ggg.loads(native) == model
    folder = Path(__file__).resolve().parents[1] / "studio/public/prototypes"
    folder.mkdir(exist_ok=True)
    packet = {
        "name": model.name,
        "file": base64.b64encode(zlib.compress(_glb(model))).decode(),
        "native": base64.b64encode(native).decode(),
        "joints": [joint(model, j) for j in model.joints],
    }
    (folder / (model.name + ".json")).write_text(json.dumps(packet) + "\n")
