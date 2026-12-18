"""Shipping packs. The grip is on the body, clear of tape and edge protectors."""

from ..construction import Block as B
from ..construction import Stock
from ..model import Finish, Marking
from ..robots.bodywork import panel
from .parts import grip, label, paper, rounded, shaped

kraft = Stock("paper", Finish((172, 125, 73), 0.529), 0.53)
ribbon = Stock("paper", Finish((236, 199, 99), 0.328), 0.53)


def _waybill(w, d, z, x, text, ref):
    yield B(paper, w, d, 0.582, x, 0, z, "label")
    yield label("label", text, style="paper", size=(0.942, 0.352), offset=(0, 0.204))
    yield Marking("routing", "label", ref, "top", (0.905, 0.329), (0, -0.201), "barcode")


def shipping(w, d, h, coat, n, line):
    lid = line in ("shoe_box", "shoe_carton", "gift_box", "gift_carton", "sample_box")
    wrap = line in ("book_mailer", "book_mailer@stock", "mailer", "padded_parcel")
    title = line.partition("@")[0].upper().replace("_", " ")
    code = f"{int(w):03d}{int(d):03d}{int(h):03d}{n:03d}"
    if lid:
        top = h - 1.2
        gift = line.startswith("gift")
        edge = 0.214 * h if gift else 0.304 * h
        base = top - edge + 0.91
        yield from grip(panel(coat, w - 3.72, d - 4.21, base, 0, 0, base / 2, 1.52), "x")
        yield panel(coat, w, d - 1.64, edge, 0, 0 if gift else 0.82, top - edge / 2, 1.52, "lid")
        if gift:
            # Tied paper band with two folded ends and a contrasting centre seal.
            yield B(ribbon, n, d, top + 0.32, z=0.132, name="ribbon")
            yield B(ribbon, w - 0.62, n, 0.641, z=top + 0.116)
            yield rounded(paper, n * 1.31, n * 1.09, 0.718, 0, 0, h - 0.718, "tag", corner=0.339)
            if line == "gift_carton":
                for side in (-1, 1):
                    yield B(paper, n * 0.109, d, top + 0.21, x=side * 0.668 * n, z=0.077)
        else:
            # Thumb openings in the removable end of the lid.
            yield rounded(
                kraft, n, 1.98, edge * 0.62, 0, -d / 2 + 0.99, top - edge, "pull", corner=0.387
            )
            yield B(
                paper,
                w * 0.271,
                1.314,
                edge * 0.621,
                w * 0.296,
                -d / 2 + 1.059,
                top - edge * 0.811,
                "size",
            )
            yield label("size", title, face="front", style="paper")
            if line == "shoe_carton":
                yield B(paper, 0.536 * w, d * 0.953, 1.23, 0, 0, top - 0.03)
            else:
                yield rounded(kraft, n, d * 0.17, 1.29, 0, 0, top - 0.09, corner=0.426)
        return
    if wrap:
        if line in ("mailer", "padded_parcel"):
            corner = 0.126 if line == "padded_parcel" else 0.058
            yield from grip(
                shaped(
                    coat,
                    w,
                    d,
                    h - 1.12,
                    (
                        (0, 0.849, 0.827, corner),
                        (0.078, 0.94, 0.884, corner),
                        (0.43, 1, 1, corner),
                        (0.589, 1, 1, corner),
                        (0.917, 0.932, 0.843, corner),
                        (1, 0.836, 0.751, corner),
                    ),
                ),
                "x",
            )
            yield B(kraft, w * 0.786, 0.097 * d, 1.184, 0, 0.289 * d, h - 1.184)
            yield from _waybill(w * 0.338, d * 0.415, h - 1.134, 0, title, code)
        else:
            # Fold-over book mailer with protective side rails and tear strip.
            yield from grip(
                rounded(coat, w - 0.942, d - 0.913, h - 1.994, corner=0.017, lip=0.019), "y"
            )
            for side in (-1, 1):
                yield B(coat, 0.059 * w, d, h * 0.968, side * w * 0.47, 0, 0.016 * h)
            yield B(coat, w, d * 0.923, 1.183, z=h - 2.079, name="flap")
            yield B(kraft, w * 0.96, d * 0.051, 0.979, 0, -d * 0.366, h - 0.979)
            if line == "book_mailer":
                yield B(kraft, n, d * 0.823, 0.827, -0.274 * w, 0, h - 0.943)
            yield from _waybill(0.352 * w, 0.491 * d, h - 0.951, w * 0.147, title, code)
        return
    # Corrugated carton with overlapping top flaps, plus strapping on heavy loads.
    # Keep the four vacuum cup seats on the palletizer's unobstructed datum.
    palletized = line == "large_parcel"
    deck = h * 0.99 if palletized else h - 1.344
    yield from grip(panel(coat, w, d - 1.66, deck, 0, 0, deck / 2, 1.31), "x", name="carton")
    if not palletized:
        for side in (-1, 1):
            yield B(coat, 0.491 * w, d * 0.985, 0.566, side * 0.251 * w, 0, deck - 0.02)
    tape = paper if line in ("sample_parcel", "return_box@stock", "equipment_parcel") else kraft
    yield B(tape, n, d, h - 0.066, 0, 0, 0.066, "tape")
    yield from _waybill(
        w * 0.239, d * 0.486, deck + (-0.025 if palletized else 0.533), w * 0.294, title, code
    )
    if line in ("sample_parcel", "parts_box", "courier_box", "return_box", "return_box@stock"):
        width = 0.29 * w
        yield B(paper, width, 0.77, 0.285 * h, -w * 0.306, -d / 2 + 0.691, 0.414 * h, "route")
        yield label(
            "route", "RETURN" if line.startswith("return") else "UP", face="front", style="badge"
        )
    if line in (
        "large_parcel",
        "parts_carton",
        "supply_carton",
        "equipment_parcel",
        "medium_parcel",
    ):
        straps = (-0.443, 0.443) if line in ("large_parcel", "equipment_parcel") else (-0.328,)
        for x in straps:
            yield B(tape, 0.037 * w, d, h * 0.997, x * w, 0, 0.001 * h)
    if line in ("supply_carton", "equipment_parcel"):
        for x in (-1, 1):
            for y in (-1, 1):
                yield B(kraft, 0.105 * w, 2, h * 0.943, x * 0.446 * w, y * (d / 2 - 1), h * 0.019)
    if line == "return_box":
        yield B(paper, 0.476 * w, d * 0.077, 0.477, -w * 0.205, d * 0.369, h - 0.915)
