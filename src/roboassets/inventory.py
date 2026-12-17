"""Combine the task collections without building geometry during search."""

from . import implements, mechanisms, settings

DESIGNS = {}
for collection in (implements, settings, mechanisms):
    overlap = DESIGNS.keys() & collection.DESIGNS.keys()
    if overlap:
        raise ValueError(f"Duplicate task assets {overlap}")
    DESIGNS.update(collection.DESIGNS)
