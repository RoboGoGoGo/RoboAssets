"""Build the Studio residential designer with shared recipe and fixture controls."""

from export_kitchen_studio import TARGET, export

from roboassets.kitchen_design import ROOM_ROBOTS, park_robot
from roboassets.residential import AISLE, HOUSEHOLDS, ORDER, SURFACES, VARIATIONS, dimensions, slots


def homes(row):
    plans = []
    for i, (template, size) in enumerate(ORDER):
        width, depth = dimensions(template, size)
        inventory = []
        for slot in slots(template, size):
            base = row(slot.choices[0])
            item = {"base": base, "minimum": slot.minimum}
            if len(slot.choices) > 1:
                item.update(offset=slot.offset, options=[row(p) for p in slot.choices])
            inventory.append(item)
        entry = width - AISLE / 2
        plans.append(
            {
                "template": template,
                "size": size,
                "seed": i,
                "aisle": AISLE,
                "inventory": inventory,
                "rows": [s["base"] for s in inventory if s["minimum"] <= 2],
                "robots": {id: row(park_robot(id, (entry, -depth + 0.64))) for id in ROOM_ROBOTS},
                "route": [[entry, -depth + 0.64], [entry, -0.50]],
                "stocks": {"furnished": {}},
                "wash": {},
                "positions": [{}],
            }
        )
    return plans, []


if __name__ == "__main__":
    export(TARGET.with_name("homes.zip"), homes, SURFACES, VARIATIONS, len(ORDER), HOUSEHOLDS)
