"""Inspect selected source models with Studio's renderer, without rebuilding packs."""

import argparse
import json
import math
import subprocess
from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path

import numpy as np
from PIL import Image

import roboassets as ra
from roboassets.exchange import _glb
from roboassets.kitchen_design import ORDER, slots

if __package__:
    from .audit_geometry_archive import check_mesh
    from .export_browser import ROOT, joint
else:
    from audit_geometry_archive import check_mesh
    from export_browser import ROOT, joint

VIEWS = ("overview", "front", "side", "top", "underside", "rear")


def _bounds(place, inverse):
    """Conservative envelope in the drawer unit's coordinates."""
    matrix = inverse @ place.root
    lo, hi = place.asset.bounds
    center = matrix[:3, :3] @ ((lo + hi) / 2) + matrix[:3, 3]
    half = abs(matrix[:3, :3]) @ ((hi - lo) / 2)
    return center - half, center + half


def _gap(a, b):
    return float(np.maximum(a[0] - b[1], b[0] - a[1]).max())


def drawer_check(place, owner, link, neighbors):
    """Check a translating drawer against its unit and every co-moving option."""
    j = next(j for j in owner.asset.joints if j.name == link)
    if j.pivot is not None:
        raise ValueError(f"{link} is not a slide")
    inverse = np.linalg.inv(owner.root)
    base = _bounds(place, inverse)
    delta = np.asarray(j.axis) * j.travel
    swept = (base[0] + np.minimum(0, delta), base[1] + np.maximum(0, delta))
    floor = link + "_bottom"
    support = next(p for p in owner.asset.parts if p.name == floor)
    error = abs(float(base[0][2] - support.center[2] - support.half[2]))
    gaps = []
    for part in owner.asset.parts:
        if part is support:
            continue
        block = np.subtract(part.center, part.half), np.add(part.center, part.half)
        gaps.append((_gap(base if part.link == link else swept, block), part.name))
    for other in neighbors:
        gaps.append((_gap(base, _bounds(other, inverse)), other.asset.name))
    gap, closest = min(gaps)
    return {
        "gap_mm": round(gap * 1000, 4),
        "support_error_mm": round(error * 1000, 4),
        "closest": closest,
    }


def kitchen_checks(names, plans=ORDER):
    """Screen existing inventory placements. Never propose additional swaps."""
    report = {key: {"placements": 0, "drawer_checks": 0, "flagged": 0} for key in names}
    for plan in plans:
        inventory = slots(*plan)
        installed = {s.choices[0].name: s.choices[0] for s in inventory}
        drawers = defaultdict(list)
        targets = []
        for slot in inventory:
            for p in slot.choices + slot.saved_only:
                if slot.carrier:
                    drawers[slot.carrier].append((slot, p))
                if p.asset.name in report:
                    targets.append((slot, p))
        for slot, p in targets:
            result = report[p.asset.name]
            result["placements"] += 1
            if not slot.carrier:
                continue
            owner, link = slot.carrier
            if not link.startswith("drawer_"):
                continue
            neighbors = (q for other, q in drawers[slot.carrier] if other is not slot)
            check = drawer_check(p, installed[owner], link, neighbors)
            result["drawer_checks"] += 1
            result["flagged"] += int(check["gap_mm"] < 0 or check["support_error_mm"] > 0.01)
            if "closest" not in result or check["gap_mm"] < result["closest"]["gap_mm"]:
                result["closest"] = dict(check, plan=plan, slot=p.name)
            result["max_support_error_mm"] = max(
                result.get("max_support_error_mm", 0), check["support_error_mm"]
            )
    return report


def _posed_joints(model, fractions):
    known = {j.name for j in model.joints}
    if unknown := fractions.keys() - known:
        raise ValueError(f"{model.name} has no {sorted(unknown)}. Joints available {sorted(known)}")
    result = []
    for j in model.joints:
        if j.name not in fractions:
            continue
        row = joint(model, j)
        row["fraction"] = fractions[j.name]
        row["members"].extend("print." + m.name for m in model.markings if m.part in row["members"])
        result.append(row)
    return result


def build_model(entry, output, fidelity=None, fractions=None):
    name = entry.name
    model = ra.load(name, fidelity=fidelity) if fidelity else ra.simulation_asset(name)
    joints = _posed_joints(model, fractions or {})
    data = _glb(model)
    native = ra.ggg.dumps(model, inline=True)
    if ra.ggg.loads(native) != model:
        raise ValueError(f"{name} failed its native round trip")
    check = check_mesh(data, model)
    (output / f"{name}.glb").write_bytes(data)
    (output / f"{name}.ggg").write_bytes(native)
    return {
        "name": name,
        "family": entry.family,
        "type": entry.object_type,
        "fidelity": model.fidelity,
        "size_mm": ((model.bounds[1] - model.bounds[0]) * 1000).round(3).tolist(),
        "available_joints": {j.name: j.travel for j in model.joints},
        "joints": joints,
        **check,
        "glb_sha256": sha256(data).hexdigest(),
        "ggg_sha256": sha256(native).hexdigest(),
    }


def gallery(rows, output):
    cards = []
    for row in rows:
        name = escape(row["name"])
        images = []
        row["previews"] = {}
        for view in row["views"]:
            stem = name if view == "overview" else name + "-" + view
            path = output / f"{stem}.webp"
            with Image.open(path) as image:
                low, high = image.convert("L").getextrema()
                if image.size != (480, 360) or low == high:
                    raise ValueError(f"Blank or unexpected preview {path}")
            row["previews"][view] = sha256(path.read_bytes()).hexdigest()
            images.append(
                f'<figure><img src="{path.name}" alt="{name}, {view}"><figcaption>{view.title()}</figcaption></figure>'
            )
        size = " × ".join(str(x) for x in row["size_mm"])
        poses = ", ".join(f"{j['name']} {j['fraction']:.0%}" for j in row["joints"])
        slot_info = ""
        if k := row.get("kitchens"):
            slot_info = f"<p>{k['placements']} inventory placements · {k['drawer_checks']} drawer checks · {k['flagged']} flagged"
            if closest := k.get("closest"):
                slot_info += (
                    f" · Minimum gap {closest['gap_mm']} mm near {escape(closest['closest'])}"
                )
            slot_info += "</p>"
        cards.append(
            f"<section><h2>{name}</h2><p>{row['fidelity']} · {size} mm · {row['triangles']:,} triangles "
            f'· <a href="{name}.glb">GLB</a> · <a href="{name}.ggg">GGG</a></p>'
            f"<p>{escape(poses)}</p>{slot_info}<div>{''.join(images)}</div></section>"
        )
    page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Model inspection</title>
<style>body{max-width:1480px;margin:3% auto;padding:0 2%;font:16px/1.4 system-ui;color:#223344}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,355px),1fr));gap:1rem}
figure{margin:0}img{display:block;width:100%;border-radius:8px}a{color:#065a65}
section{border-top:1px solid #cedde2;margin:2em 0}h2{overflow-wrap:anywhere}</style>
<h1>Model inspection</h1><p>Files and measurements use the rest pose. Joint percentages apply to the images.
Drawer checks use the kitchen's installed geometry and bounding boxes. See the
<a href="report.json">measurements and file hashes</a>.</p>"""
    (output / "index.html").write_text(page + "".join(cards) + "</html>", encoding="utf-8")
    (output / "report.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+", help="Native model IDs to rebuild")
    parser.add_argument("--output", type=Path, default=ROOT / "build/inspection")
    parser.add_argument("--views", choices=VIEWS, nargs="+", default=VIEWS)
    parser.add_argument(
        "--fidelity", choices=("L0", "L1", "L2"), help="Default uses simulation_asset"
    )
    parser.add_argument("--pose", action="append", default=[], metavar="JOINT=FRACTION")
    parser.add_argument(
        "--kitchens", action="store_true", help="Count placements and screen drawer travel"
    )
    args = parser.parse_args()
    entries = {e.name: e for e in ra.search()}
    if unknown := set(args.ids) - entries.keys():
        parser.error(f"Unknown native model IDs {sorted(unknown)}")
    fractions = {}
    for text in args.pose:
        key, _, value = text.partition("=")
        try:
            amount = float(value)
        except ValueError:
            parser.error("Expected --pose JOINT=FRACTION")
        if not math.isfinite(amount) or not 0 <= amount <= 1 or not key or key in fractions:
            parser.error("Supply each joint once with a fraction from 0 to 1")
        fractions[key] = amount
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    names = list(dict.fromkeys(args.ids))
    rows = []
    for name in names:
        row = build_model(entries[name], output, args.fidelity, fractions)
        row["views"] = list(dict.fromkeys(args.views))
        rows.append(row)
    subprocess.run(
        ["node", "scripts/inspect-models.mjs", str(output)],
        cwd=ROOT / "studio",
        input=json.dumps(rows),
        check=True,
        text=True,
    )
    if args.kitchens:
        checks = kitchen_checks(names)
        for row in rows:
            row["kitchens"] = checks[row["name"]]
    gallery(rows, output)
    print((output / "index.html").as_uri())
    if any(row.get("kitchens", {}).get("flagged", 0) for row in rows):
        raise SystemExit("Inspect flagged drawer clearances in report.json")


if __name__ == "__main__":
    main()
