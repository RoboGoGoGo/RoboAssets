"""Catalog of original mechanisms. Append new drawings in release order."""

from .originals import (
    arden,
    bower,
    bramble,
    cairn,
    ferry,
    finch,
    gale,
    gull,
    kestrel,
    kite,
    linden,
    meridian,
    oriole,
    pinion,
    pipit,
    porter,
    relay,
    rill,
    rook,
    sora,
    strait,
    tandem,
    tern,
    vesper,
    wren,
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
    wren.design,
    linden.design,
    rook.design,
    porter.design,
    gull.design,
    relay.design,
    strait.design,
    bower.design,
    bramble.design,
    kite.design,
    gale.design,
    tern.design,
    vesper.design,
    pinion.design,
)
INDEX = {design.name: design for design in ORIGINALS}
if len(INDEX) != len(ORIGINALS):
    raise ValueError("Duplicate Workbench identifier")
DESIGNS = {d.name: d.build for d in ORIGINALS}
MAPPED = {d.name for d in ORIGINALS if d.mapped}
FINE_TURNING = {d.name for d in ORIGINALS if d.fine_turning}
