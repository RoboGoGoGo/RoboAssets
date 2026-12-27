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
    praline,
    quince,
    ribbon,
    saffron,
    scripta,
    silken,
    tambour,
    vireo,
)

DRAWINGS = (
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


def names():
    return tuple(d.build().name for d in DRAWINGS)


def load(name):
    """Build a fresh model directly from the named equipment drawing."""
    for drawing in DRAWINGS:
        if name.startswith(drawing.__name__.split(".")[-1] + "_"):
            model = drawing.build()
            if name == model.name:
                return model
    raise KeyError(name)
