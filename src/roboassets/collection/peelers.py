"""Catalog stations for free handles and their corresponding swivel rigs."""

from . import peeler, swivel_peeler, vardefull, y_peeler

PEELERS = {
    peeler.VARDAGEN: peeler,
    y_peeler.OXO: y_peeler,
    swivel_peeler.OXO: swivel_peeler,
    vardefull.VARDEFULL: vardefull,
}
