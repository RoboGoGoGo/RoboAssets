"""Reconcile the 0.21.0 generator families with every published preset."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import roboassets as ra
from roboassets.collection import craft, daily, habitat, ikea, living, operate, originals
from roboassets.workbench import volumes

DOCS = Path(__file__).resolve().parents[1] / "docs"
OUT = DOCS / "reviews"
GRIDS = {36: originals, 37: living, 38: habitat, 39: craft, 40: operate}
STANDALONE = {"mount_socket", "slide_rail"}


def released_previews(names):
    """Read the same model previews as Studio without requiring a generated catalog."""
    release = version("roboassets")
    base = DOCS / f"studio-previews-{release}.zip"
    details = DOCS / f"studio-details-{release}.zip"
    tools = DOCS.parent / "studio/public/reviews/striking-studies.zip"
    meshes = DOCS / f"studio-meshes-{release}.json.gz"
    revision = sha256(meshes.read_bytes()).hexdigest().encode()
    with ZipFile(base) as archive:
        revised = (
            "meshes.sha256" not in archive.namelist()
            or archive.read("meshes.sha256").strip() != revision
        )
    if revised:
        with ZipFile(details) as archive:
            if archive.read("meshes.sha256").strip() != revision:
                raise ValueError("Rebuild Studio's revised previews before auditing")

    # A few products also ship with rooms. The packaged product, revised
    # mesh and replacement tool images take precedence in that order.
    packs = sorted(set(DOCS.glob(f"*-{release}.zip")) - {base, details})
    paths = [base, *packs, *([details] if revised else []), tools]
    sources = {}
    for path in paths:
        with ZipFile(path) as archive:
            for member in archive.namelist():
                if not member.endswith(".webp"):
                    continue
                key = Path(member).stem
                if key in names:
                    sources[key] = (path, member)
    if missing := set(names) - sources.keys():
        raise ValueError(f"Missing previews for {len(missing)} IDs, including {min(missing)}")
    by_pack = {}
    for key, (path, member) in sources.items():
        by_pack.setdefault(path, []).append((key, member))
    for path, entries in by_pack.items():
        with ZipFile(path) as archive:
            for key, member in entries:
                yield key, archive.read(member)


def grid_positions():
    positions = {}
    for batch, module in GRIDS.items():
        for pack, names in module.PACKS.items():
            if len(names) != 100:
                raise ValueError(pack)
            for i, name in enumerate(names):
                if name in positions:
                    raise ValueError(name)
                row, column = divmod(i, 10)
                positions[name] = (batch, pack, row + 1, column + 1)
    return positions


def closest(pairs, defaults):
    # Collapse width variants only after comparing every pair. Keep both
    # preset IDs so the reported match can be inspected at the right sizes.
    matches = {}
    for pair in pairs:
        a, b = pair["first"], pair["second"]
        if defaults[a] == defaults[b]:
            continue
        for src, other in ((a, b), (b, a)):
            key = defaults[src]
            candidate = (float(pair["max_normalized_delta"]), src, other)
            if key not in matches or candidate < matches[key]:
                matches[key] = candidate
    return matches


def audit():
    with ZipFile(DOCS / "quality-0.21.0.zip") as archive:
        inventory = list(csv.DictReader(io.StringIO(archive.read("inventory.csv").decode())))
        defaults = {r["id"]: r["default_id"] for r in inventory}
        quality = json.loads(archive.read("quality.json"))["items"]
        matches = closest(
            csv.DictReader(io.StringIO(archive.read("similar.csv").decode())), defaults
        )
    with ZipFile(OUT / "after-operate.zip") as archive:
        coverage = {
            r["id"]: r for r in csv.DictReader(io.StringIO(archive.read("coverage.csv").decode()))
        }
    # Preserve the historical visual audit. Each subsequent original supplies
    # its own reviewed preview in the downloadable pack.
    digests = {row["preview_sha256"] for row in coverage.values()}
    # Preserve the original review reason while tracking the replacement previews.
    with ZipFile(DOCS.parent / "studio/public/reviews/striking-studies.zip") as archive:
        for row in json.loads(archive.read("index.json"))["models"]:
            name = row["name"]
            digest = sha256(archive.read(f"previews/{name}.webp")).hexdigest()
            if digest in digests or defaults[name] in matches:
                raise ValueError(f"Recheck striking tool preview or layout for {name}")
            digests.add(digest)
            coverage[name].update(preview_sha256=digest, manual_flag="striking tool repair")
    for volume in volumes():
        with ZipFile(DOCS / f"{volume}-{version('roboassets')}.zip") as archive:
            for row in json.loads(archive.read("index.json"))["models"]:
                name = row["name"]
                digest = sha256(archive.read(f"previews/{name}.webp")).hexdigest()
                if name in coverage or digest in digests or name in matches:
                    raise ValueError(f"Check repeated ID, preview or layout for {name}")
                digests.add(digest)
                coverage[name] = {"default_id": name, "manual_flag": "", "preview_sha256": digest}
    # Preserve the original review of single-box models even where the
    # comparison of actual surfaces has retired the old peer.
    with (OUT / "single-surfaces.csv").open() as stream:
        for row in csv.DictReader(stream):
            name = row["id"]
            if bool(row["current_peers"]) != (name in matches):
                raise ValueError(f"Recheck the sculpted surface for {name}")
            if name not in matches:
                coverage[name]["manual_flag"] = "previous box match"
    # A corrected model must not clear a product's historical review or
    # promote its unchanged peer just because their layouts no longer match.
    with (OUT / "earlier-layouts.csv").open() as stream:
        recorded = set()
        for row in csv.DictReader(stream):
            name, peer = row["id"], row["earlier_peer"]
            if name in recorded or peer not in coverage or name == peer or not row["manual_flag"]:
                raise ValueError(f"Recheck the earlier layout of {name}")
            recorded.add(name)
            if name not in matches:
                coverage[name]["manual_flag"] = row["manual_flag"]
    # The older review records preserve their classifications and reasons.
    # Hash the actual downloads after all subsequent replacements.
    for name, data in released_previews(coverage):
        coverage[name]["preview_sha256"] = sha256(data).hexdigest()
    designs = {t.default_id: t for t in ra.designs()}
    if (
        len(defaults) != len(inventory)
        or defaults.keys() != quality.keys()
        or defaults.keys() != coverage.keys()
        or set(defaults.values()) != designs.keys()
        or any(coverage[k]["default_id"] != d or defaults[d] != d for k, d in defaults.items())
    ):
        raise ValueError("Catalog, quality and visual inventories disagree")
    grids = grid_positions()
    modular = {k for k, t in designs.items() if t.components and t.components[-1] not in STANDALONE}
    batches = {k: v["added_batch"] for k, v in quality.items() if v["added_batch"] in GRIDS}
    if (
        {k: v[0] for k, v in grids.items()} != batches
        or modular & grids.keys()
        or any(k != d for k, d in defaults.items() if d in grids or d in modular)
    ):
        raise ValueError("Check generator membership and width presets")
    recipes = {k: "ikea/" + v.basis for k, v in ikea.MODELS.items()}
    recipes.update({k: "/".join((v.pack, v.form, v.variant)) for k, v in daily.MODELS.items()})
    counts = Counter(recipes.values())
    with (OUT / "capture-pairs.csv").open() as stream:
        scans = {row[col] for row in csv.DictReader(stream) for col in ("first", "second")}
    if (scans | recipes.keys()) - designs.keys():
        raise ValueError("Unrecognized recipe or scan")
    review = (
        (
            matches.keys()
            | scans
            | {k for k, v in recipes.items() if counts[v] > 1}
            | {defaults[k] for k, v in coverage.items() if v["manual_flag"]}
        )
        - modular
        - grids.keys()
    )
    groups = {"grid": grids, "modular": modular, "review": review}
    rows = []
    for item in inventory:
        name = item["id"]
        key = defaults[name]
        _, pack, row, col = grids.get(key, ("", "", "", ""))
        delta, first, second = matches.get(key, ("", "", ""))
        recipe = recipes.get(key, "")
        rows.append(
            {
                "id": name,
                "default_id": key,
                "family": item["family"],
                "definition": item["definition"],
                "batch": quality[name]["added_batch"],
                "status": next((g for g, keys in groups.items() if key in keys), "unflagged"),
                "pack": pack,
                "grid_row": row,
                "grid_column": col,
                "components": "|".join(designs[key].components),
                "closest_preset": first,
                "other_preset": second,
                "max_normalized_delta": delta,
                "recipe": recipe,
                "recipe_count": counts[recipe] if recipe else "",
                "scan_pair": int(key in scans),
                "manual_flag": coverage[name]["manual_flag"],
                "preview_sha256": coverage[name]["preview_sha256"],
            }
        )
    for group in groups:
        names = [r["id"] for r in rows if r["status"] == group]
        (OUT / f"{group}-ids.txt").write_text("".join(k + "\n" for k in sorted(names)))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    with ZipFile(OUT / "reuse.zip", "w") as archive:
        archive.writestr(ZipInfo("reuse.csv"), buf.getvalue(), compress_type=ZIP_DEFLATED)
    primary = [r for r in rows if r["id"] == r["default_id"]]
    print(len(rows), "presets,", len(primary), "entries")
    print(Counter(r["status"] for r in primary))
    print(
        "Layout matches outside both lists:",
        Counter(
            "exact" if r["max_normalized_delta"] == 0 else "near"
            for r in primary
            if r["other_preset"] and r["status"] == "review"
        ),
    )


if __name__ == "__main__":
    audit()
