"""Build fresh functional components for each placed appliance."""


def components(place, aliases):
    from robophysics.functional import (
        Battery,
        Circuit,
        HeatPump,
        Latch,
        Resistor,
        Spring,
        Switch,
        Tank,
        ThermalMass,
        Trigger,
        Valve,
        Vent,
    )

    def bind(name, obj):
        key = f"{place.name}.{name}"
        if key in aliases:
            raise ValueError("Duplicate component name")
        aliases[key] = obj
        return obj

    kind = place.asset.behavior
    if kind == "spring_press":
        ram = aliases[f"{place.name}.stamp"]
        stroke = next(j.travel for j in place.asset.joints if j.name == "stamp")
        # Increase force by 10 N over the stroke. A small preload beyond
        # weight and guide friction seats the stamp at the upper stop.
        stiffness = 10 / stroke
        preload = ram.mass * 9.81 + ram.frictionloss + 0.6
        spring = Spring(ram, stiffness, rest=-preload / stiffness, damping=4)
        return [bind("return_spring", spring)]
    if kind == "powered":
        from .powered import circuit

        return circuit(place, aliases, bind)
    buttons = []
    if kind in ("keyboard", "microwave"):
        for j in place.asset.joints:
            if j.name.startswith("press_"):
                joint = aliases[f"{place.name}.{j.name}"]
                buttons.append(
                    bind("return_" + j.name, Spring(joint, 520, rest=-0.00015, damping=1.6))
                )
        if kind == "keyboard":
            return buttons
    if kind in ("signal", "latched", "water", "spring_water"):
        drive = {"signal": "control", "latched": "release"}.get(kind, "valve")
        joint = aliases[f"{place.name}.{drive}"]
        travel = next(j.travel for j in place.asset.joints if j.name == drive)
        parts = []
        if kind != "water":
            # Preload the return spring to keep the moving pad seated under gravity.
            torque = joint.pivot is not None
            parts.append(
                bind(
                    "return_spring",
                    Spring(
                        joint,
                        (1.5 if torque else 12) / travel,
                        rest=-travel * (0.14 if torque else (0.04 + joint.mass * 9.81 / 12)),
                        damping=0.12 if torque else 2,
                    ),
                )
            )
        if kind in ("water", "spring_water"):
            source = bind("supply", Tank(0.05, 0.02, volume=0.015, pressure=60000))
            basin = bind("basin", Tank(0.08, 0.025, overflow=True))
            parts.append(bind("flow", Valve(source, basin, 0.00001, handle=joint, one_way=True)))
        else:
            sensor = bind("sensor", Trigger(joint, 0.65 * travel, 0.25 * travel))
            if kind == "latched":
                parts.append(bind("latch", Latch(aliases[f"{place.name}.door"], sensor)))
            else:
                supply = bind("supply", Battery(12, 36000, 0.02))
                switch = bind("switch", Switch("+", "in", 0.01, trigger=sensor))
                load = bind("load", Resistor("in", "-", 120))
                parts.append(Circuit(supply, switch, load))
        return parts
    if kind == "sink":
        source = bind("supply", Tank(0.20, 0.08, volume=0.06, pressure=100000))
        basin = bind("basin", Tank(0.12, 0.016, overflow=True))
        waste = bind("waste", Tank(0.5, 0.12, elevation=-0.5))
        return [
            bind("tap", Valve(source, basin, 0.000014, opening=0, one_way=True)),
            bind("drain", Valve(basin, waste, 0.00016, opening=0, one_way=True)),
        ]

    watts = {"lamp": 9, "refrigerator": 100, "oven": 1900, "microwave": 850}[kind]
    supply = bind("supply", Battery(120, 360000, 0.02))
    if kind == "lamp":
        switch = bind("switch", Switch("+", "in", 0.01))
        load = bind("load", Resistor("in", "-", 120**2 / watts))
        return [Circuit(supply, switch, load)]

    door = aliases[f"{place.name}.door"]
    cooling = kind == "refrigerator"
    node = bind("inside", ThermalMass(2400 if cooling else 6000, 285.15 if cooling else 293.15))
    vent = Vent(door, node, 293.15, 1.2 if cooling else 5, 45)
    spring = bind("closer", Spring(door, 0.65, damping=0.28))
    if cooling:
        thermostat = bind("thermostat", Trigger(node, 279.15, 276.15))
        switch = bind("switch", Switch("+", "in", 0.01, trigger=thermostat))
        load = bind("load", Resistor("in", "-", 120**2 / watts))
        return [
            spring,
            vent,
            Circuit(supply, switch, load),
            bind("cooler", HeatPump(load, node, 293.15, 2)),
        ]
    switch = bind("switch", Switch("+", "enable", 0.01))
    if kind == "oven":
        sensor = bind("thermostat", Trigger(node, 473.15, 463.15))
    else:
        sensor = bind("open", Trigger(door, 0.02, 0.005))
    cutoff = bind("cutoff", Switch("enable", "in", 0.01, trigger=sensor, inverted=True))
    load = bind("load", Resistor("in", "-", 120**2 / watts, thermal=node))
    return [*buttons, spring, vent, Circuit(supply, switch, cutoff, load)]
