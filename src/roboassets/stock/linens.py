"""Folded linens. Each edge alternates between the fold and the free ends."""

from ..construction import Block as B
from ..construction import fabric, linen, row
from ..model import Site
from .parts import rounded, shaped


def linens(w, d, h, coat, n, line):
    accent = fabric if sum(coat.finish.rgb) > 546 else linen
    plush = line in ("blanket", "hand_towel", "bath_towel", "washcloth", "bath_mat")
    relief = 0.065 * h if line in ("blanket", "bath_mat", "pillowcase") else min(0.854, h * 0.029)
    deck = h - relief
    thick = deck / n
    for i in range(n):
        folded = -1 if i % 2 else 1
        turn = 0.44 if plush else 0.235
        # Keep soft side folds proud of the tucked hems on alternate layers.
        layer = shaped(
            coat,
            0.886 * w if line == "blanket" else w,
            d,
            thick,
            (
                (0, 0.915, 0.586, turn),
                (0.016, 0.986, 0.933, turn),
                (0.052, 1, 1, turn),
                (0.945, 1, 1, turn),
                (0.979, 0.973, 0.879, turn, folded * 0.011, 0),
                (1, 0.917, 0.49, turn, folded * 0.036, 0),
            ),
            z=i * thick,
            name=f"layer_{i}",
            axis="x",
        )
        yield layer
        if i == n // 2:
            yield Site("grasp_left", layer.name, ("grasp",), (0, -1, 0))
            yield Site("grasp_right", layer.name, ("grasp",), (0, 1, 0))
    if line == "pillowcase":
        yield rounded(coat, 0.288 * w, 0.904 * d, relief, 0.278 * w, 0, deck, "flap", corner=0.063)
        yield B(accent, 0.023 * w, 0.838 * d, relief * 0.844, 0.125 * w, 0, deck)
    elif line == "blanket":
        yield rounded(accent, 0.107 * w, 0.827 * d, relief, -0.324 * w, 0, deck, corner=0.08)
        for side in (-1, 1):
            yield from row(
                19,
                0.04 * d,
                rounded(
                    coat,
                    0.066 * w,
                    d * 0.027,
                    thick * 0.343,
                    side * 0.467 * w,
                    0,
                    deck - thick * 0.64,
                    corner=0.419,
                ),
                "y",
            )
    elif line == "bath_mat":
        yield from row(
            13,
            0.067 * w,
            rounded(coat, w * 0.049, 0.812 * d, relief, 0, 0, deck, corner=0.439, lip=0.229),
        )
    elif line in ("napkin", "dishcloth", "tea_cloth", "kitchen_towel"):
        # Bound perimeter on a napkin, weave stripes or a check on kitchen cloths.
        if line == "napkin":
            # The centre cloth sits flush with the binding to support a plate.
            yield rounded(coat, w * 0.816, d * 0.816, relief, 0, 0, deck, "field", corner=0.015)
        columns = {
            "napkin": (-0.415, 0.415),
            "dishcloth": (-0.383, -0.322, -0.268),
            "tea_cloth": (-0.37, -0.312, 0.312, 0.37),
            "kitchen_towel": (-0.374, -0.224, -0.075, 0.075, 0.224, 0.374),
        }[line]
        rows = () if line == "dishcloth" else columns
        for x in columns:
            yield B(
                accent,
                w * (0.011 if line == "napkin" else 0.023),
                0.847 * d,
                relief,
                x * w,
                0,
                deck,
            )
        for y in rows:
            yield B(accent, w * 0.841, 0.012 * d, 0.763 * relief, 0, y * d, deck)
    else:
        ends = (-1, 1) if line == "bath_towel" else (-1,)
        for side in ends:
            if line == "washcloth":
                yield rounded(accent, 0.84 * w, d * 0.135, relief, 0, -0.32 * d, deck, corner=0.045)
            else:
                for x, width in ((0.367, 0.061), (0.314, 0.016), (0.278, 0.009)):
                    yield B(accent, w * width, d * 0.813, relief, side * x * w, 0, deck)
