"""A metered faucet feeding a particle simulation with a finite supply."""

from math import ceil, pi, sqrt

import numpy as np

from .coupled import LiquidScene
from .reference import reference
from .scene import Place, make_world


class FaucetScene:
    """Apply valve torque to emit water into a grid containing movable L3 vessels."""

    liquid_color = (37, 153, 209)

    def __init__(
        self,
        places=None,
        *,
        faucet=None,
        dx=0.01,
        cells=(24, 24, 24),
        origin=None,
        dt=0.002,
        speed=0.9,
    ):
        self.faucet = Place("tap", reference("faucet")) if faucet is None else faucet
        if (
            self.faucet.asset.behavior != "water"
            or "outlet" not in self.faucet.interaction_points()
        ):
            raise ValueError("Expected an L2 faucet with an outlet site")
        self.outlet = self.faucet.interaction_points()["outlet"]
        if not 0 < speed <= 3 or not 0 < dt <= 0.01:
            raise ValueError("Invalid jet speed or timestep")
        self.speed = speed
        self.dt = dt
        if places is None:
            from .library import load

            places = [Place("cup", load("cup", fidelity="L3"), (*self.outlet[:2], 0))]
        self.places = tuple(places)
        if not self.places or self.faucet.name in {p.name for p in self.places}:
            raise ValueError("Supply receivers with distinct placement names")
        if origin is None:
            origin = (*(self.outlet[:2] - np.asarray(cells[:2]) * dx / 2), 0)
        self._grid = {"origin": tuple(origin), "cells": tuple(cells), "dx": dx}
        self.reset()
        offset = self.outlet - self.liquid.origin
        if np.any(offset < dx) or np.any(offset > self.liquid.extent - dx):
            raise ValueError("Keep the outlet at least one cell inside the grid")
        if any(p.bounds[1, 2] >= self.outlet[2] - dx for p in self.places):
            raise ValueError("Vessel needs clearance below outlet")

    def reset(self):
        self.world = make_world([self.faucet], dt=self.dt)
        self.liquid = LiquidScene(self.places, **self._grid)
        self.emitted = 0
        self.dilation_corrections = 0
        self.delivered = 0.0
        self.flow = 0.0
        self.time = 0.0
        self.volume = (self.liquid.dx / 2) ** 3

    def _inject(self, count):
        # Golden angle on the outlet disk avoids synchronizing the jet to the grid.
        i = np.arange(self.emitted, self.emitted + count)
        theta = i * (pi * (3 - sqrt(5)))
        radius = min(self.liquid.dx * 0.75, sqrt(self.flow / (pi * self.speed)))
        r = radius * np.sqrt((i * 0.7548776662466927 + 0.5) % 1)
        positions = self.outlet + np.column_stack(
            (r * np.cos(theta), r * np.sin(theta), np.zeros(count))
        )
        self.liquid.emit(positions, (0, 0, -self.speed))
        self.liquid.water.tensile_limit = 5000.0
        self.emitted += count

    def step(self, torque=0.0, *, steps=1, forces=None, torques=None):
        """Run valve and water in lockstep. One step lasts dt seconds."""
        if type(steps) is not int or steps < 1 or not np.isfinite(torque):
            raise ValueError("Expected positive steps and finite torque")
        effort = self.world.key(self.faucet.name + ".valve", "effort")
        substeps = ceil(self.dt / min(0.0002, 0.02 * self.liquid.dx))
        for _ in range(steps):
            self.world.step({effort: torque})
            state = self.faucet.state(self.world)
            self.flow = state["flow.flow"]
            # Basin is the cumulative meter of the upstream hydraulic model.
            delta = state["basin.volume"] - self.delivered
            self._advance(delta, substeps, forces, torques)
        return self.volumes()

    def _advance(self, delta, substeps, forces, torques, grip=None):
        start = self.delivered
        for sub in range(1, substeps + 1):
            self.delivered = start + delta * (sub / substeps)
            count = int(self.delivered / self.volume) - self.emitted
            if count > 0:
                self._inject(count)
            if grip is not None:
                grip(self.liquid.bodies, self.time + (sub - 1) * self.dt / substeps)
            self.liquid.step(self.dt / substeps, forces=forces, torques=torques)
            # Separated droplets stretch their spacing, not their reference
            # mass. Limit accumulated tensile strain of sparse surface points.
            if self.liquid.water is not None:
                ratio = self.liquid.water.ratio
                self.dilation_corrections += int(np.count_nonzero(ratio > 1.08))
                np.minimum(ratio, 1.08, out=ratio)
        self.time += self.dt

    def volumes(self):
        """Volume balance in cubic metres, including droplets and sub-particle remainder."""
        held, outside = self.liquid.volumes()
        return {
            "vessels": held,
            "outside": outside,
            "pending": self.delivered - self.emitted * self.volume,
            "delivered": self.delivered,
        }

    def visuals(self, **options):
        """Build one reusable view. Call update() after advancing the scene."""
        return _FaucetView(self, options)


class _FaucetView:
    def __init__(self, sim, options):
        import robographics as rg

        from .scene import Visuals

        self.sim = sim
        self.view = Visuals((sim.faucet, *sim.places), **options)
        self.scene = self.view.scene
        self.labels = self.view.labels.copy()
        self.labels["water"] = max(self.labels.values()) + 1
        self.markers = []
        self.drop = rg.sphere(sim.liquid.dx * 0.32, 12)
        self.material = rg.Material(sim.liquid_color, 0.14, 0.2)
        self.update()

    def update(self):
        import robographics as rg

        sim = self.sim
        for j in sim.faucet.asset.joints:
            self.view.set_joint(sim.faucet.name, j.name, sim.faucet.state(sim.world)[j.name + ".q"])
        for p, body in zip(sim.places, sim.liquid.bodies, strict=True):
            rotation = body.rotation @ body.solid.axes.T
            self.view._move(
                p.name + ".body", rg.pose(body.position - rotation @ body.solid.center, rotation)
            )
        count = len(sim.liquid.water.x) if sim.liquid.water is not None else 0
        while len(self.markers) < count:
            self.markers.append(
                self.scene.add(self.drop, self.material, instance=self.labels["water"])
            )
        for i, m in enumerate(self.markers):
            m[:3, 3] = sim.liquid.water.x[i] + sim.liquid.origin if i < count else (0, 0, -1e4)
