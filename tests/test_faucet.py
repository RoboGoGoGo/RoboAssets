import numpy as np
import pytest

import roboassets as ra

pytest.importorskip("robophysics")


def test_idle_stream_shutoff_and_reset():
    tap = ra.FaucetScene()
    assert tap.step(steps=2)["delivered"] == 0
    assert tap.liquid.water is None
    first = tap.step(4, steps=60)
    assert first["outside"] > 0
    flowing = tap.step(steps=95)
    assert flowing["vessels"]["cup"] > 0
    assert flowing["outside"] > 0
    tap.step(-4, steps=65)
    last = tap.step(steps=65)
    assert tap.flow == pytest.approx(0, abs=1e-12)
    assert last["vessels"]["cup"] > 0.95 * last["delivered"]
    assert tap.delivered == pytest.approx(0.015 - tap.faucet.state(tap.world)["supply.volume"])
    for data in (first, flowing, last):
        assert 0 <= data["pending"] < tap.volume
        assert sum(data["vessels"].values()) + data["outside"] + data["pending"] == pytest.approx(
            data["delivered"]
        )
    tap.reset()
    assert tap.volumes()["delivered"] == 0 and not tap.emitted


def test_stream_can_miss():
    tap = ra.FaucetScene([ra.Place("target", ra.load("cup", fidelity="L3"), (0.073, -0.176, 0))])
    result = tap.step(4, steps=85)
    assert result["vessels"]["target"] == 0
    assert result["outside"] > 0
    assert np.isfinite(tap.liquid.water.v).all()


def test_faucet_view_and_input():
    pytest.importorskip("robographics")
    with pytest.raises(ValueError):
        ra.FaucetScene(cells=(12, 12, 14))
    with pytest.raises(ValueError):
        ra.FaucetScene(speed=0)
    tap = ra.FaucetScene()
    view = tap.visuals()
    before = view.scene.part_count
    tap.step(3, steps=20)
    view.update()
    assert len(view.markers) == tap.emitted > 0
    assert view.scene.part_count == before + tap.emitted
    tap.reset()
    view.update()
    assert all(m[2, 3] < 0 for m in view.markers)


def test_manual_inlet():
    scene = ra.LiquidScene([ra.Place("cup", ra.load("cup", fidelity="L3"))])
    scene.emit([[0, 0, 0.08]])
    scene.emit([[0, 0, 0.15]], (0, 0, -0.5))
    assert scene.water.v[1, 2] == -0.5
    with pytest.raises(ValueError):
        scene.emit([[1, 0, 0]])
    assert scene.volumes()[0]["cup"] == pytest.approx(scene.water.volume)
    assert scene.volumes()[1] == pytest.approx(scene.water.volume)
