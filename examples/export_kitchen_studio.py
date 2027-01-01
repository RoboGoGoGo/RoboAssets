"""Build the Studio kitchen configurator from the same unpainted Python layouts."""

import json
from dataclasses import asdict
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from roboassets.cooking import BURNERS, LIDS, PAN_OFFSETS, gas_range
from roboassets.exchange import _glb
from roboassets.kitchen_design import (
    _ROLES,
    DENSITIES,
    FINISHES,
    HOUSEHOLDS,
    ORDER,
    ORIGINAL,
    ROOM_ROBOTS,
    SIZES,
    STOCK,
    VARIATIONS,
    _arrange,
    _layout,
    contents,
    mug_route,
    park_robot,
    plan_seed,
    slots,
)
from roboassets.kitchen_stock import supports

TARGET = Path(__file__).resolve().parents[1] / "studio/public/kitchens.zip"


def _published():
    """Index large GLBs from the dedicated model packs, without unpacking scenes."""
    docs = TARGET.parents[2] / "docs"
    tag = version("roboassets")
    sources = {}
    for family in ("objects200", "studio200", "retail", "visuals", "ikea[0-9][0-9]"):
        for path in sorted(docs.glob(f"{family}-{tag}.zip")):
            with ZipFile(path) as archive:
                for entry in archive.infolist():
                    if entry.filename.endswith(".glb") and entry.compress_size >= 100_000:
                        sources[Path(entry.filename).stem] = path, entry.filename
    return sources


def _released(sources, name):
    path, member = sources[name]
    with ZipFile(path) as archive:
        return archive.read(member)


def model_files(archive):
    """Read the exact kitchen surfaces offline, including links to local model packs."""
    sources = _published()
    for key, record in json.loads(archive.read("index.json"))["models"].items():
        name = record["name"]
        if "sha256" in record:
            data = _released(sources, name)
            if sha256(data).hexdigest() != record["sha256"]:
                raise ValueError(f"Kitchen and catalog meshes differ for {name}")
        elif "catalog" in record:
            continue  # Optional scans have a separate import and attribution audit.
        else:
            data = archive.read(key + ".glb")
        yield name, data


def export(path, generate, surfaces, count, original, households):
    """Share a mesh once across all plans and household choices."""
    # A live Studio should always be able to read a complete archive, even
    # if export is interrupted while writing the shared library.
    path = Path(path)
    with TemporaryDirectory(dir=path.parent) as staging:
        candidate = Path(staging) / path.name
        gallery = _export(candidate, generate, surfaces, count, original, households)
        candidate.replace(path)
    return gallery


def _export(path, generate, surfaces, count, original, households):
    assets = {}
    models = {}
    sources = _published() if generate is kitchens else {}
    tag = version("roboassets")
    with ZipFile(path, "w") as archive:

        def write(key, data):
            archive.writestr(ZipInfo(key), data, compress_type=ZIP_DEFLATED)

        root = TARGET.parents[2]
        for name in ("LICENSE", "LICENSE-CONTENT"):
            write(name, (root / name).read_bytes())
        write("panda.NOTICE.txt", (root / "src/roboassets/data/panda.NOTICE.txt").read_bytes())

        def row(p):
            source = p.asset
            if source not in assets:
                a = gas_range(source) if generate is kitchens and source.name == "oven" else source
                key = str(len(assets))
                assets[source] = key
                # Share a mesh only on a byte match. A kitchen fixture can have
                # the same name as a catalog model but different local geometry.
                source_ref = {}
                if a.name.startswith("scan_"):
                    source_ref = {"catalog": tag}
                else:
                    data = _glb(a)
                    if a.movable and a.name in sources and data == _released(sources, a.name):
                        source_ref = {"catalog": tag, "sha256": sha256(data).hexdigest()}
                    else:
                        write(key + ".glb", data)
                models[key] = {
                    "name": a.name,
                    **source_ref,
                    "slots": {b.name: _ROLES[b.finish] for b in a.parts if b.finish in _ROLES},
                    "controls": [
                        {
                            "name": j.name,
                            "axis": j.axis,
                            "pivot": j.pivot,
                            "travel": j.travel,
                            "nodes": [b.name for b in a.parts if b.visible and b.link == j.name],
                        }
                        for j in a.joints
                        if a.name not in ROOM_ROBOTS
                    ],
                }
                if generate is kitchens and a.name in PAN_OFFSETS:
                    models[key]["burner_x_m"] = PAN_OFFSETS[a.name]
                controls = models[key]["controls"]
                for control in controls:
                    control["nodes"].extend(
                        "print." + m.name for m in a.markings if m.part in control["nodes"]
                    )
                if generate is kitchens and a.name == "oven":
                    parts = {part.name: part for part in a.parts}
                    for control in controls:
                        name = control["name"]
                        if name in BURNERS:
                            cap = parts["cap_" + name]
                            control["burner"] = {"center": cap.center, "radius": cap.size[0]}
                if generate is kitchens and a.name == "pbr_hemlagad_saucepan":
                    controls.append(
                        {
                            "name": "lift_lid",
                            "axis": (0, 0, 1),
                            "pivot": None,
                            "travel": 0.16,
                            "nodes": LIDS[a.name].nodes,
                        }
                    )
            return {"name": p.name, "model": assets[source], "center": p.center, "yaw": p.yaw}

        plans, gallery = generate(row)
        manifest = {
            "count": count,
            "densities": DENSITIES,
            "households": households,
            "original": original,
            "models": models,
            "plans": plans,
            "finishes": {
                k: {n: asdict(f) for n, f in group.items()} for k, group in surfaces.items()
            },
        }
        write("index.json", json.dumps(manifest, separators=(",", ":")))

    return gallery


def build(path):
    return export(path, kitchens, FINISHES, VARIATIONS, ORIGINAL, HOUSEHOLDS)


def kitchens(row):
    plans = []
    gallery = []
    for number, (template, index) in enumerate(ORDER):
        size = SIZES[index]
        seed = plan_seed(number)
        _, aisle, park = _layout(template, index)
        base = contents(template, index, 0, "everyday")
        positions = slots(template, index)
        surfaces = supports(positions)
        choices = {s.choices[0].name: s for s in positions}
        full = _arrange(contents(template, index, 0, "cluttered"), "everyday", 0)
        inventory = []
        for item in full:
            slot = choices.get(item.name)
            record = {"base": row(item)}
            if slot:
                if len(slot.choices) > 1:
                    record.update(offset=slot.offset, options=[row(v) for v in slot.choices])
                if slot.household_count:
                    record["householdCount"] = slot.household_count
                if slot.saved_only:
                    record["savedOnly"] = [row(v) for v in slot.saved_only]
                if slot.minimum:
                    record["minimum"] = slot.minimum
                if slot.carrier:
                    record["carrier"] = slot.carrier
                if item.name in surfaces:
                    record["support"] = surfaces[item.name]
            inventory.append(record)
        places = _arrange(base, "everyday", 0)
        shell = next(p.asset for p in places if p.name == "kitchen_shell")
        floor = next(b for b in shell.parts if b.name == "subfloor")
        gallery.append(
            {
                "template": template,
                "seed": seed,
                "size": size,
                "width": round(floor.size[0] * 1000),
                "depth": round(floor.size[1] * 1000),
                "objects": " ".join(sorted({p.asset.name for p in places})),
            }
        )
        rows = [row(p) for p in places]
        stocks = {}
        wash = {}
        for stock in STOCK:
            stocked = _arrange(base, stock, 0)
            wash[stock] = [row(p) for p in stocked if p.name.startswith("wash_")]
            stocks[stock] = {
                p.name: row(p)["model"] for p in stocked if p.name.startswith("coffee_supply_")
            }
        positions = []
        for placement in range(25):
            positions.append(
                {
                    p.name: p.center
                    for p in _arrange(base, "everyday", placement)
                    if p.asset.name in ("cortado_mug", "tomato", "lemon")
                }
            )
        plans.append(
            {
                "template": template,
                "size": size,
                "aisle": aisle,
                "rows": rows,
                "inventory": inventory,
                "wash": wash,
                "robots": {id: row(park_robot(id, park)) for id in ROOM_ROBOTS},
                "route": mug_route((*places, park_robot("mobile_panda", park))),
                "stocks": stocks,
                "positions": positions,
                "seed": seed,
            }
        )
    return plans, gallery


if __name__ == "__main__":
    # The environment gallery can be searched before downloading the 3D bundle.
    index = TARGET.parents[1] / "data/kitchen-plans.json"
    index.write_text(json.dumps(build(TARGET), indent=2) + "\n")
