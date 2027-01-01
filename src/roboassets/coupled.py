"""Explicit adapters to the particle, sheet and finite-element solvers."""

from dataclasses import dataclass

import numpy as np

from .solids import body_frame


def _clearance(spec, points):
    """Test the actual polygon at each point's height, in asset coordinates."""
    z, _, radius = np.asarray(spec.sections).T
    angles = (np.arange(spec.sides) + 0.5) * 2 * np.pi / spec.sides
    normals = np.array([np.cos(angles), np.sin(angles)])
    h = points[:, 2]
    apothem = np.interp(h, z, radius) * np.cos(np.pi / spec.sides)
    return apothem, (points[:, :2] @ normals).max(axis=1)


def _inside(spec, points, margin=0.0):
    z = points[:, 2]
    limit, radius = _clearance(spec, points)
    return (
        (z >= spec.sections[0][0] + margin)
        & (z <= spec.sections[-1][0] - margin)
        & (radius <= limit - margin)
    )


def _local(body, points):
    solid = body.solid
    return (points - body.position) @ body.rotation @ solid.axes.T + solid.center


@dataclass(frozen=True)
class ParticleSpacing:
    """Opt-in sampling correction for small, long-lived liquid scenes.

    Pitch is relative to the initial marker spacing. Each pass separates
    nearby pairs by a fraction of the error. Clearance is a wall offset in
    metres, applied to the floor and sides of radial vessels below the lip.
    """

    pitch: float = 1.05
    strength: float = 0.75
    interval: int = 3
    clearance: float = 0.0

    def __post_init__(self):
        if not (
            0.5 <= self.pitch <= 1.5
            and 0 < self.strength <= 1
            and type(self.interval) is int
            and self.interval > 0
            and 0 <= self.clearance < np.inf
        ):
            raise ValueError("Invalid particle spacing")


class LiquidScene:
    """Couple one filled vessel and optional receiving vessels to a finite water grid.

    Volumes are reference volumes of particles currently inside each vessel.
    The outside volume includes liquid in flight. Positions of bodies are in world
    coordinates. Particle positions are relative to the lower grid corner.
    An L1 soup ladle can share the grid with L3 vessels. Its contents are
    counted first when the ladle is dipped into another vessel. An L1
    balloon whisk can move through the liquid without holding a volume.

    Pass spacing=ParticleSpacing() for small vessels where particles can accumulate
    on the same grid nodes over a long hold. The default spacing pass gently
    separates close particles before applying the wall constraints. This
    changes the sampled flow and leaves the default solver path intact.
    """

    def __init__(
        self,
        places,
        *,
        fill_height=None,
        origin=(-0.18, -0.18, 0),
        cells=(36, 36, 32),
        dx=0.01,
        spacing=None,
    ):
        from robophysics.rigid import Body

        from .collection.ladle_contact import LADLES, Cavity
        from .collection.whisks import WHISKS
        from .scene import _unique

        self.places = _unique(places)
        self.bodies = []
        self._ladles = {}
        self._vessels = []
        self.origin = np.array(origin, float)
        if (
            self.origin.shape != (3,)
            or not np.isfinite(self.origin).all()
            or not 0.002 <= dx <= 0.02
        ):
            raise ValueError("Invalid grid origin or spacing")
        for i, place in enumerate(self.places):
            if place.asset.behavior == "liquid":
                self._vessels.append(i)
            elif place.asset.name in LADLES:
                self._ladles[i] = Cavity(place.asset)
            elif place.asset.name in WHISKS and place.asset.compound:
                from .collection.tool_contact import scale

                if scale(place.asset) is None:
                    raise ValueError("Expected a balloon whisk with wire contacts")
            else:
                raise ValueError("Expected L3 vessels, L1 soup ladles or L1 balloon whisks")
            proxy = next(p for p in place.asset.parts if p.collision)
            frame, solid = body_frame(place.asset)
            transform = place.root @ frame
            body = Body(proxy.mass, transform[:3, 3], solid=solid, friction=proxy.friction)
            body.rotation[:] = transform[:3, :3]
            self.bodies.append(body)
        self.dx = dx
        self.cells = tuple(cells)
        if len(self.cells) != 3 or any(type(n) is not int or n < 3 for n in self.cells):
            raise ValueError("Expected three integer grid counts")
        self.extent = np.asarray(self.cells) * dx
        self.water = None
        self.time = 0.0
        self.corrections = 0
        if spacing is not None and (
            not isinstance(spacing, ParticleSpacing) or spacing.clearance > dx / 2
        ):
            raise ValueError("Expected ParticleSpacing with at most half a cell of clearance")
        self.spacing = spacing
        self._liquid_steps = 0
        for p in self.places:
            lo, hi = p.bounds - self.origin
            if np.any(lo < -1e-10) or np.any(hi > self.extent + 1e-10):
                raise ValueError("Vessel outside grid")
        if fill_height is None:
            return
        first = self.places[0]
        spec = first.asset.radial
        if spec is None:
            raise ValueError("Initial fill requires an upright L3 vessel first")
        bottom = spec.sections[0][0]
        if not bottom < fill_height <= spec.sections[-1][0]:
            raise ValueError("Fill height must be between the inner floor and rim")
        pitch = dx / 2
        radius = max(row[2] for row in spec.sections)
        grid = np.arange(-int(radius / pitch), int(radius / pitch) + 1) * pitch
        levels = np.arange(bottom + dx, fill_height, pitch)
        candidates = np.stack(np.meshgrid(grid, grid, levels), axis=-1).reshape(-1, 3)
        local = candidates[_inside(spec, candidates, dx * 0.75)]
        if not len(local):
            raise ValueError("Fill too shallow for this grid")
        self.emit(local @ first.root[:3, :3].T + first.center)

    def emit(self, points, velocity=(0, 0, 0)):
        """Add particles at world coordinates in metres. Velocity is in m/s."""
        from robophysics.liquid import Liquid

        positions = np.asarray(points, float) - self.origin
        if self.water is None:
            water = Liquid(
                positions,
                (self.dx / 2) ** 3,
                self.cells,
                self.dx,
                mesh_margin=self.dx,
                tensile_limit=100.0,
            )
            velocity = np.asarray(velocity, float)
            if velocity.shape not in ((3,), positions.shape) or not np.isfinite(velocity).all():
                raise ValueError("Invalid velocity")
            water.v[:] = velocity
            self.water = water
            return slice(0, len(positions))
        return self.water.emit(positions, velocity)

    def particle_masks(self):
        """Partition particle indices by vessel, including a mask for the rest."""
        points = self.water.x + self.origin if self.water is not None else np.empty((0, 3))
        remaining = np.ones(len(points), bool)
        masks = {}
        for i, bowl in self._ladles.items():
            _, ratio = bowl.measure(_local(self.bodies[i], points))
            mask = remaining & (ratio <= 1)
            masks[self.places[i].name] = mask
            remaining[mask] = False
        for i in self._vessels:
            p = self.places[i]
            mask = remaining & _inside(p.asset.radial, _local(self.bodies[i], points))
            masks[p.name] = mask
            remaining[mask] = False
        return masks, remaining

    def volumes(self):
        """Return (volume by placement name, outside volume) in cubic metres."""
        masks, remaining = self.particle_masks()
        volume = self.water.volume if self.water is not None else 0.0
        return {
            name: np.count_nonzero(mask) * volume for name, mask in masks.items()
        }, np.count_nonzero(remaining) * volume

    def _correct(self, b, ids, corrected):
        world = (corrected - b.solid.center) @ b.solid.axes @ b.rotation.T + b.position
        self.water.x[ids] = np.clip(world - self.origin, 0.0, self.water.extent)
        self.corrections += len(corrected)

    def step(self, dt=None, *, forces=None, torques=None, grip=None):
        """Advance free bodies. Optional grip(bodies, seconds) sets the held pose at step end.

        Set its initial pose and velocity before the first step. Project a held
        body onto its path before testing wall crossings so that even a thin
        moving wall cannot teleport across particles between substeps.
        """
        from robophysics.rigid import step_bodies

        if dt is None:
            dt = min(0.0002, 0.02 * self.dx)
        if grip is not None and not callable(grip):
            raise TypeError("Expected a grip callback")
        if self.water is None:
            contacts = step_bodies(
                self.bodies, dt, forces=forces, torques=torques, floor=self.origin[2]
            )
            self.time += dt
            if grip is not None:
                grip(self.bodies, self.time)
            return contacts
        # A prescribed grip can reproject the body onto its path between
        # steps. Allow a small skin when classifying prior contact only.
        skin = min(1e-5, self.water.dx * 0.001)
        points = self.water.x + self.origin
        before = {
            i: _inside(self.places[i].asset.radial, _local(self.bodies[i], points), -skin)
            for i in self._vessels
        }
        dip = {i: bowl.measure(_local(self.bodies[i], points)) for i, bowl in self._ladles.items()}
        contacts = step_bodies(
            self.bodies,
            dt,
            liquid=self.water,
            tank_origin=self.origin,
            forces=forces,
            torques=torques,
            floor=self.origin[2],
        )
        self.time += dt
        if grip is not None:
            grip(self.bodies, self.time)
        self._liquid_steps += 1
        spacing = self.spacing
        if spacing and self._liquid_steps % spacing.interval == 0:
            from ._particle_spacing import separate

            separate(
                self.water.x, self.water.extent, 0.5 * self.dx * spacing.pitch, spacing.strength
            )
        # The grid contact step supplies the impulses. Stabilize only positions
        # which crossed the interior floor or a wall thinner than a grid cell.
        # A particle above the rim is always free to leave or enter.
        for i, was_inside in before.items():
            b = self.bodies[i]
            spec = self.places[i].asset.radial
            local = _local(b, self.water.x + self.origin)
            z = local[:, 2]
            limit, radius = _clearance(spec, local)
            floor = spec.sections[0][0]
            if spacing and spacing.clearance:
                limit = np.maximum(limit - spacing.clearance, 1e-10)
                floor += spacing.clearance
            crossed = was_inside & (z <= spec.sections[-1][0]) & ((z < floor) | (radius > limit))
            if not crossed.any():
                continue
            corrected = local[crossed]
            corrected[:, 2] = np.maximum(corrected[:, 2], floor + 1e-10)
            corrected[:, :2] *= np.minimum(
                1.0, (limit[crossed] - 1e-10) / np.maximum(radius[crossed], 1e-12)
            )[:, None]
            self._correct(b, crossed, corrected)
        for i, bowl in self._ladles.items():
            b = self.bodies[i]
            ids, corrected = bowl.project(dip[i], _local(b, self.water.x + self.origin))
            if len(ids):
                self._correct(b, ids, corrected)
        return contacts


def deformable(place, *, resolution=5, with_surfaces=False):
    """Create a world-space sheet or solid. Optionally return (body, finish to faces)."""
    from robophysics.elastic import Elastic, SoftBody
    from robophysics.sheet import Material, Sheet

    from . import softgoods

    if type(resolution) is not int or not 2 <= resolution <= 32:
        raise ValueError("Expected resolution between 2 and 32")
    part = next(p for p in place.asset.parts if p.collision)
    kind = place.asset.behavior
    if kind not in ("sheet", "foam"):
        raise ValueError("Choose an L3 sheet or foam asset")
    if place.asset.name in softgoods.CLOTHING:
        return softgoods.garment(place, part, resolution, with_surfaces)
    if place.asset.name in softgoods.FOOD:
        return softgoods.food(place, part, resolution, with_surfaces)
    stock = next(p.finish for p in place.asset.parts if p.visible)
    w, d, h = part.size
    lo = np.subtract(part.center, part.half)

    def transform(points):
        return points @ place.root[:3, :3].T + place.center

    n = resolution
    if kind == "foam":
        material = Elastic.blatz_ko(part.mass / (w * d * h), 7500)
        block = SoftBody.block(part.size, (n, n, max(2, n // 2)), material, origin=lo)
        solid = SoftBody(transform(block.rest), block.cells, material)
        if with_surfaces:
            return solid, {stock: softgoods.boundary(solid.rest, solid.cells)}
        return solid
    vertices = (
        np.array([(w * i / n, d * j / n, 0.0) for i in range(n + 1) for j in range(n + 1)]) + lo
    )
    faces = []
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            b = a + n + 1
            faces.extend(((a, b, b + 1), (a, b + 1, a + 1)))
    sheet = Sheet(transform(vertices), faces, Material(part.mass / (w * d), 0.002, 1500, 0.0002))
    return (sheet, {stock: sheet.faces}) if with_surfaces else sheet
