"""Small reference controllers driven by physical switch travel and touch coordinates."""

from dataclasses import replace
from math import ceil

from .powered import POWERED
from .reference import reference, references
from .scene import Place, make_world


class Device:
    """An isolated instrumented device. Advance with step so no switch edges are skipped."""

    def __init__(self, name, *, dt=0.002, **options):
        if name not in ("smartphone", "laptop") and name not in references(fidelity="L2"):
            raise ValueError("No reference controller")
        self.name = name
        self.place = Place("device", reference(name, **options))
        if name in references(fidelity="L2") and self.place.asset.fidelity != "L2":
            raise ValueError("A working controller requires L2")
        self.world = make_world([self.place], dt=dt)
        self.keys = {
            j.name[6:]: j.travel for j in self.place.asset.joints if j.name.startswith("press_")
        }
        self.labels = {m.name: m.text for m in self.place.asset.markings}
        self.reset()

    def reset(self):
        self.world.reset()
        self.text = ""
        self.running = False
        self.remaining = 0.0
        self._held = set()
        self._shift = False
        self.screen = self.labels.get("display", "")

    def _key(self, key):
        if self.name == "keyboard":
            char = self.labels.get(key, " ")
            if char == "⇧":
                self._shift = not self._shift
            else:
                self.text += "\n" if char == "↵" else char if self._shift else char.lower()
                self._shift = False
            return
        # Microwave keypad positions are physical, independent of translated legends.
        k = int(key.split("_")[-1])
        if k == 9:
            self.running = False
            self.remaining = 0.0
        elif k == 11:
            self.running = self.remaining > 0
        elif not self.running:
            self.remaining = min(5999, int(self.remaining) * 10 + (k + 1) % 11)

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
        for _ in range(steps):
            if self.name == "microwave":
                actions[self.world.key("device.switch", "closed")] = self.running
            state = self.world.step(actions)

            def read(alias, field="q", state=state):
                return state[self.world.key("device." + alias, field)]

            for key, travel in self.keys.items():
                depth = read("press_" + key) / travel
                if depth >= 0.65 and key not in self._held:
                    self._held.add(key)
                    self._key(key)
                elif depth <= 0.25:
                    self._held.discard(key)
            if self.name == "microwave":
                if read("open", "active") or read("door") > 0.02:
                    self.running = False
                if self.running and read("load", "current") > 0:
                    self.remaining = max(0.0, self.remaining - self.world.dt)
                    self.running = self.remaining > 1e-9
                minutes, seconds = divmod(ceil(self.remaining - 1e-9), 60)
                self.screen = f"{minutes:02}:{seconds:02}"
            if self.name == "refrigerator":
                self.screen = f"{read('inside', 'temperature') - 273.15:.1f} °C"
        status = self.place.state(self.world)
        if self.name in POWERED:
            self.running = bool(status["switch.closed"] and abs(status["load.current"]) > 1e-8)
            self.screen = "OFF"
            if self.running:
                kind = POWERED[self.name]["kind"]
                self.screen = "ON"
                if kind == "heat":
                    self.screen = f"{status['plate.temperature'] - 273.15:.1f} °C"
                elif kind == "pump":
                    self.screen = f"{status['drink.volume'] * 1e6:.1f} mL"
                elif kind == "motor":
                    self.screen = f"{status['shaft.v'] * 30 / 3.14159265:.0f} rpm"
                elif kind == "linear":
                    self.screen = f"{status['carriage.q'] * 1000:.1f} mm"
                elif kind == "sound":
                    self.screen = f"{87.5 + 20.5 * status['tuner.q'] / 4.71:.1f} MHz"
                elif kind == "meter":
                    self.screen = f"{status['load.voltage']:.2f} V"
        return status

    def switch(self, on=True):
        """Move a maintained switch through its travel, then remove the force."""
        if self.name not in POWERED or POWERED[self.name]["kind"] == "pulse":
            raise ValueError("Expected a maintained switch")
        self.step({"control": 4 if on else -4}, steps=max(1, ceil(0.04 / self.world.dt)))
        return self.step({"control": 0})

    def press(self, key, *, force=2.0):
        """Apply and release a key using force in N. Requires an unambiguous legend or ID."""
        if key not in self.keys:
            matches = [k for k in self.keys if self.labels.get(k) == key]
            if len(matches) != 1:
                raise ValueError("Choose a physical key ID or unique printed legend")
            key = matches[0]
        n = max(1, ceil(0.04 / self.world.dt))
        self.step({"press_" + key: force}, steps=n)
        return self.step({"press_" + key: 0}, steps=n)

    def snapshot(self):
        """Rebuild only the displayed text for the next Visuals scene."""
        a = self.place.asset
        marks = tuple(
            replace(m, text=self.screen) if m.name == "display" else m for m in a.markings
        )
        parts = a.parts
        lamp = POWERED.get(self.name, {}).get("lamp")
        if lamp and self.running:
            parts = tuple(
                replace(p, finish=replace(p.finish, rgb=(255, 230, 115))) if p.name == lamp else p
                for p in parts
            )
        return replace(self.place, asset=replace(a, markings=marks, parts=parts))
