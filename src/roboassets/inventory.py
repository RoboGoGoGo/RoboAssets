"""Read declarative parts and joints. Only built-in generators are allowed."""

import json
from importlib.resources import files

from . import (
    architecture,
    catering,
    construction,
    everyday,
    fixture_grid,
    flatware,
    food_storage,
    mechanisms,
    production,
    ranges,
    suites,
    supermarket,
)
from .automation import AUTOMATION_PARTS
from .barista import BARISTA
from .cell_equipment import CELL_EQUIPMENT
from .construction import Block, Motion, Stock, register, rod, row
from .consumer import PRODUCTS
from .flight_kit import FLIGHT_KIT
from .flooring import FLOORS
from .grasp_lab import GRASP_EQUIPMENT
from .handling import HANDLING
from .horticulture import HORTICULTURE
from .marine import MARINE_EQUIPMENT
from .molded import MOLDED
from .music import STAGE
from .plant import PLANT
from .recording import RECORDING
from .robots import ROBOT_MODELS
from .rooftop import ROOFTOP
from .room_details import ROOM_DETAILS, WORKTOP_SPACERS
from .site_equipment import SITE_EQUIPMENT
from .terrain import TERRAIN
from .toolroom import TOOLROOM
from .turning import TURNING
from .ward import WARD

_STOCK = {k: v for k, v in vars(construction).items() if isinstance(v, Stock)}


def _block(record):
    shape, material, *args = record
    if shape == "box":
        return Block(_STOCK[material], *args)
    if shape == "rod":
        return rod(_STOCK[material], *args)
    raise ValueError(f"Unknown shape {shape!r}")


def _members(records):
    for part in records:
        if part[0] == "row":
            _, axis, n, pitch, member = part
            if axis not in ("x", "y", "z") or type(n) is not int or n < 1:
                raise ValueError("Expected a positive row count and coordinate axis")
            yield from row(n, pitch, _block(member), axis)
        else:
            yield _block(part)


def _motion(spec):
    hinge = "pivot" in spec
    if ("radians" in spec) != hinge or ("stroke_mm" in spec) == hinge:
        raise ValueError("Use stroke_mm for slides or pivot and radians for hinges")
    return Motion(
        spec["name"],
        tuple(spec["axis"]),
        spec["radians" if hinge else "stroke_mm"],
        spec["grams"],
        tuple(_members(spec["parts"])),
        spec.get("resistance", 0.04),
        tuple(spec["pivot"]) if hinge else None,
    )


def _collection(key, *, previous=False):
    path = files("roboassets").joinpath("data", key + ".json")
    result = {}
    for group in json.loads(path.read_text(encoding="utf-8")):
        add = register(result, group["environment"], group["family"])
        for model in group["models"]:
            name = model["id"]
            if model.get("formed"):
                from .collection import cheese_planes

                if not previous:
                    result[name] = cheese_planes.design(name)
                    continue
                model = model["previous"]
            if model.get("pressed"):
                result[name] = flatware.design(name)
            elif "socket" in model:
                stock, depth, *slots = model["socket"]
                mechanisms.socket(add, name, _STOCK[stock], depth, *slots)
            elif "enclosure" in model:
                w, d, h, stock, door, mass = model["enclosure"]
                mechanisms.enclosure(
                    add,
                    name,
                    w,
                    d,
                    h,
                    _STOCK[stock],
                    _STOCK[door],
                    mass,
                    *_members(model["inside"]),
                )
            else:
                add(
                    name,
                    model.get("grams", 0),
                    " ".join(model["actions"]),
                    *_members(model["parts"]),
                    *map(_motion, model.get("joints", ())),
                    behavior=model.get("behavior"),
                )
    return result


COLLECTIONS = {key: _collection(key) for key in ("implements", "settings", "mechanisms")}
COLLECTIONS["food_storage"] = food_storage.designs()
COLLECTIONS["supermarket"] = supermarket.FIXTURES
COLLECTIONS["architecture"] = architecture.FIXTURES
COLLECTIONS["fixture_grid"] = fixture_grid.FIXTURES
COLLECTIONS["production"] = production.FIXTURES
COLLECTIONS["catering"] = catering.FIXTURES
COLLECTIONS["suites"] = suites.FIXTURES
COLLECTIONS["room_floors"] = FLOORS
COLLECTIONS["room_decor"] = ROOM_DETAILS
COLLECTIONS["worktop_spacers"] = WORKTOP_SPACERS
COLLECTIONS["robots"] = ROBOT_MODELS
COLLECTIONS["automation_parts"] = AUTOMATION_PARTS
COLLECTIONS["site_equipment"] = SITE_EQUIPMENT
COLLECTIONS["toolroom_equipment"] = TOOLROOM
COLLECTIONS["turning_equipment"] = TURNING
COLLECTIONS["recording_equipment"] = RECORDING
COLLECTIONS["stage_equipment"] = STAGE
COLLECTIONS["grasp_equipment"] = GRASP_EQUIPMENT
COLLECTIONS["greenhouse_equipment"] = HORTICULTURE
COLLECTIONS["coffee_equipment"] = BARISTA
COLLECTIONS["terrain_equipment"] = TERRAIN
COLLECTIONS["marine_equipment"] = MARINE_EQUIPMENT
COLLECTIONS["plant_equipment"] = PLANT
COLLECTIONS["flight_equipment"] = FLIGHT_KIT
COLLECTIONS["rooftop_equipment"] = ROOFTOP
COLLECTIONS["stock_handling"] = HANDLING
COLLECTIONS["ward_equipment"] = WARD
COLLECTIONS["cell_equipment"] = CELL_EQUIPMENT
COLLECTIONS["molded_bottles"] = MOLDED
COLLECTIONS["consumer"] = PRODUCTS
for group in (*everyday.COLLECTIONS, *ranges.GROUPS):
    if group.family in COLLECTIONS:
        raise ValueError(f"Duplicate collection {group.family}")
    COLLECTIONS[group.family] = group.items
DESIGNS = {}
for entries in COLLECTIONS.values():
    overlap = DESIGNS.keys() & entries.keys()
    if overlap:
        raise ValueError(f"Duplicate task assets {overlap}")
    DESIGNS.update(entries)
