"""Build fresh functional components for each placed appliance."""


def components(place, aliases):
    from robophysics.functional import (
        Battery,
        Circuit,
        HeatPump,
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
    return [spring, vent, Circuit(supply, switch, cutoff, load)]
