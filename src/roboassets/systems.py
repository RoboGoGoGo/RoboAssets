"""Build fresh functional components for each placed appliance."""


def components(place, aliases):
    from robophysics.functional import (
        Battery,
        Circuit,
        HeatPump,
        Latch,
        Resistor,
        Switch,
        Tank,
        ThermalMass,
        Trigger,
        Valve,
        Vent,
    )

    from .cooking import BURNERS, burner_components, is_gas_range, radiant_components

    def bind(name, obj):
        key = f"{place.name}.{name}"
        if key in aliases:
            raise ValueError("Duplicate component name")
        aliases[key] = obj
        return obj

    kind = place.asset.behavior
    if kind in ("spring_press", "keyboard", "ejector", "swivel", "rolling_wheel"):
        return []
    if kind == "garlic_press":
        from .collection.koncis_press import REMOVE_AT, basket_guide

        opened = bind(
            "opened", Trigger(aliases[f"{place.name}.lever"], REMOVE_AT, REMOVE_AT - 1e-10)
        )
        return [bind("basket_guide", basket_guide(aliases[f"{place.name}.basket"], opened))]
    if kind == "locking_tongs":
        stop = place.asset.joints[0].travel
        release = bind(
            "released", Trigger(aliases[f"{place.name}.release"], stop - 0.00025, stop - 0.00055)
        )
        return [
            bind(key + "_lock", Latch(aliases[f"{place.name}.{key}"], release))
            for key in ("left", "right")
        ]
    if kind == "powered":
        from .powered import circuit

        return circuit(place, aliases, bind)
    if kind in ("signal", "latched", "water", "spring_water"):
        drive = {"signal": "control", "latched": "release"}.get(kind, "valve")
        joint = aliases[f"{place.name}.{drive}"]
        travel = next(j.travel for j in place.asset.joints if j.name == drive)
        parts = []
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
        valves = [
            bind("tap", Valve(source, basin, 0.000014, opening=0, one_way=True)),
            bind("drain", Valve(basin, waste, 0.00016, opening=0, one_way=True)),
        ]

        # Preserve the old external tap input for saved controllers. The two
        # levers share the same finite supply and meter separate inlet flows.
        for name in ("hot", "cold"):
            joint = aliases.get(f"{place.name}.{name}")
            if joint is not None:
                valves.append(
                    bind(
                        name + "_water", Valve(source, basin, 0.0000065, handle=joint, one_way=True)
                    )
                )
        return valves

    watts = {"lamp": 9, "refrigerator": 100, "oven": 1900, "microwave": 850, "dishwasher": 1200}[
        kind
    ]
    supply = bind("supply", Battery(120, 360000, 0.02))
    if kind == "lamp":
        switch = bind("switch", Switch("+", "in", 0.01))
        load = bind("load", Resistor("in", "-", 120**2 / watts))
        return [Circuit(supply, switch, load)]

    door = aliases[f"{place.name}.door"]
    cooling = kind == "refrigerator"
    node = bind("inside", ThermalMass(2400 if cooling else 6000, 285.15 if cooling else 293.15))
    if cooling:
        thermostat = bind("thermostat", Trigger(node, 279.15, 276.15))
        switch = bind("switch", Switch("+", "in", 0.01, trigger=thermostat))
        load = bind("load", Resistor("in", "-", 120**2 / watts))
        # A common thermal volume exchanges air through every moving front.
        # Divide standby leakage across openings, keeping the original total.
        vents = [
            Vent(aliases[f"{place.name}.{j.name}"], node, 293.15, 1.2 / len(place.asset.joints), 45)
            for j in place.asset.joints
        ]
        return [
            *vents,
            Circuit(supply, switch, load),
            bind("cooler", HeatPump(load, node, 293.15, 2)),
        ]
    vent = Vent(door, node, 293.15, 5, 45)
    switch = bind("switch", Switch("+", "enable", 0.01))
    if kind == "oven":
        sensor = bind("thermostat", Trigger(node, 473.15, 463.15))
    else:
        sensor = bind("open", Trigger(door, 0.02, 0.005))
    cutoff = bind("cutoff", Switch("enable", "in", 0.01, trigger=sensor, inverted=True))
    load = bind("load", Resistor("in", "-", 120**2 / watts, thermal=node))
    components = [vent, Circuit(supply, switch, cutoff, load)]
    if is_gas_range(place.asset):
        components.extend(burner_components(place, aliases, bind))
    elif kind == "oven" and BURNERS.keys() <= {j.name for j in place.asset.joints}:
        components.extend(radiant_components(place, aliases, bind))
    return components
