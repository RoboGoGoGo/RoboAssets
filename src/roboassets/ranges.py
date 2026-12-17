"""Catalog groups with ready-to-use product displays."""

from . import (
    catering,
    containers,
    drivetrain,
    fixture_grid,
    fleet,
    groceries,
    industry,
    instruments,
    interiors,
    market,
    production,
    suites,
    supermarket,
    transport,
)

GROUPS = (
    *fleet.GROUPS,
    *supermarket.GROUPS,
    *groceries.GROUPS,
    *fixture_grid.GROUPS,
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
