"""Pairs with independent arms and a storage lock."""

from . import locking_tongs, serving_tongs

TONGS = {
    locking_tongs.OXO: locking_tongs,
    serving_tongs.TILLAMPAD: serving_tongs,
}
