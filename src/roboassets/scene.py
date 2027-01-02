"""Independent visual and physical adapters. No simulator import at module load."""

from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product

import numpy as np

from .drinkware import loop
from .model import Asset, _vec, frame
from .solids import body_frame
from .surface_maps import surface_key


@dataclass(frozen=True)
class Place:
    name: str
    asset: Asset
    center: tuple = (0, 0, 0)
    yaw: float = 0.0

    def __post_init__(self):
        if (
            not self.name.isidentifier()
            or not isinstance(self.asset, Asset)
            or not np.isfinite(self.yaw)
        ):
            raise ValueError("Invalid placement")
        object.__setattr__(self, "center", tuple(self.root[:3, 3].tolist()))

    @property
    def root(self):
        return frame(self.center, self.yaw)

    @property
    def bounds(self):
        root = self.root
        rotation = root[:3, :3]
        if self.asset.attachments and abs(rotation[0, 0] * rotation[0, 1]) > 1e-10:
            # An oblique handle does not occupy the far corners of a box
            # enclosing the complete vessel. Rotate its members separately.
            mid = np.array([p.center for p in self.asset.parts]) @ rotation.T + self.center
            radius = np.array([p.half for p in self.asset.parts]) @ abs(rotation.T)
            return np.stack([(mid - radius).min(axis=0), (mid + radius).max(axis=0)])
        lo, hi = self.asset.bounds
        mid = root @ np.r_[(lo + hi) / 2, 1]
        radius = abs(rotation) @ ((hi - lo) / 2)
        return np.stack([mid[:3] - radius, mid[:3] + radius])

    @property
    def swept_bounds(self):
        """Conservative world bounds over full joint travel, including visual trim."""
        lo, hi = self.bounds
        root = self.root
        rotation = root[:3, :3]
        signs = np.array(list(product((-1, 1), repeat=3)))
        for j in self.asset.joints:
            corners = np.vstack(
                [
                    part.center + signs * part.half
                    for part in self.asset.parts
                    if part.link == j.name
                ]
            )
            end = j.transform(j.travel)
            points = (corners @ end[:3, :3].T + end[:3, 3]) @ rotation.T + self.center
            lo = np.minimum(lo, points.min(axis=0))
            hi = np.maximum(hi, points.max(axis=0))
            if self.asset.behavior == "garlic_press" and j.name == "piston":
                # The two independent hinge radii enclose every guided pose.
                lever = self.asset.joints[0]
                pivot = rotation @ lever.pivot + self.center
                radius = (
                    np.linalg.norm(np.subtract(j.pivot, lever.pivot))
                    + np.linalg.norm(corners - j.pivot, axis=1).max()
                )
                lo = np.minimum(lo, pivot - radius)
                hi = np.maximum(hi, pivot + radius)
                continue
            if self.asset.behavior == "infuser" and j.name not in ("left", "right"):
                from .collection.infuser import follower_bounds

                shift, radius = follower_bounds(j, corners)
                ends = np.vstack([corners, corners + shift]) @ rotation.T + self.center
                lo = np.minimum(lo, ends.min(axis=0) - radius)
                hi = np.maximum(hi, ends.max(axis=0) + radius)
                continue
            if j.pivot is None:
                continue
            # Each coordinate follows c + a*cos(q) + b*sin(q). Include any
            # interior extrema in the travel interval in addition to both stops.
            offset = corners - j.pivot
            axial = np.outer(offset @ j.axis, j.axis)
            c = (j.pivot + axial) @ rotation.T + self.center
            a = (offset - axial) @ rotation.T
            b = np.cross(j.axis, offset) @ rotation.T
            radius = np.hypot(a, b)
            angle = np.arctan2(b, a)
            peak = angle % (2 * np.pi) <= j.travel
            trough = (angle + np.pi) % (2 * np.pi) <= j.travel
            lo = np.minimum(lo, np.where(trough, c - radius, np.inf).min(axis=0))
            hi = np.maximum(hi, np.where(peak, c + radius, -np.inf).max(axis=0))
        return np.stack([lo, hi])

    def on(self, support, name, asset, *, offset=(0, 0), yaw=0.0, gap=0.0):
        """Place an asset on a named box at rest, relative to the support's center.

        Offsets and yaw use the parent's axes. Gap raises the initial pose above
        the surface. The result is independent, with no attachment or constraint.
        """
        part = next((p for p in self.asset.parts if p.name == support), None)
        if part is None or not part.collision or len(part.size) != 3 or self.asset.movable:
            raise ValueError("Expected a box support on fixed or articulated furniture")
        if name == self.name or not 0 <= gap < np.inf:
            raise ValueError("Expected a new name and a finite non-negative gap")
        if not isinstance(asset, Asset) or not np.isfinite(yaw):
            raise ValueError("Expected an asset and a finite yaw")
        if not asset.movable and (part.link != "fixed" or gap):
            raise ValueError("Fixed assets need a stationary support and zero gap")
        x, y = _vec(offset, 2)
        bottom = min(p.center[2] - p.half[2] for p in asset.parts if p.collision)
        local = np.array(part.center) + (x, y, part.half[2] + gap - bottom)
        child = Place(name, asset, local, yaw)
        lo, hi = child.bounds
        lo[2] -= gap  # Include the entire vertical drop.
        extent = part.half[:2] - part.bevel
        center = np.array(part.center[:2])
        if (lo[:2] < center - extent - 1e-9).any() or (hi[:2] > center + extent + 1e-9).any():
            raise ValueError(f"Object overhangs {support}")
        # Test in furniture coordinates so turning the whole assembly does not
        # change the result. Include overhead shelves, trim and closed doors.
        for other in self.asset.parts:
            if other is part:
                continue
            overlap = np.minimum(hi, other.center + other.half) - np.maximum(
                lo, other.center - other.half
            )
            if (overlap > 1e-9).all():
                raise ValueError(f"Object intersects {other.name}")
        position = self.root @ np.r_[local, 1]
        return Place(name, asset, position[:3], self.yaw + yaw)

    def state(self, world):
        """Current observations under this placement, using stable component names."""
        state = world.observe()
        result = {}
        for alias, key in world.aliases.items():
            if alias.startswith(self.name + "."):
                for field, val in state.items():
                    if field.startswith(key + "."):
                        result[alias[len(self.name) + 1 :] + field[len(key) :]] = val
        return result

    def interaction_points(self, world=None):
        """World positions at rest or after a physical step."""
        root = self.root
        transforms = {"fixed": root, "body": root}
        state = {} if world is None else self.state(world)
        if world is not None and self.asset.movable:
            pose = frame(state["body.position"])
            pose[:3, :3] = state["body.rotation"]
            transforms["body"] = pose @ np.linalg.inv(body_frame(self.asset)[0])
        for joint in self.asset.joints:
            transforms[joint.name] = root @ joint.transform(
                state[joint.name + ".q"] if world is not None else 0
            )
        parts = {p.name: p for p in self.asset.parts}
        points = {}
        for site in self.asset.sites:
            p = parts[site.part]
            points[site.name] = (transforms[p.link] @ np.r_[p.center + p.half * site.offset, 1])[:3]
        return points

    def handle(self, joint, q=0):
        j = next(j for j in self.asset.joints if j.name == joint)
        return (self.root @ j.transform(q) @ np.r_[j.handle, 1])[:3]


def _revolve(profile, sides):
    import robographics as rg

    from .surfaces import revolved

    return rg.Mesh(*revolved(profile, sides))


@lru_cache(maxsize=512)
def _geometry(
    size,
    bevel,
    profile=(),
    coarse=False,
    oval=False,
    segment=None,
    leaf_angles=None,
    sections=(),
    dimpled=False,
):
    import robographics as rg

    if sections:
        from .surfaces import loft

        low = rg.Mesh(*loft(sections, 2))
        return low if coarse else rg.Mesh(*loft(sections)).with_lod(low)

    if leaf_angles is not None:
        from .surfaces import leaf

        return rg.Mesh(*leaf(size, leaf_angles))

    if segment:
        from .surfaces import loop_segment

        low = rg.Mesh(*loop_segment(size, segment, 12))
        return low if coarse else rg.Mesh(*loop_segment(size, segment)).with_lod(low)

    if oval:
        from .surfaces import ellipsoid

        low = rg.Mesh(*ellipsoid(size, 12))
        return low if coarse else rg.Mesh(*ellipsoid(size)).with_lod(low)

    if coarse:
        if profile:
            return _revolve(profile, 12)
        if len(size) == 1:
            return rg.sphere(*size, 10)
        if len(size) == 2:
            return rg.cylinder(*size, sides=10)
        return rg.box(size)
    if profile:
        return _revolve(profile, 48).with_lod(_revolve(profile, 12))
    if len(size) == 1:
        if dimpled:
            from .surfaces import golf_ball

            return rg.Mesh(*golf_ball(*size)).with_lod(rg.sphere(*size, 16))
        return rg.sphere(*size, 32).with_lod(rg.sphere(*size, 10))
    if len(size) == 2:
        return rg.cylinder(*size, bevel, 36).with_lod(rg.cylinder(*size, sides=10))
    block = rg.box(size, bevel)
    return block.with_lod(rg.box(size)) if bevel else block


def _unique(places, *, allow_empty=False):
    places = tuple(places)
    if (not places and not allow_empty) or len({p.name for p in places}) != len(places):
        raise ValueError("Expected distinct named placements")
    return places


class Visuals:
    """Render labels identify moving links. Fixed trim shares the case label.

    Kitchen collection meshes use the GLB surfaces when the renderer and
    exchange extras support them. Pass kitchen_detail=True to require them or
    False to recover the placement order of older recordings.
    """

    KITCHEN_DETAIL = "kitchen/1"

    def __init__(
        self,
        places,
        *,
        light=None,
        label_resolution=512,
        font=None,
        wear=0.0,
        seed=0,
        background=(),
        skins=None,
        kitchen_detail=None,
    ):
        from importlib.util import find_spec

        import robographics as rg

        if kitchen_detail is not None and type(kitchen_detail) is not bool:
            raise ValueError("Expected a boolean kitchen_detail setting")
        available = (
            hasattr(rg, "mesh_from_trimesh")
            and find_spec("trimesh") is not None
            and find_spec("PIL") is not None
        )
        if kitchen_detail and not available:
            raise ValueError(
                "Kitchen detail requires RoboGraphics with mesh_from_trimesh and [assets]"
            )
        detailed = available if kitchen_detail is None else kitchen_detail
        self.kitchen_detail = False

        self._places = _unique(places)
        if light is None and any(p.name == "kitchen_enclosure" for p in self._places):
            from .kitchen_design import kitchen_light

            light = kitchen_light(self._places)
        self.scene = rg.Scene(light or rg.Light())
        self.labels = {}
        self.markings = {}
        self._groups = {}
        self._members = {}
        self._flames = {}
        skins = {} if skins is None else skins
        if set(skins) - {p.name for p in self._places}:
            raise ValueError("Unknown skin placement")
        background = set(background)
        if background - {p.name for p in self._places}:
            raise ValueError("Unknown background placement")
        self._local = {
            p.name: np.linalg.inv(body_frame(p.asset)[0]) for p in self._places if p.asset.movable
        }
        from . import captures
        from . import imported as installed
        from .collection.visual import camera_primitive, kitchen_surfaces
        from .cooking import BURNERS, EFFICIENCY, flame_geometry, is_gas_range

        shell_meshes = {}
        # The renderer batches by mesh identity. Reuse instances within this
        # scene even when another scene evicts a shared cache entry.
        primitives = {}
        for p in self._places:
            imported = skins.get(p.name)
            if p.name not in background and imported is None and p.asset.name in captures.MODELS:
                imported = captures.skin(p.asset)
            if (
                imported is None
                and p.asset.name.startswith("robocasa_")
                and p.asset.name in installed.rows()
                and p.asset == installed.load(p.asset.name)
            ):
                links = {part.name: part.link for part in p.asset.parts}
                for piece in installed.skin(p.asset).parts:
                    link = "body" if p.asset.movable else links[piece.name]
                    key = f"{p.name}.{link}"
                    ident = self.labels.setdefault(key, len(self.labels) + 1)
                    live = self.scene.add(
                        piece.mesh, piece.material, p.root @ piece.local, instance=ident
                    )
                    self._groups.setdefault(key, []).append((live, piece.local))
                continue
            if imported is not None and p.name not in background:
                if imported.asset != p.asset:
                    raise ValueError("Imported skin and proxy do not match")
                key = f"{p.name}.{p.asset.parts[0].link}"
                ident = self.labels.setdefault(key, len(self.labels) + 1)
                for piece in imported.skin.parts:
                    live = self.scene.add(
                        piece.mesh, piece.material, p.root @ piece.local, instance=ident
                    )
                    self._groups.setdefault(key, []).append((live, piece.local))
                continue
            from .robots.bodywork import casings, rotation, skin
            from .surfaces import has_dimples
            from .trim import shells

            authored = kitchen_surfaces(p.asset) if detailed and p.name not in background else {}
            details = {} if authored or p.name in background else shells(p.asset)
            panels = casings(p.asset.name)
            for part in p.asset.parts:
                if not part.visible:
                    continue
                key = f"{p.name}.{part.link}"
                ident = self.labels.setdefault(key, len(self.labels) + 1)
                f = part.finish
                local = frame(part.center)
                if authored or (mapped := surface_key(p.asset, part)):
                    if authored:
                        token = (*authored[part.name], part)
                        if token not in primitives:
                            primitives[token] = camera_primitive(*token)
                        mesh, material = primitives[token]
                        self.kitchen_detail = True
                    else:
                        from .surface_maps import camera_surface

                        mesh, material = camera_surface(mapped, part, p.name in background)
                    live = self.scene.add(mesh, material, p.root @ local, instance=ident)
                    self._groups.setdefault(key, []).append((live, local))
                    self._members[(p.name, part.name)] = [(live, local)]
                    continue
                size = part.size
                bevel = part.bevel
                profile = skin(part, panels.get(part.name))
                detail = details.get(part.name)
                if detail:
                    # Repeated placements use the same part-local shell.
                    mesh_key = (id(p.asset), part.name)
                    if mesh_key not in shell_meshes:
                        shell_meshes[mesh_key] = rg.Mesh(*detail[:3])
                    f = detail[3]
                elif profile:
                    _, size, _ = profile.primitive()
                    bevel = profile.edge
                    local[:3, :3] = rotation(profile.angles)
                elif part.round_axis:
                    i = "xyz".index(part.round_axis)
                    size = (part.size[(i + 1) % 3] / 2, part.size[i])
                    local[:3, :3] = np.roll(np.eye(3), i + 1, axis=0)
                live = self.scene.add(
                    shell_meshes[mesh_key]
                    if detail
                    else _geometry(
                        size,
                        bevel,
                        profile.contour if profile else part.profile,
                        p.name in background,
                        profile is not None and profile.kind == "ellipsoid",
                        loop(p.asset.name, part.name),
                        profile.angles if profile and profile.kind == "leaf" else None,
                        profile.sections if profile else (),
                        dimpled=has_dimples(p.asset.name, part),
                    ),
                    rg.Material(f.rgb, f.roughness, f.metal, f.pattern),
                    p.root @ local,
                    instance=ident,
                )
                self._groups.setdefault(key, []).append((live, local))
                self._members[(p.name, part.name)] = [(live, local)]

            if is_gas_range(p.asset):
                parts = {part.name: part for part in p.asset.parts}
                for name, (_, rating) in BURNERS.items():
                    cap = parts["cap_" + name]
                    key = f"{p.name}.{name}"
                    port = p.root @ frame(cap.center)
                    live = self.scene.add(
                        rg.Mesh(*flame_geometry(cap.size[0])),
                        rg.Material((38, 151, 255), 0.35),
                        port.copy(),
                        instance=self.labels[key],
                    )
                    self._flames[key] = (live, port[2, 3], rating * EFFICIENCY)
                    self._set_flame(key, 0)

            if label_resolution and p.asset.markings and p.name not in background:
                from .printing import mesh

                parts = {part.name: part for part in p.asset.parts}
                for mark in p.asset.markings:
                    part = parts[mark.part]
                    key = f"{p.name}.{part.link}"
                    local = frame(part.center)
                    name = f"{p.name}.print.{mark.name}"
                    ident = len(self.labels) + 1
                    self.labels[name] = ident
                    self.markings[name] = (mark, key)
                    live = self.scene.add(
                        mesh(part, mark, label_resolution, font, wear, seed),
                        rg.Material((255, 255, 255), 0.5),
                        p.root @ local,
                        instance=ident,
                    )
                    self._groups[key].append((live, local))
                    self._members[(p.name, part.name)].append((live, local))

        self.placement_signature = (
            self.scene.placement_signature() if hasattr(self.scene, "placement_signature") else None
        )

    def annotations(self, frame):
        """Visible label rectangles [left, top, right, bottom), clipped by actual occlusion."""
        result = {}
        for name, (mark, key) in self.markings.items():
            ident = self.labels[name]
            y, x = np.nonzero(frame.instance == ident)
            if len(x):
                result[name] = {
                    "text": mark.text,
                    "language": mark.language,
                    "style": mark.style,
                    "link": key,
                    "instance": ident,
                    "pixels": int(len(x)),
                    "box": [int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)],
                }
        return result

    def _move(self, key, matrix):
        for live, local in self._groups[key]:
            np.matmul(matrix, local, out=live)

    def set_robot(self, placement, robot, positions):
        """Pose native visual parts from joint displacements after any world update."""
        place = next((p for p in self._places if p.name == placement), None)
        if place is None or place.asset != robot.asset:
            raise ValueError("Expected a matching robot placement")
        transforms = robot.transforms(positions)
        owners = {name: j.name for j in robot.joints for name in j.members}
        root = place.root
        for part in place.asset.parts:
            if not part.visible:
                continue
            pieces = self._members.get((placement, part.name))
            if not pieces:
                raise ValueError("Articulated rendering requires native robot parts")
            matrix = root @ transforms[owners.get(part.name, "base")]
            for live, local in pieces:
                np.matmul(matrix, local, out=live)

    def set_vehicle(self, vehicle):
        """Display a driven native vehicle. A world update restores the rigid pose."""
        place = vehicle.place
        original = next((p for p in self._places if p.name == place.name), None)
        pieces = self._groups.get(f"{place.name}.body", ())
        parts = [p for p in place.asset.parts if p.visible]
        if original is None or original.asset != place.asset or len(parts) != len(pieces):
            raise ValueError("Expected a matching native vehicle placement")
        root = place.root
        poses = {}
        for wheel in vehicle.wheels:
            matrix = root @ wheel.transform
            for name in wheel.members:
                poses[name] = matrix
        for part, (live, local) in zip(parts, pieces, strict=True):
            np.matmul(poses.get(part.name, root), local, out=live)

    def _set_flame(self, key, level):
        # Stow the complete ring beneath the solid enamel when unlit.
        live, z, _ = self._flames[key]
        live[2, 3] = z - (0.035 if level <= 0 else 0.012 - 0.009 * level)

    def set_joint(self, placement, joint, q):
        """Preview one joint without a world. The next simulation update restores its state."""
        place = next((p for p in self._places if p.name == placement), None)
        drive = (
            None
            if place is None
            else next((j for j in place.asset.joints if j.name == joint), None)
        )
        if drive is None:
            raise ValueError("Unknown placement or joint")
        if place.asset.behavior == "infuser" or (
            place.asset.behavior == "garlic_press" and joint != "basket"
        ):
            for link in _coupled(place.asset):
                self._move(
                    f"{placement}.{link.name}",
                    place.root @ link.transform(q * link.travel / drive.travel),
                )
            return
        key = f"{placement}.{joint}"
        self._move(key, place.root @ drive.transform(q))
        if key in self._flames:
            self._set_flame(key, q / drive.travel)

    def update(self, world, state=None):
        """Use the public observation and alias API. Body poses use principal axes at the center of mass."""
        self._update(self._places, world, state)

    def update_placements(self, world, names, state=None):
        """Update a subset of an initialized scene, leaving other placements untouched.

        Use update() first to apply the full reset. For recorded trajectories
        with fixed scenery, pass every placement that can move at any tick.
        """
        selected = frozenset(names)
        places = tuple(p for p in self._places if p.name in selected)
        if len(places) != len(selected):
            raise ValueError("Unknown visual placement")
        self._update(places, world, state)

    def _update(self, places, world, state):
        if state is None:
            state = world.observe()
        for p in places:
            for j in p.asset.joints:
                key = f"{p.name}.{j.name}"
                self._move(key, p.root @ j.transform(state[world.key(key, "q")]))
                if key in self._flames:
                    watts = state[world.key(f"{p.name}.burner_{j.name}", "watts")]
                    self._set_flame(key, watts / self._flames[key][2])
            if p.asset.movable:
                key = f"{p.name}.body"
                transform = frame(state[world.key(key, "position")])
                transform[:3, :3] = state[world.key(key, "rotation")]
                self._move(key, transform @ self._local[p.name])


def _coupled(asset):
    if asset.behavior in ("paired", "infuser"):
        return asset.joints
    if asset.behavior == "garlic_press":
        return asset.joints[:2]
    return ()


def make_world(places, *, dt=0.005, **options):
    """Create a RoboPhysics world. A mounted arm can be the only moving system."""
    from robophysics.fixture import Fixture
    from robophysics.functional import Machine, Spring
    from robophysics.rigid import Body
    from robophysics.scene import Fixed, StaticScene
    from robophysics.world import World

    from .dynamics import bind_dynamics, spring_label

    fixed, fixtures, bodies, aliases = [], [], [], {}
    systems = []
    gears = []
    has_arm = options.get("arm") is not None
    for p in _unique(places, allow_empty=has_arm):
        if p.asset.fidelity == "L3":
            raise ValueError("Use LiquidScene or deformable for L3")
        model = bind_dynamics(p.asset)
        if model is not p.asset:
            p = replace(p, asset=model)
        root = p.root
        rotation = root[:3, :3]
        groups = {j.name: [] for j in p.asset.joints}
        for part in p.asset.parts:
            if not part.collision:
                continue
            key = f"{p.name}.{part.link}"
            shape = {"radius": part.size[0]} if len(part.size) == 1 else {"half_extents": part.half}
            point = (root @ np.r_[part.center, 1])[:3]
            if p.asset.behavior == "rolling_wheel" and part.link == "wheel":
                from .collection.pizza_wheels import rim_contacts

                groups[part.link].extend(rim_contacts(part, point, rotation, p.name))
                continue
            if part.link == "body":
                local, solid = body_frame(p.asset)
                initial = root @ local
                if solid is not None:
                    shape = {"solid": solid}
                body = Body(part.mass, initial[:3, 3], friction=part.friction, **shape)
                body.rotation[:] = initial[:3, :3]
                bodies.append(body)
                aliases[key] = body
                continue
            box = Fixed(
                point,
                name=f"{p.name}.{part.name}",
                rotation=rotation,
                friction=part.friction,
                **shape,
            )
            if part.link == "fixed":
                fixed.append(box)
            else:
                groups[part.link].append((box, part.mass))
        for j in p.asset.joints:
            key = f"{p.name}.{j.name}"
            shapes, masses = zip(*groups[j.name], strict=True)
            pivot = None if j.pivot is None else (root @ np.r_[j.pivot, 1])[:3]
            if p.asset.behavior == "infuser" and j.name.endswith("_arm"):
                from .collection.infuser import contact_pivot

                pivot = (root @ np.r_[contact_pivot(j), 1])[:3]
            joint = Fixture(
                shapes,
                masses,
                rotation @ j.axis,
                (0, j.travel),
                pivot=pivot,
                damping=j.damping,
                frictionloss=j.resistance,
                name=key,
            )
            if p.asset.behavior == "garlic_press" and j.name == "piston":
                from .collection.koncis_press import guide_fixture

                guide_fixture(joint, root)
            fixtures.append(joint)
            aliases[key] = joint
            if j.spring:
                spec = j.spring
                spring = Spring(joint, spec.stiffness, rest=spec.rest, damping=spec.damping)
                label = spring_label(p.asset, j)
                if f"{p.name}.{label}" in aliases or label in groups:
                    raise ValueError("Spring name conflicts with another component")
                aliases[f"{p.name}.{label}"] = spring
                systems.append(spring)
        coupled = _coupled(p.asset)
        if coupled:
            from robophysics.fixture import Gear

            driver = len(fixtures) - len(p.asset.joints)
            first, *followers = coupled
            for i, other in enumerate(followers, 1):
                gears.append(Gear(driver, driver + i, other.travel / first.travel))
        if p.asset.behavior is not None and p.asset.behavior not in ("paired", "infuser"):
            from .systems import components

            systems.extend(components(p, aliases))
            if p.asset.behavior == "powered":
                from robophysics.functional import lead_screw

                if p.asset.drive.kind == "screw":
                    driver = fixtures.index(aliases[f"{p.name}.shaft"])
                    driven = fixtures.index(aliases[f"{p.name}.ram"])
                    gears.append(lead_screw(driver, driven, p.asset.drive.parameters[1] * 0.001))
    if not (bodies or fixtures or has_arm):
        raise ValueError("Add at least one movable body or articulated asset")
    if fixed:
        options["scene"] = StaticScene(fixed)
    options.setdefault("floor", 0.0)
    return World(
        Machine(*systems, fixtures=fixtures, gears=gears),
        dt=dt,
        bodies=bodies,
        aliases=aliases,
        **options,
    )
