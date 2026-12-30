"""Guided dishwasher articles and accelerated, rack-average exposure estimates."""

from dataclasses import dataclass, replace
from math import cos, sin

from .scene import Place


@dataclass(frozen=True)
class Dish:
    loaded: bool = False
    washed: float = 0
    rinsed: float = 0
    wet: float = 0

    @property
    def clean(self):
        return min(self.washed, self.rinsed) >= 1 - 1e-8


# Native metres. Use the clear areas behind the lower dividers and in
# front of the upper comb. Dishes rest on the continuous floor proxies.
_SLOTS = {
    "plate": ("lower_rack", -0.131, 0.104, 0.242),
    "cup": ("upper_rack", 0.106, 0.065, 0.542),
}


class Dishwasher:
    def __init__(self, device):
        self._device = device
        self._travel = {j.name: j.travel for j in device.place.asset.joints}
        self._nozzles = tuple(
            p.center for p in device.place.asset.parts if p.name.startswith("jet_")
        )
        self.dishes = {name: Dish() for name in _SLOTS}

    def _move(self, name, loaded):
        if name not in _SLOTS or self.dishes[name].loaded == loaded:
            raise ValueError("Choose an available dish for this operation")
        rack = _SLOTS[name][0]
        d = self._device
        q = d.place.state(d.world)
        if (
            d.running
            or q["door.q"] < 0.99 * self._travel["door"]
            or q[rack + ".q"] < 0.95 * self._travel[rack]
        ):
            raise ValueError(f"Open the door and extend {rack} first")
        self.dishes[name] = replace(self.dishes[name], loaded=loaded)
        return self.dishes[name]

    def load(self, name):
        """Seat the plate or cup in its extended basket."""
        return self._move(name, True)

    def unload(self, name):
        """Return an article to the worktop without changing its condition."""
        return self._move(name, False)

    def placements(self):
        """Visual snapshot of guided articles. These do not add free bodies to the world."""
        from .library import load

        d = self._device
        q = d.place.state(d.world)
        result = []
        for name, (rack, x, y, z) in _SLOTS.items():
            asset = load(name)
            if self.dishes[name].loaded:
                y -= q[rack + ".q"]
                # Turn the axisymmetric test pieces face down toward the arm.
                height = asset.bounds[1, 2]
                asset = replace(
                    asset,
                    parts=tuple(
                        replace(p, center=(p.center[0], -p.center[1], height - p.center[2]))
                        for p in asset.parts
                    ),
                )
            else:
                y, z = -0.04, 0.9
            result.append(Place(name, asset, (x, y, z)))
        return tuple(result)

    @property
    def spraying(self):
        d = self._device
        return d.running and d.screen in ("Wash", "Rinse")

    def jets(self):
        """Eight (outlet, apex or first dish contact) pairs in native metres."""
        if not self.spraying:
            return ()
        d = self._device
        angle = d.place.state(d.world)["spray_arm.q"]
        c, s = cos(angle), sin(angle)
        speed = 3.15 if d.screen == "Rinse" else 3.48
        result = []
        for a, b, h in self._nozzles:
            x, y, z = a * c - b * s, a * s + b * c, h + 0.001
            top = min(0.765, z + speed**2 / 19.62)
            for name, (_, cx, cy, base) in _SLOTS.items():
                radius = 0.106 if name == "plate" else 0.042
                if self.dishes[name].loaded and (x - cx) ** 2 + (y - cy) ** 2 < radius**2:
                    top = min(top, base)
            result.append(((x, y, z), (x, y, top)))
        return tuple(result)

    def _expose(self, start, end):
        # Integrate over normalized time so one step can cross stage boundaries.
        def dose(a, b):
            return max(0, min(end, b) - max(start, a)) / (b - a)

        wash, rinse, dry = dose(0, 5 / 12), dose(5 / 12, 0.75), dose(0.75, 1)
        for name, item in self.dishes.items():
            if item.loaded:
                self.dishes[name] = Dish(
                    True,
                    min(1, item.washed + wash),
                    min(1, (0 if wash else item.rinsed) + rinse),
                    max(0, (1 if wash or rinse else item.wet) - dry),
                )
