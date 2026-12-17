"""Catalog groups with ready-to-use product displays."""

from . import (
    catering,
    containers,
    drivetrain,
    industry,
    instruments,
    interiors,
    market,
    production,
    suites,
    transport,
)

GROUPS = (
    *containers.GROUPS,
    *transport.GROUPS,
    *instruments.GROUPS,
    *interiors.GROUPS,
    *market.GROUPS,
    *industry.GROUPS,
    *drivetrain.GROUPS,
    *production.GROUPS,
    *catering.GROUPS,
    *suites.GROUPS,
)
