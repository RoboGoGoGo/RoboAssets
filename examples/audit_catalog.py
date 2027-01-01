"""Audit all published presets and write the evidence used by Studio and offline users."""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

import roboassets as ra
from roboassets.collection import VISUALS, recipe
from roboassets.presets import LAB_BOTTLES
from roboassets.reference import reference_id

ROOT = Path(__file__).resolve().parents[1]
VERSION = version("roboassets")
ARCHIVE = ROOT / f"docs/quality-{VERSION}.zip"


def single_surface(shape):
    """Compare visible geometry hidden behind a one-box collision record."""
    kind = shape.kind
    if kind == "oval":
        # The parametric surface is determined by lobe count, depth and tilt.
        return ((kind, shape.data[0]),), np.array(shape.data[1:], dtype=float)
    if kind == "box":
        return ((kind,),), shape.data[0] / np.array(shape.size)
    if kind == "produce":
        from roboassets.collection.produce import _surface

        u, a = np.meshgrid(np.linspace(-1, 1, 49), np.arange(32) * np.pi / 16)
        vertices = np.stack(_surface(shape.data[0], u, a), axis=-1).reshape(-1, 3)
        topology = kind
    else:
        from roboassets.collection.visual import surface_arrays

        vertices, faces, _ = surface_arrays(shape)
        # Compare corresponding vertices only for matching connectivity.
        topology = sha256(np.asarray(faces, dtype="<i4").tobytes()).digest()
    values = (vertices - vertices.min(axis=0)) / np.ptp(vertices, axis=0)
    return ((kind, topology),), values.round(5).ravel()


def geometry(asset):
    """Return normalized visible primitives. Ignore color and non-physical label text."""
    low, high = asset.bounds
    span = high - low
    if not np.isfinite(span).all() or (span <= 0).any() or abs(low[2]) > 1e-7:
        raise ValueError(f"Invalid metric bounds for {asset.name}")
    visible = []
    collision = 0
    for p in asset.parts:
        collision += int(p.collision)
        if not p.visible:
            continue
        profile = tuple((round(r / span[0], 5), round(z / span[2], 5)) for r, z in p.profile)
        visible.append(
            (
                len(p.size),
                p.round_axis or "",
                profile,
                tuple((p.center - low) / span),
                tuple(p.half / span),
            )
        )
    if not collision or not visible:
        raise ValueError(f"Missing collider or visible surface for {asset.name}")
    # Compare scan surfaces rather than reporting all single-box proxies as identical.
    from roboassets import captures

    if asset.name in captures.MODELS:
        signature = bytes.fromhex(captures.MODELS[asset.name]["occupancy"])
        return span, collision, ("capture",), np.frombuffer(signature, dtype=np.uint8).astype(float)
    visible.sort()
    layout = tuple(row[:3] for row in visible)
    if layout == ((3, "", ()),) and asset.name in VISUALS:
        (shape,) = recipe(asset.name).shapes
        return span, collision, *single_surface(shape)
    values = np.round([v for row in visible for vec in row[3:] for v in vec], 5)
    return span, collision, layout, values


def neighbors(groups):
    """Flag matching primitive layouts with close normalized coordinates for human review."""
    for group in groups.values():
        for i, (key, values) in enumerate(group):
            if not i:
                continue
            delta = np.max(np.abs(np.stack([vec for _, vec in group[:i]]) - values), axis=1)
            for j in np.flatnonzero(delta <= 0.015):
                yield group[j][0], key, float(round(delta[j], 6))


def sheet(fields):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(fields)
    return stream, writer


def design_batches(designs, previous):
    """All widths of a design inherit the batch of its first published preset."""
    next_batch = max((row["added_batch"] for row in previous.values()), default=0) + 1
    batches = {}
    for design in designs:
        ids = design.preset_ids
        batch = min(
            (previous[name]["added_batch"] for name in ids if name in previous),
            default=next_batch,
        )
        batches.update(dict.fromkeys(ids, batch))
    return batches


def audit(previous=ARCHIVE):
    with ZipFile(previous) as archive:
        prior = json.loads(archive.read("quality.json"))["items"]
    batches = design_batches(ra.designs(), prior)
    inventory, rows = sheet(
        (
            "id",
            "default_id",
            "family",
            "group",
            "grade",
            "kind",
            "definition",
            "collection",
            "product_variants",
            "physical_basis",
            "annotation",
            "motion",
            "width_mm",
            "depth_mm",
            "height_mm",
            "moving_mass_g",
            "visible_parts",
            "colliders",
            "joints",
            "sites",
            "materials",
            "actions",
            "scope",
            "references",
            "sources",
            "origin",
            "creator",
            "model_source",
            "source_license",
            "origin_note",
        )
    )
    review, flags = sheet(("id", "review"))
    similar, pairs = sheet(("first", "second", "max_normalized_delta"))
    families = defaultdict(Counter)
    layouts = defaultdict(list)
    groups = defaultdict(list)
    items = {}
    counts = Counter()
    for entry in ra.search():
        name = entry.name
        design = ra.design_for(name)
        model = ra.load(name)
        quality = ra.quality(name)
        span, collision, layout, coordinates = geometry(model)
        mass = sum(p.mass for p in model.parts)
        if (
            (entry.motion == "free") != model.movable
            or mass < 0
            or not np.isfinite(mass)
            or (model.movable and not mass)
        ):
            raise ValueError(f"Invalid mass or motion for {name}")
        if bool(model.joints) != (entry.motion == "articulated") or any(
            j.travel <= 0 for j in model.joints
        ):
            raise ValueError(f"Invalid joints for {name}")
        if name == design.default_id:
            layouts[layout].append((name, coordinates))
            families[entry.family]["designs"] += 1
            families[entry.family][quality.grade] += 1
            if quality.references:
                counts["designs_with_reference"] += 1
            counts["designs"] += 1
            counts["designs_" + quality.grade] += 1
            counts["designs_" + entry.collection] += 1
        counts["presets_" + entry.collection] += 1
        if entry.product and quality.product_variants[0] == name:
            counts["product_groups"] += 1
        groups[quality.group].append(name)
        counts["presets"] += 1
        counts["presets_" + quality.grade] += 1
        counts[entry.motion] += 1
        families[entry.family]["presets"] += 1
        if quality.references:
            counts["with_reference"] += 1
        issues = []
        if not entry.product:
            issues.append("check related reference" if quality.references else "source needed")
        if model.movable and len(layout) > 1 and collision == 1:
            issues.append("single collider for multipart shape")
        annotation = None
        sites = model.sites
        if (
            not sites
            or ("grasp" in entry.interactions and not any("grasp" in s.actions for s in sites))
        ) and (ref := reference_id(name)):
            sites = ra.reference(ref).sites
            annotation = ref
        if (
            entry.motion == "free"
            and "grasp" in entry.interactions
            and not any("grasp" in s.actions for s in sites)
        ):
            issues.append("check grasp annotation")
        for issue in issues:
            flags.writerow((name, issue))
            counts[issue] += 1
        grams = round(mass * 1000, 3) if mass else None
        rows.writerow(
            (
                name,
                design.default_id,
                entry.family,
                quality.group,
                quality.grade,
                quality.kind,
                quality.definition,
                entry.collection,
                " ".join(quality.product_variants),
                "supplier dimensions, estimated mass" if name in LAB_BOTTLES else "estimated",
                annotation,
                entry.motion,
                *np.round(span * 1000, 3),
                grams,
                len(layout),
                collision,
                len(model.joints),
                len(sites),
                " ".join(entry.materials),
                " ".join(entry.interactions),
                *(
                    " | ".join(getattr(r, attr) for r in quality.references)
                    for attr in ("scope", "name", "source")
                ),
                quality.origin.kind,
                quality.origin.creator,
                quality.origin.source,
                quality.origin.license,
                quality.origin.note,
            )
        )
        counts["presets_" + quality.origin.kind] += 1
        items[name] = {
            **asdict(quality),
            "added_batch": batches[name],
            **({"specification": asdict(LAB_BOTTLES[name])} if name in LAB_BOTTLES else {}),
            "mass": grams,
            "colliders": collision,
            "sites": len(sites),
            "annotation": annotation,
        }
    for first, second, distance in neighbors(layouts):
        pairs.writerow((first, second, distance))
        counts["similar_pairs"] += 1
        if distance == 0:
            counts["same_normalized_layout"] += 1
    counts["groups"] = len(groups)
    counts["families"] = len(families)
    family, fw = sheet(("family", "presets", "designs", "Q0", "Q1", "Q2", "Q3", "Q4"))
    for key, stats in sorted(families.items()):
        fw.writerow(
            (key, *(stats[k] for k in ("presets", "designs", "Q0", "Q1", "Q2", "Q3", "Q4")))
        )
    return {
        "inventory.csv": inventory.getvalue(),
        "review.csv": review.getvalue(),
        "families.csv": family.getvalue(),
        "similar.csv": similar.getvalue(),
        "summary.json": json.dumps(counts, indent=2, sort_keys=True),
        "quality.json": json.dumps(
            {"version": VERSION, "items": items}, separators=(",", ":"), ensure_ascii=False
        ),
        "README.txt": """RoboAssets catalog audit. Moving masses are model estimates.
The lab_bottles series uses supplier diameter, height with cap, nominal closure size and bore.
Other dimensions are estimates. Collection identifies the individual ID. A product line may
include several different packages or representations, identified in product_variants.
Fixed hardware has no simulated mass. Moving mass on articulated models covers moving links only.
Origin identifies model authorship. Product links describe reference goods. For adaptations, retain upstream credits and notices.
Q0 has no direct product identity. Component, family, size and candidate references are comparisons only.
Q1 identifies a real reference product. Measurements, appearance and operation remain unverified.
Use ra.reference(annotation) for sites supplied by an annotated configuration.
In quality.json, added_batch orders designs by first catalog appearance, newest last.
Definition paths are relative to src/roboassets. Use ra.load(id) for the base shape.
Groups retain all preset IDs. They share a width series or the first module in an assembly.
Similar pairs share primitive types and profiles with normalized positions and half extents
within 0.015 on each axis. Single sculpted surfaces use normalized vertices of matching
topology or sampled profiles. Review candidates visually before substituting a model.
A review flag is a reason to inspect a model, not a finding that the model is invalid.
""",
        "LICENSE": (ROOT / "LICENSE").read_text(),
        "LICENSE-CONTENT": (ROOT / "LICENSE-CONTENT").read_text(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path, default=ARCHIVE)
    parser.add_argument(
        "--previous", type=Path, help="Prior published audit when starting a new release"
    )
    args = parser.parse_args()
    previous = args.previous or (args.output if args.output.exists() else ARCHIVE)
    files = audit(previous)
    print(files["summary.json"])
    if args.check:
        with ZipFile(args.output) as archive:
            if set(archive.namelist()) != files.keys() or any(
                archive.read(k) != v.encode() for k, v in files.items()
            ):
                raise SystemExit("Stale audit. Run python examples/audit_catalog.py")
        return
    with ZipFile(args.output, "w") as archive:
        for name, data in files.items():
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    main()
