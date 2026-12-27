"""Reviewable equipment with native joints, independent of the base release."""

from . import (
    bryn,
    camellia,
    cirque,
    cloverleaf,
    fettuccia,
    garnet,
    hazel,
    icing,
    lento,
    lotte,
    maris,
    minnow,
    pippin,
    praline,
    quince,
    ribbon,
    saffron,
    scripta,
    silken,
    tambour,
    vireo,
)
from .review import ACTIVE, EXTENDED

DRAWINGS = (
    pippin,
    quince,
    maris,
    hazel,
    vireo,
    silken,
    bryn,
    icing,
    fettuccia,
    cloverleaf,
    tambour,
    lotte,
    cirque,
    saffron,
    garnet,
    lento,
    scripta,
    ribbon,
    minnow,
    praline,
    camellia,
)


def names(scope="all"):
    """List all equipment or just the active or extended fixtures."""
    if scope not in ("active", "extended", "all"):
        raise ValueError("Choose active, extended or all")
    ids = tuple(d.build().name for d in DRAWINGS)
    if scope == "all":
        return ids
    return tuple(name for name in ids if (name in ACTIVE) == (scope == "active"))


def assessment(name):
    """Return the review outcome and evidence for a named fixture."""
    if name in ACTIVE:
        return "active", ACTIVE[name]
    if name in EXTENDED:
        return "extended", EXTENDED[name]
    load(name)
    return "extended", "Awaiting individual review."


def load(name):
    """Build a fresh model directly from the named equipment drawing."""
    for drawing in DRAWINGS:
        if name.startswith(drawing.__name__.split(".")[-1] + "_"):
            model = drawing.build()
            if name == model.name:
                return model
    raise KeyError(name)
