"""Immutable metric geometry and deterministic, versioned JSON interchange."""

import json
import math
from dataclasses import asdict, dataclass, replace

import numpy as np

from .dynamics import Drive, Spring
from .materials import Material, Reading


def _vec(value, n=3):
    array = np.asarray(value, dtype=float)
    if array.shape != (n,) or not np.isfinite(array).all():
        raise ValueError(f"Expected {n} finite numbers")
    return tuple(array.tolist())


def _name(value):
    if not isinstance(value, str) or not value.isidentifier():
        raise ValueError("Names must be identifiers")


def frame(center=(0, 0, 0), yaw=0):
    c, s = math.cos(yaw), math.sin(yaw)
    m = np.eye(4)
    m[:3, :3] = ((c, -s, 0), (s, c, 0), (0, 0, 1))
    m[:3, 3] = _vec(center)
    return m


@dataclass(frozen=True)
class Finish:
    rgb: tuple
    roughness: float = 0.52
    metal: float = 0
    pattern: str = "plain"

    def __post_init__(self):
        object.__setattr__(self, "rgb", _vec(self.rgb))
        if not (
            min(self.rgb) >= 0
            and max(self.rgb) <= 255
            and 0.05 <= self.roughness <= 1
            and 0 <= self.metal <= 1
            and self.pattern in ("plain", "oak", "oak_cross", "stone", "brushed")
        ):
            raise ValueError("Invalid material")


@dataclass(frozen=True)
class Part:
    """Full box dimensions, (radius, height) for a cylinder or (radius,) for a sphere."""

    name: str
    center: tuple
    size: tuple
    finish: Finish
    link: str = "fixed"
    mass: float = 0.0
    friction: float = 0.55
    bevel: float = 0.0
    collision: bool = True
    visible: bool = True
    profile: tuple = ()
    material: Material | None = None
    mass_source: Reading | None = None
    round_axis: str | None = None  # Draw a cylinder inside this box envelope.

    @classmethod
    def revolved(cls, name, profile, finish, link="fixed", *, xy=(0, 0)):
        """Visual surface around Z from (radius, height) points in metres, outside first."""
        points = tuple(_vec(row, 2) for row in profile)
        if len(points) < 3:
            raise ValueError("A profile needs at least three points")
        radii, z = zip(*points, strict=True)
        mid = (min(z) + max(z)) / 2
        return cls(
            name,
            (*_vec(xy, 2), mid),
            (max(radii), max(z) - min(z)),
            finish,
            link,
            collision=False,
            profile=tuple((r, h - mid) for r, h in points),
        )

    def __post_init__(self):
        _name(self.name)
        _name(self.link)
        if self.material is not None and not (
            self.collision
            and isinstance(self.material, Material)
            and self.material.friction.value == self.friction
        ):
            raise ValueError("Material must match collider friction")
        if self.mass_source is not None and not (
            self.mass > 0
            and isinstance(self.mass_source, Reading)
            and self.mass_source.value == self.mass
        ):
            raise ValueError("Mass source must match moving mass")
        n = len(self.size)
        object.__setattr__(self, "center", _vec(self.center))
        object.__setattr__(self, "size", _vec(self.size, n))
        if n not in (1, 2, 3) or min(self.size) <= 0 or not isinstance(self.finish, Finish):
            raise ValueError("Expected positive dimensions and a finish")
        if (
            type(self.visible) is not bool
            or type(self.collision) is not bool
            or not (self.visible or self.collision)
        ):
            raise ValueError("Part needs a visual or physical role")
        if (
            not 0 <= self.friction < math.inf
            or not 0 <= self.mass < math.inf
            or not 0 <= self.bevel < min(self.size) / 2
        ):
            raise ValueError("Invalid mass, friction or bevel")
        profile = tuple(_vec(row, 2) for row in self.profile)
        object.__setattr__(self, "profile", profile)
        if profile:
            if self.collision or n != 2 or self.bevel or not 3 <= len(profile) <= 256:
                raise ValueError("Profiles require a visual-only cylinder envelope")
            radius, height = self.size
            pairs = tuple(zip(profile, profile[1:], strict=False))
            area = sum(r * h - s * z for (r, z), (s, h) in pairs)
            if (
                area <= 0
                or not (
                    profile[0][0] == profile[-1][0] == 0
                    or (profile[0] == profile[-1] and profile[0][0] > 0)
                )
                or any(r <= 0 for r, _ in profile[1:-1])
                or any(r > radius or abs(z) > height / 2 + 1e-10 for r, z in profile)
                or any(a == b for a, b in pairs)
            ):
                raise ValueError("Invalid revolved profile or envelope")
        if self.round_axis is not None:
            if n != 3 or self.round_axis not in ("x", "y", "z") or not self.visible:
                raise ValueError("Expected a visible box with a cylinder axis")
            i = "xyz".index(self.round_axis)
            if self.size[(i + 1) % 3] != self.size[(i + 2) % 3]:
                raise ValueError("Cylinder envelope requires equal cross dimensions")
        if (self.mass > 0) != (self.link != "fixed" and self.collision):
            raise ValueError("Only moving collision parts require positive mass")

    @property
    def half(self):
        if len(self.size) == 3:
            return np.array(self.size) / 2
        r = self.size[0]
        return np.array([r, r, r if len(self.size) == 1 else self.size[1] / 2])


@dataclass(frozen=True)
class Joint:
    name: str
    axis: tuple
    travel: float
    handle: tuple
    pivot: tuple | None = None
    damping: float = 2.0
    resistance: float = 0.05
    spring: Spring | None = None

    def __post_init__(self):
        _name(self.name)
        if self.spring is not None and not isinstance(self.spring, Spring):
            raise ValueError("Invalid joint spring")
        if self.name in ("fixed", "body") or not (
            0 < self.travel < math.inf
            and 0 <= self.damping < math.inf
            and 0 <= self.resistance < math.inf
        ):
            raise ValueError("Invalid joint")
        axis = np.array(_vec(self.axis))
        length = np.linalg.norm(axis)
        if not 0 < length < math.inf:
            raise ValueError("Invalid axis")
        if abs(length - 1) > 1e-15:
            axis /= length
        object.__setattr__(self, "axis", tuple(axis.tolist()))
        object.__setattr__(self, "handle", _vec(self.handle))
        if self.pivot is not None:
            object.__setattr__(self, "pivot", _vec(self.pivot))

    def transform(self, q):
        if not -1e-9 <= q <= self.travel + 1e-9:
            raise ValueError("Joint outside range")
        if self.pivot is None:
            return frame(np.array(self.axis) * q)
        x, y, z = self.axis
        k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        m = np.eye(4)
        m[:3, :3] += np.sin(q) * k + (1 - np.cos(q)) * (k @ k)
        m[:3, 3] = self.pivot - m[:3, :3] @ self.pivot
        return m


@dataclass(frozen=True)
class Radial:
    """Polygonal base followed by annular walls. All dimensions in metres.

    Rows with zero inner radius form one closed, convex solid.
    A zero foot and first height specify an open through bore. In that case
    inner radii are measured to the flats of the regular polygon so a shaft
    of the nominal size can fit along the entire axis.
    """

    foot: float
    sections: tuple
    sides: int = 12

    def __post_init__(self):
        rows = tuple(_vec(row) for row in self.sections)
        object.__setattr__(self, "sections", rows)
        if not (
            type(self.sides) is int
            and 8 <= self.sides <= 48
            and self.sides % 4 == 0
            and 0 <= self.foot < math.inf
            and 1 <= len(rows) <= 16
        ):
            raise ValueError("Invalid radial resolution or base")
        if self.foot == 0:
            if len(rows) < 2 or rows[0][0] != 0:
                raise ValueError(
                    "An open bore starts at zero height and needs two or more sections"
                )
            if any(i >= r * math.cos(math.pi / self.sides) for _, r, i in rows):
                raise ValueError("Bore crosses the outer wall")
        filled = bool(self.foot) and all(inner == 0 for _, _, inner in rows)
        if not filled and len(rows) == 1:
            raise ValueError("Open walls need two sections")
        last = 0 if self.foot else -1
        radius, slope = self.foot, math.inf
        for z, outer, inner in rows:
            if z <= last or not 0 <= inner < outer or (inner == 0) != filled:
                raise ValueError("Expected increasing height and valid wall radii")
            if filled:
                tangent = (outer - radius) / (z - last)
                if tangent > slope + 1e-9:
                    raise ValueError("A filled radial profile must be convex")
                radius, slope = outer, tangent
            last = z

    @property
    def contoured(self):
        """Several solid rings, as distinct from a hollow vessel or one frustum."""
        return len(self.sections) > 1 and self.sections[0][2] == 0

    @property
    def capacity(self):
        """Interior volume below the rim in cubic metres."""
        if not self.foot:
            return 0.0
        area = self.sides * math.sin(2 * math.pi / self.sides) / 2
        return area * sum(
            (h - z) * (a * a + a * b + b * b) / 3
            for (z, _, a), (h, _, b) in zip(self.sections, self.sections[1:], strict=False)
        )


@dataclass(frozen=True)
class Marking:
    """A printed region relative to a part face. Size is a fraction of the face."""

    name: str
    part: str
    text: str
    face: str = "front"
    size: tuple = (0.9, 0.9)
    offset: tuple = (0, 0)
    style: str = "paper"
    language: str = "und"

    def __post_init__(self):
        _name(self.name)
        _name(self.part)
        object.__setattr__(self, "size", _vec(self.size, 2))
        object.__setattr__(self, "offset", _vec(self.offset, 2))
        if (
            not isinstance(self.text, str)
            or not self.text.strip()
            or len(self.text) > 1024
            or "\0" in self.text
        ):
            raise ValueError("Expected printable label text")
        if self.face not in (
            "front",
            "back",
            "left",
            "right",
            "top",
            "bottom",
        ) or self.style not in (
            "paper",
            "display",
            "key",
            "carton",
            "warning",
            "qr",
            "barcode",
            "badge",
        ):
            raise ValueError("Unknown face or marking style")
        if (
            not isinstance(self.language, str)
            or not self.language.strip()
            or any(
                length <= 0 or length + 2 * abs(offset) > 1 + 1e-9
                for length, offset in zip(self.size, self.offset, strict=True)
            )
        ):
            raise ValueError("Marking must fit its face and declare a language")


@dataclass(frozen=True)
class Site:
    """Named action point in normalized part coordinates, center 0 and faces ±1."""

    name: str
    part: str
    actions: tuple
    offset: tuple = (0, 0, 0)

    def __post_init__(self):
        _name(self.name)
        _name(self.part)
        if not self.actions or isinstance(self.actions, str):
            raise ValueError("Expected actions")
        for action in self.actions:
            _name(action)
        object.__setattr__(self, "actions", tuple(self.actions))
        object.__setattr__(self, "offset", _vec(self.offset))
        if max(map(abs, self.offset)) > 1:
            raise ValueError("Interaction point outside part")


@dataclass(frozen=True)
class Asset:
    name: str
    parts: tuple
    joints: tuple = ()
    radial: Radial | None = None
    behavior: str | None = None
    compound: bool = False
    markings: tuple = ()
    sites: tuple = ()
    attachments: tuple = ()
    drive: Drive | None = None
    sensors: tuple = ()
    specimen: str | None = None

    def __post_init__(self):
        _name(self.name)
        object.__setattr__(self, "parts", tuple(self.parts))
        object.__setattr__(self, "joints", tuple(self.joints))
        links = {j.name for j in self.joints}
        if (
            len(links) != len(self.joints)
            or not self.parts
            or len({p.name for p in self.parts}) != len(self.parts)
        ):
            raise ValueError("Missing parts or duplicate names")
        for field, kind in (("markings", Marking), ("sites", Site)):
            items = tuple(getattr(self, field))
            if items:
                names = {p.name for p in self.parts if p.visible or kind is Site}
                if any(not isinstance(m, kind) or m.part not in names for m in items) or len(
                    {m.name for m in items}
                ) != len(items):
                    raise ValueError(f"Invalid {field} or duplicate names")
            object.__setattr__(self, field, items)
        object.__setattr__(self, "sensors", tuple(self.sensors))
        if self.specimen is not None:
            from .fresh import specimen_info
            from .fruit_shape import components

            info = specimen_info(self.specimen)
            parts, sites, hull = components(info)
            # Older tomato GGG files used the same meridian with 16 facets.
            # Retain their recorded contact mesh and validate every section.
            if info.food == "tomato" and self.radial is not None and self.radial.sides == 16:
                hull = replace(hull, sides=16)
            if (
                self.name not in info.aliases
                or self.parts != parts
                or self.sites != sites
                or self.radial not in (None, hull)
            ):
                raise ValueError("Specimen does not match the food or skin geometry")
        if self.sensors:
            from .sensors import validate_mounts

            validate_mounts(self)
        used = {p.link for p in self.parts}
        if "body" in used:
            if used != {"body"} or links or sum(p.collision for p in self.parts) != 1:
                raise ValueError("A free asset needs one collision proxy and no fixtures")
        elif used - {"fixed"} != links:
            raise ValueError("Joint and link names do not match")
        if self.drive is not None and (
            not isinstance(self.drive, Drive) or self.behavior != "powered"
        ):
            raise ValueError("Expected a powered asset")
        if self.behavior in ("liquid", "sheet", "foam"):
            proxy = next((p for p in self.parts if p.collision), None)
            if not self.movable or proxy is None:
                raise ValueError("A coupled model needs a free body")
            if self.behavior == "liquid":
                if (
                    not isinstance(self.radial, Radial)
                    or not self.radial.capacity
                    or not np.allclose(proxy.center, (0, 0, proxy.size[-1] / 2), rtol=0, atol=1e-10)
                ):
                    raise ValueError("Expected an open vessel based at the origin")
            elif len(proxy.size) != 3:
                raise ValueError("Expected a box for deformable geometry")
        elif self.behavior == "powered":
            if self.drive is None:
                from .powered import POWERED

                if (
                    self.name not in POWERED
                    or {r[0] for r in POWERED[self.name]["drives"]} != links
                ):
                    raise ValueError("Invalid powered device or missing joint")
            else:
                required = {"control"}
                if self.drive.guard:
                    required.add("lid")
                required.update(
                    {
                        "motor": ("shaft",),
                        "pump": ("shaft",),
                        "screw": ("shaft", "ram"),
                        "linear": ("carriage",),
                        "burner": ("valve",),
                        "sound": ("tuner",),
                    }.get(self.drive.kind, ())
                )
                if not required <= links:
                    raise ValueError("Missing drive joint")
        elif self.behavior == "ejector":
            if (
                len(self.joints) != 1
                or self.joints[0].name != "eject"
                or self.joints[0].spring is None
            ):
                raise ValueError("Ejector requires one spring-return eject joint")
        elif self.behavior == "locking_tongs":
            from .collection.tongs import TONGS

            if self.name not in TONGS or self.joints != TONGS[self.name].linkage():
                raise ValueError("Invalid locking tongs linkage")
        elif self.behavior == "garlic_press":
            from .collection.koncis_press import KONCIS, linkage

            if self.name != KONCIS or self.joints != linkage():
                raise ValueError("Invalid KONCIS garlic press linkage")
        elif self.behavior == "infuser":
            from .collection.infuser import IDEALISK, linkage

            if self.name != IDEALISK or self.joints != linkage():
                raise ValueError("Invalid tea infuser linkage")
        elif self.behavior == "paired":
            if len(self.joints) != 2:
                raise ValueError("Paired motion requires exactly two joints")
        elif self.behavior == "rolling_wheel":
            rims = [p for p in self.parts if p.link == "wheel" and p.collision]
            if (
                links != {"wheel"}
                or len(rims) != 1
                or rims[0].name != "rolling_edge"
                or len(rims[0].size) != 2
                or self.joints[0].pivot != rims[0].center
                or self.joints[0].axis != (0, 0, 1)
            ):
                raise ValueError("Expected a wheel mounted on its central axle")
        elif self.behavior == "latched":
            if not {"door", "release"} <= links:
                raise ValueError("Latch requires a release and door")
        elif self.behavior is not None:
            required = {
                "refrigerator": "door",
                "microwave": "door",
                "dishwasher": "door",
                "keyboard": "press_space",
                "oven": "door",
                "lamp": "arm",
                "sink": "spout",
                "signal": "control",
                "water": "valve",
                "spring_water": "valve",
                "spring_press": "stamp",
                "swivel": "swivel",
            }
            if self.behavior not in required or required[self.behavior] not in links:
                raise ValueError("Unknown behavior or missing joint")
        if type(self.compound) is not bool:
            raise ValueError("Expected a boolean compound flag")
        if self.compound:
            if (
                not self.supports_detail
                or self.radial is not None
                or any(len(p.size) != 3 for p in self.parts if p.collision or p.visible)
            ):
                raise ValueError("Compound collision requires a free assembly of boxes")
        if self.radial is not None:
            proxy = next((p for p in self.parts if p.collision), None)
            if not (
                isinstance(self.radial, Radial)
                and self.movable
                and len(proxy.size) == 2
                and self.radial.sections[-1][0] == proxy.size[1]
                and max(self.radial.foot, *(row[1] for row in self.radial.sections))
                <= proxy.size[0]
            ):
                raise ValueError("Radial collision must fit the free cylinder")
        object.__setattr__(self, "attachments", tuple(self.attachments))
        if self.attachments:
            if self.radial is None or len(set(self.attachments)) != len(self.attachments):
                raise ValueError("Attachments need a radial body")
            for key in self.attachments:
                box = next((p for p in self.parts if p.name == key), None)
                if (
                    box is None
                    or not box.visible
                    or len(box.size) != 3
                    or np.all(
                        abs(np.subtract(box.center, proxy.center)) < box.half + proxy.half - 1e-10
                    )
                ):
                    raise ValueError("Attachment must be a box outside the radial envelope")
        for link in used:
            group = [p for p in self.parts if p.link == link]
            if not any(p.visible for p in group) or not any(p.collision for p in group):
                raise ValueError("Each link needs geometry and collision")
        for j in self.joints:
            if not any(
                p.link == j.name
                and p.collision
                and np.all(np.abs(np.subtract(j.handle, p.center)) <= p.half + 1e-9)
                for p in self.parts
            ):
                raise ValueError("Interaction point misses the moving collider")

    @property
    def bounds(self):
        lo = np.min([p.center - p.half for p in self.parts], axis=0)
        hi = np.max([p.center + p.half for p in self.parts], axis=0)
        return np.stack([lo, hi])

    @property
    def product(self):
        """Look up the real product associated with this asset ID in the local catalog."""
        from .library import _PRODUCTS

        return _PRODUCTS.get(self.name)

    @property
    def fidelity(self):
        if self.behavior in ("liquid", "sheet", "foam"):
            return "L3"
        if self.behavior is not None:
            return "L2"
        return "L1" if self.radial is not None or self.compound else "L0"

    @property
    def supports_detail(self):
        """Whether the default proxy can be upgraded to detailed L1 contact."""
        if not self.movable or self.behavior:
            return False
        if self.specimen is not None:
            return True
        proxy = next(p for p in self.parts if p.collision)
        if len(proxy.size) == 2:
            return True
        visible = [p for p in self.parts if p.visible]
        if any(p.profile for p in visible):
            from .drinkware import DRINKWARE

            return self.name in DRINKWARE
        if len(visible) == 1 and len(proxy.size) == 3 and len(visible[0].size) == 3:
            from .collection.contact import sectioned

            return sectioned(self.name, visible[0])
        return len(proxy.size) == 3 and len(visible) >= 2 and all(len(p.size) == 3 for p in visible)

    @property
    def movable(self):
        return self.parts[0].link == "body"

    def affordances(self):
        return tuple(dict.fromkeys(action for site in self.sites for action in site.actions))

    def dumps(self):
        spec = asdict(self)
        version = "roboassets/1"
        for row in spec["parts"]:
            if row["profile"]:
                version = max(version, "roboassets/2")
            else:
                del row["profile"]
            for field in ("material", "mass_source"):
                if row[field] is None:
                    del row[field]
                else:
                    version = "roboassets/3"
        for field in ("radial", "behavior"):
            if spec[field] is None:
                del spec[field]
            else:
                version = "roboassets/3"
        for row in spec["parts"]:
            if row["round_axis"] is None:
                del row["round_axis"]
            else:
                version = "roboassets/4"
        if self.compound:
            version = "roboassets/4"
        else:
            del spec["compound"]
        for key in ("markings", "sites", "attachments"):
            if spec[key]:
                version = "roboassets/5"
            else:
                del spec[key]
        if self.drive is None:
            del spec["drive"]
        else:
            version = "roboassets/6"
        for row in spec["joints"]:
            if row["spring"] is None:
                del row["spring"]
            else:
                version = "roboassets/6"
        if self.sensors:
            from .sensors import mount_record

            version = "roboassets/7"
            spec["sensors"] = [mount_record(m) for m in self.sensors]
        else:
            del spec["sensors"]
        if self.specimen is None:
            del spec["specimen"]
        if self.specimen is not None or (self.radial and self.radial.contoured):
            version = "roboassets/8"
        return json.dumps({"schema": version, "asset": spec}, sort_keys=True, allow_nan=False)

    @classmethod
    def loads(cls, text):
        doc = json.loads(text)
        if doc.get("schema") not in (
            "roboassets/1",
            "roboassets/2",
            "roboassets/3",
            "roboassets/4",
            "roboassets/5",
            "roboassets/6",
            "roboassets/7",
            "roboassets/8",
        ):
            raise ValueError("Unknown asset version")
        spec = doc["asset"]
        version = int(doc["schema"][-1])
        dynamics = "drive" in spec or any("spring" in j for j in spec["joints"])
        if version < 8 and ("sensors" in spec) != (version == 7):
            raise ValueError("Sensor declarations require roboassets/7")
        if "sensors" in spec:
            from .sensors import parse_mount

            if not isinstance(spec["sensors"], list) or not spec["sensors"]:
                raise ValueError("Expected installed sensors")
            spec["sensors"] = tuple(parse_mount(m) for m in spec["sensors"])
        if version < 7 and dynamics != (version == 6):
            raise ValueError("Drive ratings and springs require roboassets/6")
        if "drive" in spec:
            spec["drive"] = Drive(**spec["drive"])
        for row in spec["joints"]:
            if "spring" in row:
                row["spring"] = Spring(**row["spring"])
        if version < 6 and ("markings" in spec or "sites" in spec or "attachments" in spec) != (
            version == 5
        ):
            raise ValueError("Annotations require roboassets/5")
        if version >= 5:
            spec["markings"] = tuple(Marking(**m) for m in spec.get("markings", ()))
            spec["sites"] = tuple(Site(**m) for m in spec.get("sites", ()))
        rounded = "compound" in spec or any("round_axis" in row for row in spec["parts"])
        if (
            (rounded and version < 4)
            or (not rounded and version == 4)
            or spec.get("compound", True) is not True
        ):
            raise ValueError("Compound or rounded geometry requires roboassets/4")
        if "behavior" in spec and version < 3:
            raise ValueError("Behavior requires roboassets/3")
        if "radial" in spec:
            if version not in (3, 5, 6, 7, 8):
                raise ValueError("Radial shapes require roboassets/3")
            spec["radial"] = Radial(**spec["radial"])
        if "specimen" in spec:
            _name(spec["specimen"])
        contoured = "radial" in spec and spec["radial"].contoured
        if (contoured or "specimen" in spec) != (version == 8):
            raise ValueError("Specimens and filled contours require roboassets/8")
        parts = []
        for row in spec.pop("parts"):
            if "profile" in row and doc["schema"] == "roboassets/1":
                raise ValueError("Profiles require roboassets/2")
            if "material" in row or "mass_source" in row:
                if version < 3:
                    raise ValueError("Physical records require roboassets/3")
                if "mass_source" in row:
                    row["mass_source"] = Reading(**row["mass_source"])
                if "material" in row:
                    m = row["material"]
                    m["friction"] = Reading(**m["friction"])
                    if m.get("density") is not None:
                        m["density"] = Reading(**m["density"])
                    row["material"] = Material(**m)
            parts.append(Part(finish=Finish(**row.pop("finish")), **row))
        if spec.get("behavior") == "garlic_press":
            from .collection.koncis_press import guided_joint

            joints = [guided_joint(**j) for j in spec.pop("joints")]
        elif spec.get("behavior") == "infuser":
            from .collection.infuser import guided_joint

            joints = [guided_joint(**j) for j in spec.pop("joints")]
        else:
            joints = [Joint(**j) for j in spec.pop("joints")]
        return cls(parts=parts, joints=joints, **spec)
