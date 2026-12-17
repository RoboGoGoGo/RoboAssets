"""Compare actual contact workloads and a batch of independent refrigerators."""

import argparse
from time import perf_counter

import numpy as np
from robophysics.world_batch import WorldBatch

import roboassets as ra


def measure(label, world, steps, size=1, sync=lambda: None):
    world.step(steps=10)
    sync()
    start = perf_counter()
    world.step(steps=steps)
    sync()
    elapsed = perf_counter() - start
    print(f"{label}: {steps * size / elapsed:,.0f} world steps/s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cuda", action="store_true")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--size", type=int, default=1024)
    args = parser.parse_args()
    for level in ("L0", "L1"):
        cup = ra.Place("v", ra.load("cup", fidelity=level))
        ball = ra.Place("ball", ra.load("table_tennis_ball"), (0, 0, 0.17))
        world = ra.make_world([cup, ball], dt=0.0025)
        world.step(steps=110)
        measure("resting ball and cup " + level, world, args.steps)

    fridge = ra.Place("f", ra.load("refrigerator", fidelity="L2"))
    world = ra.make_world([fridge])
    batch = WorldBatch(world, args.size)
    measure("fridge CPU scalar", world, args.steps)
    measure(f"fridge CPU x {args.size}", batch, args.steps, args.size)
    if args.cuda:
        import torch

        print(torch.cuda.get_device_name())
        gpu = WorldBatch(ra.make_world([fridge]), args.size, device="cuda")
        measure(f"fridge CUDA x {args.size}", gpu, args.steps, args.size, torch.cuda.synchronize)
        for key, value in gpu.observe().items():
            np.testing.assert_allclose(
                value.cpu().numpy(), batch.observe()[key], atol=1e-8, rtol=1e-8
            )


if __name__ == "__main__":
    main()
