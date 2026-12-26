"""Check every active native model. Run from the repository root with RoboPhysics."""

import argparse
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import isfinite
from pathlib import Path

import numpy as np

import roboassets as ra


def check(entry):
    name = entry.name
    result = [
        name,
        ra.design_for(name).default_id,
        entry.family,
        entry.motion,
        entry.behavior or "",
        0,
    ]
    try:
        asset = ra.load(name)
        result[-1] = len(asset.joints)
        if not np.isfinite(asset.bounds).all() or not any(p.collision for p in asset.parts):
            raise ValueError("invalid bounds or absent collider")
        if entry.motion == "free":
            place = ra.Place("test", asset, (0, 0, 0.01), yaw=0.27)
            world = ra.make_world([place], iterations=8)
            key = world.key("test.body", "position")
            start = world.observe()[key].copy()
            end = world.step(steps=64)[key].copy()
            world.reset()
            if not np.array_equal(world.observe()[key], start):
                raise ValueError("body reset")
            if not np.allclose(end - start, [0, 0, -0.01], atol=0.0005):
                # A thin prop may slide during impact. Keep the initial drift
                # visible in the report and check that the contact stabilizes.
                if not np.isfinite(end).all() or abs(end[2] - start[2] + 0.01) > 0.0005:
                    raise ValueError(f"settling displacement {end - start}")
                world.step(steps=64)
                later = world.step(steps=64)[key].copy()
                if not np.allclose(later, end, atol=0.0005):
                    raise ValueError(f"continued drift {later - end}")
                return result + [
                    "drift",
                    f"lateral impact shift {np.linalg.norm((end - start)[:2]) * 1000:.3f} mm",
                ]
        elif entry.motion == "fixed":
            # A static scene requires a dynamic body. Drop the probe clear of the fixture.
            place = ra.Place("test", asset)
            probe = ra.Place("probe", ra.load("can"), (float(place.bounds[1, 0]) + 1, 0, 0.01))
            world = ra.make_world([place, probe])
            world.step(steps=1)
            world.reset()
        else:
            if not asset.joints:
                raise ValueError("no movable links")
            world = ra.make_world([ra.Place("test", asset)], dt=0.002)
            for joint in asset.joints:
                world.reset()
                q = world.key("test." + joint.name, "q")
                force = world.key("test." + joint.name, "effort")
                # A vertical slider must overcome the weight of its link.
                mass = sum(p.mass for p in asset.parts if p.link == joint.name)
                lift = 9.81 * mass if joint.pivot is None and joint.axis[2] > 0 else 0
                for effort, target in [(100 + lift, joint.travel), (-100, 0)]:
                    # Stop at the limit. A large keybed otherwise spends most
                    # of the check holding stationary keys at their end stops.
                    for steps in (2, 8, 40, 150, 300):
                        actual = world.step({force: effort}, steps=steps)[q]
                        if abs(actual - target) <= 1e-7:
                            break
                    if not isfinite(actual) or abs(actual - target) > 1e-7:
                        raise ValueError(f"{joint.name} at {actual:g}, expected {target:g}")
                world.step({force: 100 + lift}, steps=2)
                world.reset()
                if world.observe()[q] != 0:
                    raise ValueError(f"{joint.name} reset")
        return result + ["pass", ""]
    except Exception as exc:
        return result + ["fail", " ".join(f"{type(exc).__name__} {exc}".split())]


def report(native, studio, destination):
    """Join the independent screens by stable packet ID. Fail on omissions or duplicates."""
    with native.open() as stream:
        rows = list(csv.DictReader(stream))
    with studio.open() as stream:
        models = [json.loads(line) for line in stream]
    packets = {model["id"]: model for model in models}
    active = {e.name for e in ra.search(scope="active")}
    if (
        len(rows) != len(active)
        or len(models) != len(active)
        or set(packets) != active
        or {row["id"] for row in rows} != active
    ):
        raise ValueError("Both audits must contain each active preset exactly once")
    controls = {}
    for row in rows:
        packet = packets[row["id"]]
        if device := packet.pop("device", None):
            controls[row["id"]] = device
        row.update(packet)
    destination.mkdir(exist_ok=True, parents=True)
    with (destination / "functionality.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (destination / "device-controls.jsonl").open("w") as stream:
        for device in controls.values():
            print(json.dumps(device, ensure_ascii=False, separators=(",", ":")), file=stream)
    return int(any(row["native"] == "fail" for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", nargs=3, type=Path, metavar=("NATIVE", "STUDIO", "DIRECTORY"))
    args = parser.parse_args()
    if args.report:
        return report(*args.report)
    entries = ra.search(scope="active")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "design", "family", "motion", "behavior", "joints", "native", "error"])
    failures = 0
    with ProcessPoolExecutor(5) as pool:
        for row in pool.map(check, entries, chunksize=8):
            writer.writerow(row)
            failures += row[-2] == "fail"
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
