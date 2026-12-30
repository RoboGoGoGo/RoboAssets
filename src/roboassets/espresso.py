"""A metered double spout dispensing into a movable L3 vessel."""

from math import ceil, pi

import numpy as np

from .coupled import LiquidScene
from .devices import Device
from .faucet import FaucetScene
from .library import load
from .scene import Place, make_world
from .variants import customize


class EspressoScene(FaucetScene):
    """Drive the pump switch and tank slide with forces, the basket with torque.

    The pump meter counts liquid leaving the machine. The cup measurement
    counts only particles inside its live rim. Units are SI.
    """

    liquid_color = (109, 52, 20)

    def __init__(self, *, machine=None, cup=None, dx=0.01, dt=0.002):
        if not 0 < dt <= 0.01 or not 0.002 <= dx <= 0.02:
            raise ValueError("Invalid time step or spacing")
        self.device = Device("espresso_machine", dt=dt)
        if machine is not None:
            if machine.asset.name != "espresso_machine":
                raise ValueError("Expected the kitchen espresso machine")
            self.device.place = Place(
                "device", self.device.place.asset, machine.center, machine.yaw
            )
            self.device.world = make_world([self.device.place], dt=dt)
        self.faucet = self.device.place
        points = self.faucet.interaction_points()
        self.outlets = np.array([points[k] for k in ("left_outlet", "right_outlet")])
        center = self.outlets.mean(axis=0)
        floor = self.faucet.center[2] + 0.040
        if cup is None:
            # Seat the centre 9 mm forward of the grate's rear edge.
            xy = center[:2] - 0.010 * self.faucet.root[:2, 1]
            cup = Place(
                "cup",
                customize(load("porcelain_demitasse", fidelity="L3"), scale=1.30),
                (*xy, floor),
                self.faucet.yaw + pi / 2,
            )
        if cup.name == self.faucet.name or cup.bounds[1, 2] >= center[2] - dx:
            raise ValueError("Expected a distinct vessel below both spouts")
        self.places = (cup,)
        self.dt = dt
        span = ceil(0.12 / dx)
        self._grid = {
            "origin": (*(center[:2] - span * dx), floor),
            "cells": (2 * span, 2 * span, ceil((center[2] - floor) / dx) + 3),
            "dx": dx,
        }
        self.reset()

    def reset(self):
        self.device.reset()
        self.world = self.device.world
        self.liquid = LiquidScene(self.places, **self._grid)
        self.emitted = self.dilation_corrections = 0
        self.delivered = self.time = self.flow = 0.0
        self.volume = (self.liquid.dx / 2) ** 3
        self.device.cup_present = self.cup_present

    @property
    def cup_present(self):
        """Both vertical jets must clear the actual polygonal rim by 2 mm."""
        body = self.liquid.bodies[0]
        spec = self.places[0].asset.radial
        rotation = body.rotation @ body.solid.axes.T
        normal = rotation[:, 2]
        if normal[2] < 0.97:
            return False
        z, _, radius = spec.sections[-1]
        rim = body.position + rotation @ (np.array([0, 0, z]) - body.solid.center)
        points = self.outlets - rim
        drops = points @ normal / normal[2]
        if np.any(drops <= 0):
            return False
        points[:, 2] -= drops
        angles = (np.arange(spec.sides) + 0.5) * 2 * np.pi / spec.sides
        normals = np.array([np.cos(angles), np.sin(angles)])
        return bool(
            ((points @ rotation)[:, :2] @ normals).max() + 0.002
            <= radius * np.cos(np.pi / spec.sides)
        )

    def _inject(self, count):
        # Split metered droplets evenly, including steps emitting a single drop.
        indices = np.arange(self.emitted, self.emitted + count) % 2
        self.liquid.emit(self.outlets[indices], (0, 0, -0.45))
        self.liquid.water.tensile_limit = 5000.0
        self.emitted += count

    def step(
        self,
        *,
        control=0.0,
        water_tank=0.0,
        portafilter=0.0,
        steps=1,
        forces=None,
        torques=None,
        grip=None,
    ):
        if (
            type(steps) is not int
            or steps < 1
            or not np.isfinite([control, water_tank, portafilter]).all()
        ):
            raise ValueError("Expected positive steps and finite joint efforts")
        actions = {"control": control, "water_tank": water_tank, "portafilter": portafilter}
        substeps = ceil(self.dt / min(0.0002, 0.02 * self.liquid.dx))
        for _ in range(steps):
            self.device.cup_present = self.cup_present
            state = self.device.step(actions)
            self.flow = state["brew.flow"]
            self._advance(self.flow * self.dt, substeps, forces, torques, grip)
        return self.volumes()

    def volumes(self):
        state = self.faucet.state(self.world)
        balance = super().volumes()
        # At the 40 mL cutoff a full particle can differ by an ulp.
        balance["pending"] = max(0.0, balance["pending"])
        return {
            **balance,
            "reservoir": state["reservoir.volume"],
            "cup_present": self.cup_present,
            "tank_travel": state["water_tank.q"],
        }
