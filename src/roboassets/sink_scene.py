"""Particle water at the kitchen mixer, with a well-mixed sump below the vessels."""

from dataclasses import replace
from math import ceil

import numpy as np

from .cooking import split_lid
from .faucet import FaucetScene
from .model import Radial
from .scene import Place


def open_saucepan():
    """L3 receiver based at the centre of the uncapped HEMLAGAD pan's bottom."""
    from .library import load

    pan, _ = split_lid(Place("pot", load("pbr_hemlagad_saucepan")))
    a = pan.asset
    # Match the shell and 4 mm gauge in collection.serve. Keep the handle and
    # original mass without the lid. Its two longest grip segments have contact.
    origin = next(p.center[0] for p in a.parts if p.name == "sculpt_0")
    parts = [replace(p, center=(p.center[0] - origin, *p.center[1:])) for p in a.parts]
    parts[0] = replace(parts[0], center=(0, 0, 0.047), size=(0.097, 0.094))
    profile = Radial(
        0.082,
        (
            (0.007, 0.088, 0.084),
            (0.014, 0.093, 0.089),
            (0.069, 0.092, 0.088),
            (0.094, 0.097, 0.091),
        ),
        24,
    )
    return replace(
        a, parts=parts, radial=profile, behavior="liquid", attachments=("tube_4", "tube_5")
    )


class SinkScene(FaucetScene):
    """Drive hot, cold and spout hinges with torques in N m. Volumes use m³.

    The hydraulic circuit meters delivery. Once a droplet misses the vessels
    and reaches the floor, a separate sump accumulates it and feeds the drain.
    """

    def __init__(self, places=None, *, sink=None, dx=0.012, dt=0.002, speed=0.9):
        from .library import load

        self.faucet = sink if sink is not None else Place("sink", load("sink", fidelity="L2"))
        if self.faucet.asset.name == "sink" and self.faucet.asset.behavior is None:
            self.faucet = replace(self.faucet, asset=replace(self.faucet.asset, behavior="sink"))
        if self.faucet.asset.behavior != "sink" or not {"hot", "cold", "spout"} <= {
            j.name for j in self.faucet.asset.joints
        }:
            raise ValueError("Expected a two-handle L2 sink")
        if not 0.002 <= dx <= 0.02 or not 0 < dt <= 0.01 or not 0 < speed <= 3:
            raise ValueError("Invalid grid spacing, timestep or jet speed")
        self.speed, self.dt = speed, dt
        sites = self.faucet.interaction_points()
        self.floor = sites["basin"]
        if sites["outlet"][2] <= self.floor[2] + dx:
            raise ValueError("Outlet must clear the basin")
        self.half = next(p.half[:2] for p in self.faucet.asset.parts if p.name == "basin")
        if places is None:
            places = [
                Place("cup", load("cup", fidelity="L3"), (*sites["outlet"][:2], self.floor[2]))
            ]
        self.places = tuple(places)
        if not self.places or any(
            p.name == self.faucet.name or p.bounds[1, 2] >= sites["outlet"][2] - dx
            for p in self.places
        ):
            raise ValueError("Supply receivers with clearance below the outlet")
        # Axis-aligned grid encloses the rotated bowl. Collect drops by testing
        # the actual basin footprint in the sink frame, not its bounding box.
        radius = abs(self.faucet.root[:2, :2]) @ self.half
        cells = tuple(ceil(v / dx) + 4 for v in (*(2 * radius), sites["outlet"][2] - self.floor[2]))
        origin = (*(self.floor[:2] - np.array(cells[:2]) * dx / 2), self.floor[2])
        self._grid = {"origin": origin, "cells": cells, "dx": dx}
        # Validate the entire swing before allocating a grid or emitting particles.
        spout = next(j for j in self.faucet.asset.joints if j.name == "spout")
        point = np.linalg.inv(self.faucet.root) @ [*sites["outlet"], 1]
        for angle in np.linspace(0, spout.travel, 25):
            rel = (self.faucet.root @ spout.transform(angle) @ point)[:3] - origin
            if np.any(rel < dx) or np.any(rel > (np.asarray(cells) - 1) * dx):
                raise ValueError("Outlet swing exceeds the basin grid")
        self.reset()

    def reset(self):
        super().reset()
        self.outlet = self.faucet.interaction_points()["outlet"]
        self.temperatures = np.empty(0)
        self.pending_heat = 0.0
        self.basin = self.drained = self.spilled = 0.0
        self.basin_temperature = None
        self.outlet_temperature = None

    def _collect(self, drain):
        liquid = self.liquid
        water = liquid.water
        if water is not None and np.any(water.x[:, 2] <= liquid.dx * 0.6):
            _, outside = liquid.particle_masks()
            landed = outside & (water.x[:, 2] <= liquid.dx * 0.6) & (water.v[:, 2] <= 0)
            if landed.any():
                xy = (water.x[:, :2] + liquid.origin[:2] - self.floor[:2]) @ self.faucet.root[
                    :2, :2
                ]
                inside = landed & (abs(xy) <= self.half).all(axis=1)
                incoming = inside.sum() * self.volume
                self.spilled += (landed.sum() - inside.sum()) * self.volume
                if incoming:
                    heat = (
                        self.basin * (self.basin_temperature or 0.0)
                        + self.temperatures[inside].sum() * self.volume
                    )
                    self.basin += incoming
                    self.basin_temperature = heat / self.basin
                # Keep velocity, affine momentum and density for every particle
                # still in flight or held by a moving vessel.
                keep = ~landed
                self.temperatures = self.temperatures[keep]
                liquid.water = None
                if keep.any():
                    liquid.emit(water.x[keep] + liquid.origin, water.v[keep])
                    liquid.water.gradient[:] = water.gradient[keep]
                    liquid.water.ratio[:] = water.ratio[keep]
                    liquid.water.tensile_limit = 5000.0
        removed = min(self.basin, drain * 0.00030 * self.dt)
        self.drained += removed
        self.basin -= removed
        if not self.basin:
            self.basin_temperature = None
        self.spilled += max(0.0, self.basin - 0.016)
        self.basin = min(self.basin, 0.016)

    def step(
        self,
        *,
        hot=0.0,
        cold=0.0,
        spout=0.0,
        drain=0.0,
        steps=1,
        forces=None,
        torques=None,
        grip=None,
    ):
        """Step the mixer. Optionally prescribe a grip(bodies, seconds) each fluid substep."""
        if (
            type(steps) is not int
            or steps < 1
            or not np.isfinite([hot, cold, spout]).all()
            or not 0 <= drain <= 1
        ):
            raise ValueError("Expected positive steps, finite torques and drain in [0,1]")
        actions = {
            self.world.key(self.faucet.name + "." + key, "effort"): v
            for key, v in {"hot": hot, "cold": cold, "spout": spout}.items()
        }
        substeps = ceil(self.dt / min(0.0002, 0.02 * self.liquid.dx))
        for _ in range(steps):
            self.world.step(actions)
            state = self.faucet.state(self.world)
            self.outlet = self.faucet.interaction_points(self.world)["outlet"]
            h, c = state["hot_water.flow"], state["cold_water.flow"]
            self.flow = h + c
            self.outlet_temperature = (55 * h + 15 * c) / self.flow if self.flow else None
            before = self.emitted
            pending = self.delivered - before * self.volume
            delta = self.flow * self.dt
            self.pending_heat += (55 * h + 15 * c) * self.dt
            self._advance(delta, substeps, forces, torques, grip)
            if self.emitted > before:
                mean = self.pending_heat / (pending + delta)
                self.temperatures = np.append(
                    self.temperatures, np.full(self.emitted - before, mean)
                )
                self.pending_heat = mean * (self.delivered - self.emitted * self.volume)
            self._collect(drain)
        return self.volumes()

    def volumes(self):
        """Water balance and mean temperatures in °C. Empty vessels have no temperature."""
        masks, outside = self.liquid.particle_masks()
        return {
            "vessels": {k: m.sum() * self.volume for k, m in masks.items()},
            "temperatures": {
                k: float(self.temperatures[m].mean()) if m.any() else None for k, m in masks.items()
            },
            "basin": self.basin,
            "basin_temperature": self.basin_temperature,
            "outside": outside.sum() * self.volume,
            "drained": self.drained,
            "spilled": self.spilled,
            "delivered": self.delivered,
            "pending": self.delivered - self.emitted * self.volume,
        }
