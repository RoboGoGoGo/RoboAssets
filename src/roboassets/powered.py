"""Dimensioned appliance and electronics designs with independently wired loads."""

from dataclasses import replace

from . import construction as c
from .kits import _stock, data

POWERED = data("powered")
_VERBS = {
    "heat": "heat",
    "motor": "rotate",
    "pump": "dispense",
    "linear": "slide",
    "sound": "tune",
    "light": "illuminate",
    "pulse": "signal",
    "burner": "ignite",
    "screw": "tighten",
    "meter": "measure",
}


def reference_spec(name):
    spec = POWERED[name]
    sites = [
        ["control", "switch", "press switch", [0, -1, 0]],
        ["display", "display", "read", [0, -1, 0]],
    ]
    for link, _, _, _, parts, _ in spec["drives"][1:]:
        actions = {
            "lid": "grasp open close",
            "shaft": "rotate",
            "carriage": "slide",
            "tuner": "turn tune",
            "dial": "turn adjust",
            "valve": "turn regulate",
            "ram": "press compress",
        }[link]
        sites.append([link, parts[0][0], actions])
    return {
        "source": name,
        "fidelity": "L2",
        "sites": sites,
        "print": [
            ["display", "display", "OFF", "front", "display", [0.9, 0.8]],
            ["power", "switch", "I / O", "front", "key", [0.78, 0.71]],
        ],
    }


def entry(name, record):
    from .library import Entry

    mechanisms = tuple(sorted({"hinge" if row[-1] else "slide" for row in record["drives"]}))
    has_dial = any(row[0] in ("dial", "valve", "tuner") for row in record["drives"])
    blocks = [*record["parts"], *(b for drive in record["drives"] for b in drive[4])]
    materials = tuple(sorted({_stock(row[1]).material for row in blocks}))
    return Entry(
        name,
        record["family"],
        "articulated",
        "kitchen" if record["family"] == "appliances" else "workplace",
        (
            "press",
            "switch",
            _VERBS[record["kind"]],
            *(("turn",) if has_dial else ()),
            *(("cool",) if "fan" in record else ()),
        ),
        materials,
        mechanisms,
        "powered",
    )


def _block(record):
    name, stock, *dims = record
    return c.Block(_stock(stock), *dims, name=name, round_axis=stock.partition(":")[2] or None)


def build(name):
    spec = POWERED[name]
    drives = []
    for link, axis, travel, mass, group, pivot in spec["drives"]:
        direction = tuple(
            (-1 if axis.startswith("-") else 1) if axis.endswith(k) else 0 for k in "xyz"
        )
        resistance = {"shaft": 0.0005, "control": 0.18, "carriage": 0.85}.get(link, 0.04)
        drives.append(
            c.Motion(link, direction, travel, mass, tuple(map(_block, group)), resistance, pivot)
        )
    design = c.Design(
        spec["family"], "", (), 0, tuple(map(_block, spec["parts"])), tuple(drives), None
    )
    model = design.build(name)
    joints = tuple(replace(j, damping=0.0018) if j.name == "shaft" else j for j in model.joints)
    return replace(model, joints=joints)


def circuit(place, aliases, bind):
    from robophysics.functional import (
        Battery,
        Burner,
        Circuit,
        Conductor,
        Fan,
        Motor,
        Pump,
        Resistor,
        Rheostat,
        Rotor,
        Spring,
        Switch,
        Tank,
        ThermalMass,
        Trigger,
        Valve,
    )

    spec = POWERED[place.asset.name]
    kind = spec["kind"]
    voltage, watts, *extra = spec["power"]

    def joint(key):
        return aliases[f"{place.name}.{key}"]

    button = joint("control")
    travel = button.limits[1]
    sensor = bind("sensor", Trigger(button, 0.65 * travel, 0.25 * travel))
    supply = bind("supply", Battery(voltage, 14400, 0.025))
    branches = [bind("switch", Switch("+", "bus", 0.01, trigger=sensor))]
    systems = []
    source = "bus"
    resistance = voltage**2 / watts
    if spec["guard"]:
        guard = bind("open", Trigger(joint("lid"), 0.04, 0.01))
        branches.append(
            bind("interlock", Switch(source, "safe", 0.01, trigger=guard, inverted=True))
        )
        source = "safe"
    if any(j.name == "dial" for j in place.asset.joints):
        branches.append(
            bind("regulator", Rheostat(source, "regulated", 0.01, joint("dial"), resistance * 1.5))
        )
        source = "regulated"
    if kind == "burner":
        rating, efficiency, capacity = extra
        pan = bind("pan", ThermalMass(910, 293.15))
        load = Resistor(source, "-", resistance)
        systems.extend(
            (
                bind("burner", Burner(load, joint("valve"), pan, capacity, rating, efficiency)),
                bind("loss", Conductor(pan, 293.15, 3.7)),
            )
        )
    elif kind == "heat":
        capacity, limit = extra
        plate = bind("plate", ThermalMass(capacity, 293.15))
        control = bind("thermostat", Trigger(plate, limit, limit - 5))
        branches.append(
            bind("cutoff", Switch(source, "heater", 0.01, trigger=control, inverted=True))
        )
        load = Resistor("heater", "-", resistance, thermal=plate)
        systems.append(bind("loss", Conductor(plate, 293.15, watts / (2 * (limit - 293.15)))))
    elif kind in ("motor", "pump", "linear", "screw"):
        drive = joint("carriage" if kind == "linear" else "shaft")
        load = Motor(source, "-", resistance, drive, extra[0])
        if kind in ("motor", "pump"):
            systems.append(Rotor(drive))
        if "fan" in spec:
            target = bind("target", ThermalMass(110, 343.15))
            systems.extend(
                (
                    bind("air", Fan(drive, target, 293.15, *spec["fan"])),
                    bind("passive", Conductor(target, 293.15, 0.45)),
                )
            )
        if kind == "screw":
            systems.append(bind("return_spring", Spring(drive, 0.002, rest=-4)))
        if kind == "linear":
            systems.append(bind("return_spring", Spring(drive, 15, damping=3)))
        if kind == "pump":
            tank = bind("reservoir", Tank(0.010, 0.0015, volume=0.001))
            cup = bind("drink", Tank(0.004, 0.0004, elevation=0.14, overflow=True))
            pump = bind("pump", Pump(drive, 28, efficiency=0.66))
            systems.append(bind("brew", Valve(tank, cup, 1.8e-6, pump=pump)))
    else:
        load = Resistor(source, "-", resistance)
        if kind == "pulse":
            systems.append(bind("return_spring", Spring(button, 650, rest=-0.0004, damping=1)))
    branches.append(bind("load", load))
    return [*systems, Circuit(supply, *branches)]
