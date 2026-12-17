"""Render the appliances and instruments after operating their physical controls."""

import robographics as rg
from catalog import DOCS, render, sheet

import roboassets as ra


def main():
    renderer = rg.Renderer(480, 400, shadow_size=1024)
    floor = rg.box((50, 50, 0.01))
    tiles = []
    for entry in ra.search(behavior="powered"):
        device = ra.Device(entry.name)
        if entry.name == "morse_key":
            device.step({"control": 5}, steps=25)
        else:
            device.switch()
            if any(j.name in ("valve", "dial") for j in device.place.asset.joints):
                device.turn(3.0, steps=175)
            device.step(steps=100)
        assert device.running
        tiles.append((entry.name, render(renderer, floor, device.place.asset, device=device)))
    sheet(tiles, columns=4).save(DOCS / "powered.jpg", quality=94)


if __name__ == "__main__":
    main()
