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
    if name == "espresso_machine":
        sites.extend(
            [
                ["portafilter", "filter_handle", "grasp turn"],
                ["steam_wand", "nozzle", "grasp rotate"],
                ["water_tank", "tank_grip", "grasp slide refill"],
                ["left_outlet", "jet0", "dispense", [0, 0, -1]],
                ["right_outlet", "jet1", "dispense", [0, 0, -1]],
            ]
        )
    elif name == "slot_toaster":
        sites.append(["dial", "knob", "turn adjust"])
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

    motions = {"hinge" if row[-1] else "slide" for row in record["drives"]}
    extra_rotary = name in ("slot_toaster", "espresso_machine")
    if extra_rotary:
        motions.add("hinge")
    mechanisms = tuple(sorted(motions))
    has_dial = extra_rotary or any(row[0] in ("dial", "valve", "tuner") for row in record["drives"])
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
            *(("slide", "refill") if name == "espresso_machine" else ()),
            *(("cool",) if "fan" in record else ()),
        ),
        materials,
        mechanisms,
        "powered",
    )


def _block(record):
    name, stock, *dims = record
    return c.Block(_stock(stock), *dims, name=name, round_axis=stock.partition(":")[2] or None)


def _frame(name):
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


def build(name, *, fixed_tank=False):
    from .model import Joint

    model = _frame(name)
    if name not in ("slot_toaster", "espresso_machine"):
        return model
    parts = {p.name: p for p in model.parts}
    joints = list(model.joints)
    if name == "espresso_machine":
        if not fixed_tank:
            # Open-top cartridge. The runner ends at the left edge of the
            # machine, leaving the detached tank upright on the counter.
            parts["tank"] = replace(
                parts["tank"],
                center=(0, 0.160, 0.2015),
                size=(0.124, 0.044, 0.255),
                link="water_tank",
                mass=0.18,
            )

            def trim(key, center, size, mass):
                parts[key] = replace(
                    parts["base"],
                    name=key,
                    center=center,
                    size=size,
                    link="water_tank" if mass else "fixed",
                    mass=mass,
                    bevel=min(size) * 0.23,
                )

            trim("tank_foot", (0, 0.16, 0.037), (0.124, 0.044, 0.074), 0.088)
            trim("tank_socket", (0.071, 0.155, 0.052), (0.018, 0.04, 0.042), 0)
            grip = (-0.051, 0.16, 0.35)
            trim("tank_grip", grip, (0.013, 0.044, 0.010), 0.012)
            for i, y in enumerate((0.141, 0.179)):
                trim(f"tank_post{i}", (-0.051, y, 0.337), (0.013, 0.006, 0.016), 0.005)
            joints.append(Joint("water_tank", (-1, 0, 0), 0.190, grip, damping=5, resistance=2))
        # Unlock towards the user. Both spouts leave the cup with the basket.
        for key, mass in (
            ("filter_handle", 0.137),
            ("collar", 0.24),
            ("jet0", 0.02),
            ("jet1", 0.02),
        ):
            parts[key] = replace(parts[key], link="portafilter", mass=mass)
        parts["group"] = replace(
            parts["group"], center=(0, -0.045, 0.276), size=(0.08, 0.08, 0.038)
        )
        parts["collar"] = replace(
            parts["collar"], center=(0, -0.045, 0.249), size=(0.078, 0.078, 0.016)
        )
        grip = (0.105, -0.045, 0.246)
        parts["filter_handle"] = replace(
            parts["filter_handle"], center=grip, size=(0.137, 0.025, 0.020)
        )
        joints.append(
            Joint(
                "portafilter",
                (0, 0, -1),
                1.05,
                grip,
                (0, -0.045, 0.249),
                damping=0.08,
                resistance=0.12,
            )
        )
        for key, mass in (("wand", 0.063), ("nozzle", 0.019)):
            parts[key] = replace(parts[key], link="steam_wand", mass=mass)
        joints.append(
            Joint(
                "steam_wand",
                (-1, 0, 0),
                0.68,
                parts["nozzle"].center,
                (-0.087, -0.057, 0.295),
                damping=0.03,
                resistance=0.09,
            )
        )
    else:
        center = (-0.091, -0.104, 0.054)
        parts["knob"] = replace(parts["knob"], center=center, link="dial", mass=0.018)
        joints.append(
            Joint(
                "dial",
                (0, -1, 0),
                4.19,
                (-0.091, -0.108, 0.065),
                center,
                damping=0.012,
                resistance=0.02,
            )
        )
    return replace(model, parts=tuple(parts.values()), joints=tuple(joints))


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
        Switch,
        Tank,
        ThermalMass,
        Trigger,
        Valve,
    )

    spec = place.asset.drive
    kind = spec.kind
    voltage, watts, extra = spec.voltage, spec.watts, spec.parameters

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
    if "portafilter" in {j.name for j in place.asset.joints} and kind == "pump":
        unlocked = bind("unlocked", Trigger(joint("portafilter"), 0.04, 0.01))
        branches.append(
            bind("basket_lock", Switch(source, "locked", 0.01, trigger=unlocked, inverted=True))
        )
        source = "locked"
    cartridge = any(j.name == "water_tank" for j in place.asset.joints)
    if cartridge:
        removed = bind("removed", Trigger(joint("water_tank"), 0.002, 0.0005))
        branches.append(
            bind("tank_lock", Switch(source, "docked", 0.01, trigger=removed, inverted=True))
        )
        branches.append(bind("cup_lock", Switch("docked", "ready", 0.01, closed=True)))
        source = "ready"
    if spec.guard:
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
        if spec.fan:
            target = bind("target", ThermalMass(110, 343.15))
            systems.extend(
                (
                    bind("air", Fan(drive, target, 293.15, *spec.fan)),
                    bind("passive", Conductor(target, 293.15, 0.45)),
                )
            )
        if kind == "pump":
            if cartridge:
                # The pressure model uses a fixed reference head at the outlet.
                # The metering chamber stops accepting water at one 40 mL shot.
                tank = bind(
                    "reservoir", Tank(0.114 * 0.036, 0.001, volume=0.001, mount=joint("water_tank"))
                )
                cup = bind("drink", Tank(0.004, 40e-6, elevation=0.25))
            else:
                tank = bind("reservoir", Tank(0.010, 0.0015, volume=0.001))
                cup = bind("drink", Tank(0.004, 0.0004, elevation=0.14, overflow=True))
            pump = bind("pump", Pump(drive, 28, efficiency=0.66))
            systems.append(
                bind("brew", Valve(tank, cup, 0.46e-6 if cartridge else 1.8e-6, pump=pump))
            )
    else:
        load = Resistor(source, "-", resistance)
    branches.append(bind("load", load))
    return [*systems, Circuit(supply, *branches)]
