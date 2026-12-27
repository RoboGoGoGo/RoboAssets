"""Check staged equipment before publishing the individually reviewed drawings."""

import base64
import csv
import io
import json
import zlib
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import trimesh

import roboassets as ra
from roboassets.equipment import DRAWINGS, assessment
from roboassets.inspection import clearance_findings, visible_layout

from .index import Screen, digest
from .stage import BUILD, ROOT

STUDIO = ROOT / "studio"
PUBLIC = STUDIO / "public/prototypes"


def verify(model, base):
    packet = (BUILD / (base + ".json")).read_bytes()
    data = json.loads(packet)
    native = base64.b64decode(data["native"])
    glb = zlib.decompress(base64.b64decode(data["file"]))
    if (
        data["name"] != model.name
        or ra.ggg.loads(native) != model
        or glb != (BUILD / (base + ".glb")).read_bytes()
        or clearance_findings(model)
    ):
        raise ValueError(f"Restage {base}")
    scene = trimesh.load(io.BytesIO(glb), file_type="glb", force="scene")
    nodes = set(scene.graph.nodes_geometry)
    if not {p.name for p in model.parts if p.visible} <= nodes:
        raise ValueError(f"{base} missing visible parts")
    for mesh in scene.geometry.values():
        if not np.isfinite(mesh.vertices).all() or not np.all(mesh.area_faces > 0):
            raise ValueError(f"Invalid triangles in {base}")
    for joint, meta in zip(model.joints, data["joints"], strict=True):
        if (
            joint.name != meta["name"]
            or joint.travel != meta["travel"]
            or set(meta["members"])
            != {p.name for p in model.parts if p.visible and p.link == joint.name}
        ):
            raise ValueError(f"Check {base} link membership")
    return packet, native, glb, sum(len(mesh.faces) for mesh in scene.geometry.values())


def publish():
    screen = Screen()
    outputs = {}
    records = []
    ledger = io.StringIO()
    writer = csv.writer(ledger, lineterminator="\n")
    writer.writerow(
        "id,source,status,finding,comparison,distinction,width_mm,depth_mm,height_mm,parts,joints,triangles,closest_layout,delta,glb_sha256,ggg_sha256,rest_sha256,working_sha256".split(
            ","
        )
    )
    archive = io.BytesIO()
    with ZipFile(archive, "w") as bundle:

        def add(name, content):
            bundle.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)

        add("LICENSE-CONTENT", (ROOT / "LICENSE-CONTENT").read_bytes())
        notes = [
            "RoboAssets • Kitchen equipment • RoboGoGoGo contributors • CC BY 4.0",
            "Counter-mounted mechanisms. Estimated dimensions and masses. Native GGG in metres Z up, GLB in metres Y up. Use Studio motion preview for joints. Fixed details are illustrative.",
        ]
        for drawing in DRAWINGS:
            base = drawing.__name__.split(".")[-1]
            model = drawing.build()
            review = drawing.review
            status, finding = assessment(model.name)
            packet, native, glb, faces = verify(model, base)
            rest, working = [(BUILD / f"{base}{i}.webp").read_bytes() for i in (0, 1)]
            if rest == working or not all(x[8:12] == b"WEBP" for x in (rest, working)):
                raise ValueError(f"Check both views of {base}")
            delta, peer = screen.inspect(
                model.name, digest(glb), digest(rest), visible_layout(model)
            )
            size = np.round(np.ptp(model.bounds, axis=0) * 1000, 3).tolist()
            outputs[PUBLIC / (model.name + ".json")] = packet
            outputs[PUBLIC / (model.name + ".webp")] = rest
            outputs[PUBLIC / (model.name + "-travel.webp")] = working
            writer.writerow(
                [
                    model.name,
                    base + ".py",
                    status,
                    finding,
                    review.comparison,
                    review.distinction,
                    *size,
                    len(model.parts),
                    " ".join(j.name for j in model.joints),
                    faces,
                    peer,
                    None if delta is None else round(delta, 5),
                    digest(glb),
                    digest(native),
                    digest(rest),
                    digest(working),
                ]
            )
            records.append(
                {
                    "name": model.name,
                    "title": review.title,
                    "equipment": {
                        "notes": review.notes,
                        "active": status == "active",
                        "finding": finding,
                    },
                    "size": size,
                    "materials": review.materials,
                    "interactions": sorted({a for p in model.sites for a in p.actions}),
                    "mechanisms": sorted({"hinge" if j.pivot else "slide" for j in model.joints}),
                    "controls": [j.name for j in model.joints],
                }
            )
            notes.append(f"{model.name} • {review.title} • {status}\n{review.notes}\n{finding}")
            for suffix, content in (
                (".glb", glb),
                (".ggg", native),
                (".webp", rest),
                ("-travel.webp", working),
            ):
                add(model.name + suffix, content)
        add("inventory.csv", ledger.getvalue())
        add("README.txt", "\n\n".join(notes) + "\n")
    outputs[PUBLIC / "kitchen.zip"] = archive.getvalue()
    outputs[STUDIO / "data/equipment.json"] = (
        json.dumps(records, indent=2, ensure_ascii=False) + "\n"
    ).encode()
    outputs[ROOT / "docs/reviews/equipment.csv"] = ledger.getvalue().encode()
    PUBLIC.mkdir(exist_ok=True)
    for path, data in outputs.items():
        path.write_bytes(data)
    print(
        f"Published {len(records)} drawings and {sum(len(r['controls']) for r in records)} controls"
    )


if __name__ == "__main__":
    publish()
