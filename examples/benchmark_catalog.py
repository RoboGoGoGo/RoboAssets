"""Render each catalog preset with a fixed camera policy and test for regressions."""

import argparse
import csv
from pathlib import Path
from time import perf_counter

import numpy as np

import roboassets as ra


def render(renderer, asset, repeats):
    import robographics as rg

    center = asset.bounds.mean(axis=0)
    scale = np.ptp(asset.bounds, axis=0).max()
    eye = center + scale * np.array([2.0, -4.6, 2.8])
    camera = rg.Camera(
        tuple(eye), tuple(center), near=scale, far=scale * 12, ortho_height=scale * 1.86
    )
    view = ra.Visuals(
        [ra.Place("sample", asset)],
        light=rg.Light((-0.42, -0.6, 1), tuple(center), scale * 1.4, 3.6),
    )
    frame = renderer.render(view.scene, camera)
    mask = frame.instance > 0
    if not mask.any() or mask[[0, -1]].any() or mask[:, [0, -1]].any():
        raise ValueError(f"Missing or clipped geometry in {asset.name}")
    times = []
    for _ in range(repeats):
        start = perf_counter()
        renderer.render(view.scene, camera)
        times.append((perf_counter() - start) * 1000)
    return int(mask.sum()), float(np.median(times))


def compare(results, baseline, limit):
    if results.keys() != baseline.keys():
        raise ValueError("Compare the same set of presets")
    for percentile in (50, 90):
        current, previous = (
            np.percentile(list(data.values()), percentile) for data in (results, baseline)
        )
        print(f"p{percentile} {previous:.3f} -> {current:.3f} ms")
        if current > previous * (1 + limit):
            raise ValueError(
                f"Render time exceeds baseline by more than {limit:.1%} at p{percentile}"
            )


def main():
    import robographics as rg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--limit", type=float, default=0.05)
    args = parser.parse_args()
    if args.repeats < 1 or not 0 <= args.limit < 1:
        parser.error("Use positive repeats and a fractional regression limit")
    if args.baseline and args.baseline.resolve() == args.output.resolve():
        parser.error("Keep the baseline separate from the output")
    renderer = rg.Renderer(320, 240, shadow_size=512)
    results = {}
    with args.output.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("id", "family", "pixels", "median_ms"))
        for entry in ra.search():
            pixels, ms = render(renderer, ra.load(entry.name), args.repeats)
            results[entry.name] = ms
            writer.writerow((entry.name, entry.family, pixels, round(ms, 6)))
            if len(results) % 500 == 0:
                print(len(results), flush=True)
                stream.flush()
    print(len(results), "models, p50/p90 ms", np.percentile(list(results.values()), [50, 90]))
    if args.baseline:
        with args.baseline.open() as f:
            compare(
                results, {r["id"]: float(r["median_ms"]) for r in csv.DictReader(f)}, args.limit
            )


if __name__ == "__main__":
    main()
