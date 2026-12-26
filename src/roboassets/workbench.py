"""Catalog of original mechanisms. Append new drawings in release order."""

from .originals import (
    arden,
    cairn,
    ferry,
    finch,
    kestrel,
    meridian,
    oriole,
    pipit,
    rill,
    sora,
    tandem,
)

ORIGINALS = (
    kestrel.design,
    oriole.design,
    tandem.design,
    cairn.design,
    ferry.design,
    sora.design,
    arden.design,
    finch.design,
    pipit.design,
    rill.design,
    meridian.design,
)
INDEX = {design.name: design for design in ORIGINALS}
if len(INDEX) != len(ORIGINALS):
    raise ValueError("Duplicate Workbench identifier")
DESIGNS = {d.name: d.build for d in ORIGINALS}
MAPPED = {d.name for d in ORIGINALS if d.mapped}
FINE_TURNING = {d.name for d in ORIGINALS if d.fine_turning}
