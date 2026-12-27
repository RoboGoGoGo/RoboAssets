from dataclasses import replace

import numpy as np
import pytest

from examples.quince import build
from roboassets.inspection import clearance_findings, layout, visible_layout
from tools.equipment.index import Screen


def test_unit_layout_ignores_scale_finish_and_order():
    asset = build()
    boxes = [(p.center, p.half) for p in asset.parts if p.visible]
    scaled = np.asarray(boxes[::-1]) * [2, 3, 4]
    scaled[:, 0] += 17
    np.testing.assert_allclose(layout(scaled), visible_layout(asset), atol=1e-12)
    with pytest.raises(ValueError):
        layout([])


def test_independent_fixture_sweep_finds_obstruction_between_endpoints():
    asset = build()
    assert not clearance_findings(asset)
    stop = next(p for p in asset.parts if p.name == "foot_0_0")
    block = replace(stop, name="block", center=(0.061, -0.044, 0.156))
    assert ("grip", "block") in clearance_findings(replace(asset, parts=(*asset.parts, block)))
    with pytest.raises(ValueError):
        clearance_findings(asset, 1)


def test_peer_duplicate_screen(tmp_path, monkeypatch):
    from tools.equipment import index

    monkeypatch.setattr(index, "CATALOG", tmp_path)
    (tmp_path / "index.gz").write_bytes(b"test")
    path = tmp_path / "db.npz"
    np.savez(path, index=index.digest(b"test"), names=[], glb=[], previews=[], parts=[], layouts=[])
    screen = Screen(path)
    a = visible_layout(build())
    screen.inspect("a", "mesh", "photo", a)
    for name, mesh, photo, reason in [
        ("a", "m", "i", "id"),
        ("b", "mesh", "i", "mesh"),
        ("b", "m", "photo", "preview"),
        ("b", "m", "i", "layout"),
    ]:
        with pytest.raises(ValueError, match=reason):
            screen.inspect(name, mesh, photo, a + 0.01)
    assert screen.inspect("c", "m", "i", a + 0.05)[1] == "a"
    (tmp_path / "index.gz").write_bytes(b"new")
    with pytest.raises(ValueError, match="Rebuild"):
        Screen(path)
