"""Catalog groups with ready-to-use product displays."""

from . import containers, industry, instruments, interiors, market, transport

GROUPS = (
    *containers.GROUPS,
    *transport.GROUPS,
    *instruments.GROUPS,
    *interiors.GROUPS,
    *market.GROUPS,
    *industry.GROUPS,
)
