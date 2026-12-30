"""Small reference controllers driven by physical switch travel and touch coordinates."""

from dataclasses import replace
from math import ceil, cos, pi, sin

from .appliances import WASH_KEYS
from .cooking import BURNERS
from .dynamics import bind_dynamics
from .model import Asset, Finish, Part
from .powered import POWERED
from .reference import reference, reference_id, references
from .refrigerators import DESIGNS as REFRIGERATORS
from .scene import Place, make_world
from .wash import Dishwasher

_FIXTURES = {"oven", "sink", "dishwasher", *REFRIGERATORS}


class Device:
    """An isolated instrumented device. Advance with step so no switch edges are skipped."""

    def __init__(self, name, *, dt=0.002, **options):
        model = name if isinstance(name, Asset) else None
        if model is not None:
            if options:
                raise ValueError("Customize the loaded model before constructing a Device")
            name = model.name if model.name in _FIXTURES else reference_id(model.name)
            if not model.sites:
                raise ValueError("A device requires an annotated reference model")
        fixture = name in _FIXTURES
        if fixture and model is None:
            from .library import load
            from .variants import customize

            model = customize(load(name, fidelity="L2"), **options)
        if (
            not fixture
            and name not in ("smartphone", "laptop")
            and name not in references(fidelity="L2")
        ):
            raise ValueError("No reference controller")
        self.name = name
        self.place = Place("device", model if model is not None else reference(name, **options))
        self.drive = bind_dynamics(self.place.asset).drive
        if (fixture or name in references(fidelity="L2")) and self.place.asset.fidelity != "L2":
            raise ValueError("A working controller requires L2")
        self.world = make_world([self.place], dt=dt)
        self.keys = {
            j.name[6:]: j.travel for j in self.place.asset.joints if j.name.startswith("press_")
        }
        self.labels = {m.name: m.text for m in self.place.asset.markings}
        self.reset()

    def reset(self):
        self.world.reset()
        if self.name == "dishwasher":
            self.wash = Dishwasher(self)
            self._driving_arm = False
        if self.name == "espresso_machine":
            self.cup_present = True
        self.text = ""
        self.running = False
        self.remaining = 0.0
        self.program = "Normal"
        self._held = set()
        self._shift = False
        self.screen = self.labels.get("display", "")
        if self.name == "oven":
            self._timer = 0.0
            self._demand = False
            self.setpoint = 80.0
            self.screen = "20 °C"
        if self.name == "sink":
            self.outlet_temperature = None
            self.screen = "OFF"
        if self.place.asset.behavior == "refrigerator":
            self.screen = f"{self.place.state(self.world)['inside.temperature'] - 273.15:.1f} °C"

    def _key(self, key):
        if self.name == "keyboard":
            char = self.labels.get(key, " ")
            if char == "⇧":
                self._shift = not self._shift
            else:
                self.text += "\n" if char == "↵" else char if self._shift else char.lower()
                self._shift = False
            return
        # Appliance keypad positions are physical, independent of translated legends.
        k = int(key.split("_")[-1])
        if self.name == "dishwasher":
            if k < 3 and not self.running:
                self.program = WASH_KEYS[k]
                self.remaining = 0
                self.screen = self.program
            elif k == 3:
                self.remaining = self.remaining or self._cycle_duration()
                self.running = True
            elif k == 4:
                self.running = False
                self.remaining = 0
                self.screen = self.program
            return
        if k == 13:
            self.running = False
        elif k == 12:
            self.remaining = min(5999, self.remaining + 30)
        elif k == 9:
            self.running = False
            self.remaining = 0.0
        elif k == 11:
            self.running = self.remaining > 0
        elif not self.running:
            self.remaining = min(5999, int(self.remaining) * 10 + (k + 1) % 11)

    def _cycle_duration(self):
        return {"Quick": 30, "Normal": 60, "Heavy": 90}[self.program]

    def touch(self, x, y):
        """Press a normalized screen coordinate, starting at the upper left."""
        if self.name != "smartphone" or not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError("Expected a smartphone screen point in [0,1]")
        if self.screen == self.labels["display"]:
            if y >= 0.80:
                self.screen = "Calendar\nMessages\nCamera"
        elif self.screen == "Calendar\nMessages\nCamera":
            self.screen = ("Calendar", "Messages", "Camera")[min(2, int(y * 3))] + "\n\nBack"
        elif y >= 0.65:
            self.screen = "Calendar\nMessages\nCamera"
        return self.screen

    def step(self, efforts=None, *, steps=1):
        """Set named joint efforts and advance the physical model. Efforts persist."""
        if type(steps) is not int or steps < 1:
            raise ValueError("Expected positive step count")
        actions = {
            self.world.key("device." + key, "effort"): v for key, v in (efforts or {}).items()
        }
        if self.name == "sink":
            self.world.step(actions, steps=steps)
            state = self.place.state(self.world)
            hot, cold = state["hot_water.flow"], state["cold_water.flow"]
            flow = hot + cold
            self.running = flow > 0
            self.outlet_temperature = (55 * hot + 15 * cold) / flow if flow else None
            self.screen = (
                f"{flow * 60000:.1f} L/min · {self.outlet_temperature:.0f} °C" if flow else "OFF"
            )
            return state
        if "device.cup_lock" in self.world.aliases:
            # Close the hydraulic path as well as cutting motor power. A
            # coasting rotor must not siphon from a disconnected cartridge.
            def key(part, field):
                return self.world.key("device." + part, field)

            state = self.world.observe()
            for _ in range(steps):
                ready = (
                    self.cup_present
                    and state[key("reservoir", "volume")] > 0
                    and state[key("drink", "volume")] < 40e-6
                )
                actions[key("cup_lock", "closed")] = ready
                actions[key("brew", "opening")] = float(
                    ready
                    and state[key("water_tank", "q")] < 0.002
                    and state[key("portafilter", "q")] < 0.04
                    and state[key("switch", "closed")]
                    and state[key("basket_lock", "closed")]
                    and state[key("tank_lock", "closed")]
                )
                state = self.world.step(actions)
            return self._powered_display()
        if self.drive:
            # These controls live entirely in the physical circuit.
            self.world.step(actions, steps=steps)
            return self._powered_display()
        if self.name == "dishwasher":
            arm = self.world.key("device.spray_arm", "effort")
            auto = arm not in actions
            if not auto:
                self._driving_arm = False
        for _ in range(steps):
            if self.name == "dishwasher" and auto and (self.wash.spraying or self._driving_arm):
                # The native hinge is bounded to one turn. Reverse on each
                # sweep, releasing motor torque immediately at the cutoff.
                elapsed = self._cycle_duration() - self.remaining
                direction = 1 if elapsed % 4 < 2 else -1
                self._driving_arm = self.wash.spraying
                actions[arm] = direction * (0.035 * pi + 0.002) if self._driving_arm else 0.0
            if self.name == "oven":
                if self.running and self.remaining > 0:
                    self.remaining = max(0, self.remaining - self.world.dt)
                    if self.remaining <= 1e-9:
                        self.remaining = 0.0
                        self.running = False
                actions[self.world.key("device.switch", "closed")] = self.running and self._demand
            if self.name in ("microwave", "dishwasher"):
                actions[self.world.key("device.switch", "closed")] = self.running
            state = self.world.step(actions)

            def read(alias, field="q", state=state):
                return state[self.world.key("device." + alias, field)]

            if self.name == "oven":
                temperature = read("inside", "temperature") - 273.15
                self.setpoint = 80 + 120 * read("temperature") / (1.5 * pi)
                dial = read("timer") / (1.5 * pi)
                if abs(dial - self._timer) > 1e-5:
                    self._timer = dial
                    self.remaining = 60 * dial
                if read("door") > 0.02 or max(read("lower_rack"), read("upper_rack")) > 0.001:
                    self.running = False
                self._demand = temperature < self.setpoint - (0 if self._demand else 3)
                self.screen = (
                    f"{temperature:.0f} °C · {ceil(self.remaining)} s"
                    if self.remaining
                    else f"{temperature:.0f} °C"
                )
            for key, travel in self.keys.items():
                depth = read("press_" + key) / travel
                if depth >= 0.65 and key not in self._held:
                    self._held.add(key)
                    self._key(key)
                elif depth <= 0.25:
                    self._held.discard(key)
            if self.name in ("microwave", "dishwasher"):
                extended = (
                    self.name == "dishwasher"
                    and max(read("lower_rack"), read("upper_rack")) > 0.001
                )
                if extended or read("open", "active") or read("door") > 0.02:
                    self.running = False
                if (
                    self.name == "dishwasher"
                    and read("switch", "closed")
                    and read("load", "current") <= 0
                ):
                    self.running = False
                if self.running and read("load", "current") > 0:
                    previous = self.remaining
                    self.remaining = max(0.0, previous - self.world.dt)
                    self.running = self.remaining > 1e-9
                    if self.name == "dishwasher":
                        if not self.running:
                            self.remaining = 0
                        duration = self._cycle_duration()
                        left = self.remaining / duration
                        self.wash._expose(1 - previous / duration, 1 - left)
                        self.screen = (
                            "Wash"
                            if left > 7 / 12
                            else "Rinse"
                            if left > 0.25
                            else "Dry"
                            if self.running
                            else "Clean"
                        )
                        if not self.running and any(
                            d.loaded and not d.clean for d in self.wash.dishes.values()
                        ):
                            self.screen = "Partial"
                if self.name == "microwave":
                    minutes, seconds = divmod(ceil(self.remaining - 1e-9), 60)
                    self.screen = f"{minutes:02}:{seconds:02}"
                elif not self.running and self.remaining:
                    self.screen = "Paused"
            if self.place.asset.behavior == "refrigerator":
                self.screen = f"{read('inside', 'temperature') - 273.15:.1f} °C"
        return self.place.state(self.world)

    def _powered_display(self):
        status = self.place.state(self.world)
        self.running = bool(status["switch.closed"] and abs(status["load.current"]) > 1e-8)
        if "cup_lock.closed" in status:
            reason = (
                "Seat tank"
                if status["water_tank.q"] >= 0.002
                else "Place cup"
                if not self.cup_present
                else "Refill tank"
                if not status["reservoir.volume"]
                else "Shot ready"
                if status["drink.volume"] >= 40e-6
                else ""
            )
            if reason:
                self.running = False
                self.screen = reason
                return status
        self.screen = "OFF"
        if self.running:
            kind = self.drive.kind
            self.screen = "ON"
            if kind == "burner":
                self.screen = f"{status['burner.watts']:.0f} W"
            elif kind == "screw":
                self.screen = f"{status['ram.q'] * 1000:.1f} mm"
            elif kind == "light" and "regulator.ohms" in status:
                self.screen = f"{status['load.heat_w']:.1f} W"
            elif kind == "heat":
                self.screen = f"{status['plate.temperature'] - 273.15:.1f} °C"
            elif kind == "pump":
                self.screen = f"{status['drink.volume'] * 1e6:.1f} mL"
            elif kind == "motor":
                self.screen = f"{status['shaft.v'] * 30 / pi:.0f} rpm"
            elif kind == "linear":
                self.screen = f"{status['carriage.q'] * 1000:.1f} mm"
            elif kind == "sound":
                self.screen = f"{87.5 + 20.5 * status['tuner.q'] / 4.71:.1f} MHz"
            elif kind == "meter":
                self.screen = f"{status['load.voltage']:.2f} V"
        return status

    def refill(self, litres=1.0):
        """Top up the disconnected espresso tank by up to litres, capped at 1 L."""
        if "device.cup_lock" not in self.world.aliases or not 0 < litres <= 1:
            raise ValueError("Expected an espresso cartridge and up to one litre")
        slide = next(j for j in self.place.asset.joints if j.name == "water_tank")
        state = self.world.state_dict()
        if state["state"][self.world.key("device.water_tank", "q")] < slide.travel - 0.0005:
            raise ValueError("Slide the tank fully out first")
        key = self.world.key("device.reservoir", "volume")
        state["state"][key] = min(0.001, state["state"][key] + litres / 1000)
        self.world.restore(state)
        return self._powered_display()

    def empty_cup(self):
        """Remove the metered shot with the maintained switch off."""
        if "device.cup_lock" not in self.world.aliases:
            raise ValueError("Expected an espresso cartridge")
        state = self.world.state_dict()
        if state["state"][self.world.key("device.switch", "closed")]:
            raise ValueError("Switch off before emptying the cup")
        state["state"][self.world.key("device.drink", "volume")] = 0.0
        self.world.restore(state)
        return self._powered_display()

    def switch(self, on=True):
        """Move a maintained switch through its travel, then remove the force."""
        if self.name == "oven":
            state = self.place.state(self.world)
            self.running = bool(
                on
                and state["door.q"] <= 0.02
                and max(state["lower_rack.q"], state["upper_rack.q"]) <= 0.001
            )
            if self.running:
                self.remaining = 60 * self._timer
                self._demand = True
            return self.step()
        if not self.drive or self.drive.kind == "pulse":
            raise ValueError("Expected a maintained switch")
        self.step({"control": 4 if on else -4}, steps=max(1, ceil(0.04 / self.world.dt)))
        return self.step({"control": 0})

    def turn(self, torque, *, steps=100, key=None):
        """Turn a rotary control or espresso fitting in N m, then remove the torque."""
        controls = [
            j.name
            for j in self.place.asset.joints
            if j.name
            in (
                "dial",
                "valve",
                "tuner",
                "portafilter",
                "steam_wand",
                "temperature",
                "timer",
                "hot",
                "cold",
                "spout",
                *BURNERS,
            )
        ]
        if key is None and len(controls) == 1:
            key = controls[0]
        if key not in controls:
            raise ValueError("Choose a rotary control")
        self.step({key: torque}, steps=steps)
        return self.step({key: 0})

    def press(self, key, *, force=2.0):
        """Apply and release a key using force in N. Requires an unambiguous legend or ID."""
        if self.drive and key in ("control", "power", "switch"):
            n = max(1, ceil(0.04 / self.world.dt))
            self.step({"control": force}, steps=n)
            return self.step({"control": 0}, steps=n)
        if key not in self.keys:
            matches = [k for k in self.keys if self.labels.get(k) == key]
            if len(matches) != 1:
                raise ValueError("Choose a physical key ID or unique printed legend")
            key = matches[0]
        n = max(1, ceil(0.04 / self.world.dt))
        self.step({"press_" + key: force}, steps=n)
        return self.step({"press_" + key: 0}, steps=n)

    def snapshot(self):
        """Refresh the displayed text, illumination, burner and spray geometry."""
        a = self.place.asset
        marks = tuple(
            replace(m, text=self.screen) if m.name == "display" else m for m in a.markings
        )
        parts = a.parts
        if self.name == "dishwasher":
            columns = tuple(
                Part(
                    f"spray_{i}",
                    (x, y, (z + top) / 2),
                    (0.0025, top - z),
                    Finish((105, 204, 244), 0.16),
                    collision=False,
                )
                for i, ((x, y, z), (_, _, top)) in enumerate(self.wash.jets())
            )
            parts = (*parts, *columns)
        spec = POWERED.get(self.name, {})
        lamp = spec.get("lamp")
        if lamp and self.running and self.drive.kind == "light":
            brightness = min(1, self.place.state(self.world)["load.heat_w"] / self.drive.watts)
            rgb = tuple(60 + int(x * brightness) for x in (195, 170, 55))
            parts = tuple(
                replace(p, finish=replace(p.finish, rgb=rgb)) if p.name == lamp else p
                for p in parts
            )
        if "flame" in spec and self.drive.kind == "burner":
            power = self.place.state(self.world)["burner.watts"]
            if power > 0:
                rating, efficiency, _ = self.drive.parameters
                fraction = power / (rating * efficiency)
                x, y, z, r, count = spec["flame"]
                jets = []
                for k in range(count):
                    theta = k * 2 * pi / count
                    xy = ((x + r * cos(theta)) / 1000, (y + r * sin(theta)) / 1000)
                    height = (0.008 + fraction * 0.024) * (
                        1 + 0.13 * sin(53 * self.world.time + k * 1.7)
                    )
                    base = z / 1000
                    jets.append(
                        Part.revolved(
                            f"flame_{k}",
                            [(0, base), (0.006, base), (0.005, base + 0.005), (0, base + height)],
                            Finish((66, 171, 249)),
                            xy=xy,
                        )
                    )
                parts = (*parts, *jets)
        return replace(self.place, asset=replace(a, markings=marks, parts=parts))
