"""Size, grip, mass and action screening for reproducible object variants."""

import json
from functools import lru_cache
from importlib.resources import files
from math import isfinite
from numbers import Real


def _limits(values, length):
    if (
        not isinstance(values, (tuple, list))
        or len(values) != length
        or any(
            isinstance(n, bool) or not isinstance(n, Real) or not isfinite(n) or n < 0
            for n in values
        )
    ):
        raise ValueError("Expected finite non-negative dimensions")
    return tuple(values)


def fit_test(max_size_mm, grasp_mm, max_mass_g, interaction=None):
    """Validate requested limits once, even for an unknown or empty group."""
    envelope = _limits(max_size_mm, 3) if max_size_mm is not None else None
    grip = _limits(grasp_mm, 2) if grasp_mm is not None else None
    if grip and grip[0] > grip[1]:
        raise ValueError("Invalid grasp interval")
    if max_mass_g is not None:
        _limits([max_mass_g], 1)
    if interaction is not None and (not isinstance(interaction, str) or not interaction.strip()):
        raise ValueError("Expected a nonempty interaction name")

    def fits(size, span, mass, actions):
        return (
            (not envelope or all(a <= b for a, b in zip(size, envelope, strict=True)))
            and (not grip or (span is not None and grip[0] <= span <= grip[1]))
            and (max_mass_g is None or (mass is not None and 0 < mass <= max_mass_g))
            and (interaction is None or interaction in actions)
        )

    return fits


@lru_cache(maxsize=1)
def _measurements():
    # Keep the table out of unfiltered searches, including type and action queries.
    return json.loads(files("roboassets").joinpath("data", "model_fit.json").read_bytes())


def stock_filter(max_size_mm, grasp_mm, max_mass_g, interaction):
    """Screen catalog records. Missing measurements never satisfy a physical limit."""
    fits = fit_test(max_size_mm, grasp_mm, max_mass_g, interaction)
    if max_size_mm is None and grasp_mm is None and max_mass_g is None:
        if interaction is None:
            return None
        return lambda entry: interaction in entry.interactions

    table = _measurements()

    def accept(entry):
        # XYZ in mm, movable mass in grams and paired span in mm.
        row = table.get(entry.name)
        return row is not None and fits(row[:3], row[4], row[3], entry.interactions)

    return accept


def check_seed(seed, slot):
    if type(seed) is not int or seed < 0 or not isinstance(slot, str) or not slot.isascii():
        raise ValueError("Expected a non-negative integer seed and ASCII placement ID")


def pick(choices, seed, slot):
    # Specified explicitly so Studio can reproduce the choice without a Python PRNG.
    offset = 0
    for c in slot:
        offset = (31 * offset + ord(c)) & 0xFFFFFFFF
    return choices[(seed + offset) % len(choices)]
