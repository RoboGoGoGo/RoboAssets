"""Low-speed road vehicles. Body coordinates are Z-up with the nose along -X."""

from dataclasses import dataclass, replace
from math import atan2, cos, hypot, isfinite, radians, sin, tan

import numpy as np

from . import fleet
from .model import frame
from .scene import Place

ROAD_IDS = tuple(
    name
    for group in (*fleet.GROUPS, *fleet.FLEETS)
    for name, design in group.items.items()
    if design.family in ("passenger_vehicles", "public_transport", "truck_chassis")
    or design.family.endswith("_fleet")
)
MAX_STEERING = radians(32)


@dataclass(frozen=True)
class Wheel:
    center: tuple
    radius: float
    members: tuple
    steering: float = 0.0
    roll: float = 0.0

    @property
    def transform(self):
        """Left multiplier in the vehicle frame for tire, rim and hub together."""
        matrix = frame(self.center, self.steering)
        c, s = cos(self.roll), sin(self.roll)
        matrix[:3, :3] = matrix[:3, :3] @ ((c, 0, s), (0, 1, 0), (-s, 0, c))
        matrix[:3, 3] -= matrix[:3, :3] @ self.center
        return matrix


def _wheels(asset):
    # The full-size fleet generator places three coaxial cylinders per wheel.
    # Group by axle and side so the coach's out-of-order rear axles work too.
    groups = {}
    for part in asset.parts:
        if part.visible and part.round_axis == "y":
            x, y, _ = part.center
            groups.setdefault((x, y > 0), []).append(part)
    if len(groups) not in (4, 6) or any(len(parts) != 3 for parts in groups.values()):
        raise ValueError("Expected paired road wheels")
    for parts in groups.values():
        tire = max(parts, key=lambda p: p.size[0])
        yield Wheel(tire.center, tire.size[0] / 2, tuple(p.name for p in parts))


class Vehicle:
    """Drive a full-scale car, bus, van, chassis or assembled truck on level ground.

    drive() advances this state and returns its new immutable Place. The signed
    distance is measured at the rear axle midpoint (bogie center on tandems).
    Steering is the virtual front wheel angle in radians, positive left.
    """

    def __init__(self, place: Place):
        if place.asset.name not in ROAD_IDS:
            raise ValueError("Expected a full-scale road vehicle")
        self.place = place
        self.wheels = tuple(_wheels(place.asset))
        axles = sorted({wheel.center[0] for wheel in self.wheels})
        self.rear = sum(axles[1:]) / (len(axles) - 1)
        self.wheelbase = self.rear - axles[0]

    def drive(self, distance: float, steering: float = 0) -> Place:
        if not isfinite(distance) or not abs(steering) <= MAX_STEERING:
            raise ValueError("Expected finite metres and steering within ±32 degrees in radians")
        curvature = tan(steering) / self.wheelbase
        angle = distance * curvature
        # Integrate the circular arc around the rear axle, then recover the
        # catalog origin. The half-angle form is continuous at zero steering.
        half = angle / 2
        chord = distance * (sin(half) / half if half else 1)
        yaw = self.place.yaw
        delta = (
            self.rear * (cos(yaw) - cos(yaw + angle)) - chord * cos(yaw + half),
            self.rear * (sin(yaw) - sin(yaw + angle)) - chord * sin(yaw + half),
            0,
        )
        moved = replace(self.place, center=np.add(self.place.center, delta), yaw=yaw + angle)
        wheels = []
        front = min(w.center[0] for w in self.wheels)
        for wheel in self.wheels:
            x, y, _ = wheel.center
            # The fixed tandem axles share longitudinal speed on each side.
            forward = 1 + curvature * y
            lateral = tan(steering) if x == front else 0
            wheels.append(
                replace(
                    wheel,
                    steering=atan2(lateral, forward),
                    roll=wheel.roll - distance * hypot(forward, lateral) / wheel.radius,
                )
            )
        self.wheels = tuple(wheels)
        self.place = moved
        return moved
