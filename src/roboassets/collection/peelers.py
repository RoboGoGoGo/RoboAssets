"""Catalog stations for free handles and their corresponding swivel rigs."""

from . import green_peeler, peeler, swivel_peeler, vardefull, y_peeler

PEELERS = {
    peeler.VARDAGEN: peeler,
    y_peeler.OXO: y_peeler,
    swivel_peeler.OXO: swivel_peeler,
    vardefull.VARDEFULL: vardefull,
    green_peeler.UPPFYLLD: green_peeler,
}

# The green UPPFYLLD has neither a cupped eyer nor a pointed tip.
EYE_REMOVERS = frozenset((peeler.VARDAGEN, y_peeler.OXO, swivel_peeler.OXO, vardefull.VARDEFULL))
