"""Station schedules in installation order, viewed from inside the work aisle."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    back: str
    left: str = ""
    right: str = ""
    opposite: str = ""
    island: str = ""
    peninsula: bool = False
    annex: str = ""


# F cold storage, C coffee, W dishwasher, S sink, P prep, R range,
# D drawers, B base storage, T serving station. Each letter installs an
# independent case or appliance and its associated fixtures.
STATIONS = {
    "F": "fridge",
    "C": "coffee",
    "W": "washer",
    "S": "sink",
    "P": "prep",
    "R": "range",
    "D": "drawers",
    "B": "store",
    "T": "serve",
}

PLANS = {
    "one_wall": Plan("FCWSPRD"),
    "galley": Plan("FCRPD", opposite="DSWP"),
    "l_shape": Plan("FCRPD", left="DSWP"),
    "u_shape": Plan("DSWCB", left="DRP", right="BDF"),
    "prep_island": Plan("FCWSPRD", island="TDB"),
    "l_island": Plan("FCRPD", left="DSWP", island="TDB"),
    "wet_island": Plan("FCRPD", island="DSWP"),
    "peninsula": Plan("DRPCF", left="DSWP", island="TDB", peninsula=True),
    # Apartments and narrow through kitchens.
    "studio_alcove": Plan("FCRPSWD", annex="shelves"),
    "loft_dining": Plan("FCDRPSWB", annex="dining"),
    "railroad_flat": Plan("FCPRD", opposite="PWSDB", annex="shelves"),
    "condo_gallery": Plan("FCDSWP", opposite="BRPT", annex="nook"),
    "townhouse_passage": Plan("FCDRPT", opposite="TWSDB", annex="pantry"),
    # Two-wall kitchens, with the sink, range or storage on the return.
    "cottage_breakfast": Plan("FCDRP", left="PWSDB", annex="nook"),
    "bungalow_dining": Plan("FCWSDB", left="TRPD", annex="dining"),
    "ranch_corner": Plan("FCPSWD", left="BRDT", annex="pantry"),
    "garden_flat": Plan("FCRPDB", left="TWSDB", annex="shelves"),
    # Three runs. Leave the front of the U open to circulation.
    "courtyard": Plan("BSWCD", left="TRPD", right="BDF", annex="nook"),
    "split_level": Plan("DRPCB", left="PWSDB", right="TDF", annex="shelves"),
    "craftsman": Plan("BWSCP", left="DRBT", right="DBTF", annex="dining"),
    "suburban_horseshoe": Plan("DRPDCB", left="DSWP", right="TDBF", annex="pantry"),
    # Freestanding islands and seated counter returns.
    "farmhouse_table": Plan("FCDSWPRB", island="BTDB", annex="dining"),
    "loft_breakfast": Plan("FCPRDSWB", island="BDT", annex="nook"),
    "ranch_prep_island": Plan("FCWSPDRB", island="DPBT", annex="pantry"),
    "family_baking": Plan("FCDRPB", left="PWSDB", island="BDT", annex="dining"),
    "corner_breakfast": Plan("FCWSDB", left="DRPT", island="TDB", annex="nook"),
    "great_room": Plan("FCDRPBT", island="PWSDB", annex="dining"),
    "chef_island": Plan("FCPRDB", island="TWSDB", annex="pantry"),
    "townhouse_bar": Plan("BPRDCF", left="PWSDB", island="BDT", peninsula=True, annex="nook"),
    "family_peninsula": Plan("DWSBCF", left="BRPD", island="TDBP", peninsula=True, annex="dining"),
}

TEMPLATES = tuple(PLANS)
SIZES = ("compact", "standard", "generous", "wide", "grand")
# Preserve the original 24 plans and their 276,480 seed links.
ORIGINAL = 24
ORDER = tuple((t, i) for i in range(3) for t in TEMPLATES[:8]) + tuple(
    (t, i) for i in range(len(SIZES)) for t in TEMPLATES if i >= 3 or t not in TEMPLATES[:8]
)
