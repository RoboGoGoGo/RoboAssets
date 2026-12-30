"""Staging a whole fruit must use the same top plane as the rendered board."""

from dataclasses import replace

import numpy as np
import pytest

import roboassets as ra
from roboassets.collection.contact import contact_parts
from roboassets.prep_board import surface
from roboassets.surface_maps import surface_key


@pytest.mark.parametrize("level", ["L0", "L1"])
def test_flat_board(level):
    board = ra.load("cutting_board", fidelity=level)
    assert board.compound == (level == "L1")
    envelope, slab = board.parts
    assert not envelope.visible and envelope.collision
    assert slab.visible and not slab.collision and slab.bevel == 0.0016
    assert slab.size == envelope.size == (0.316, 0.204, 0.019)
    assert slab.center == envelope.center == (0, 0, 0.0095)
    assert envelope.mass == 0.59
    assert ra.ggg.loads(ra.ggg.dumps(board, inline=True)) == board
    assert surface_key(board, slab) == "cutting_board"
    assert surface_key(board, envelope) is None
    # An older saved assembly has an 18 mm board and separate raised strips.
    legacy = replace(slab, name="board", size=(0.316, 0.204, 0.018))
    assert surface_key(board, legacy) is None
    assert contact_parts(board.name, legacy) == (legacy,)


def test_maple_wrap_and_custom_finish():
    board = ra.item("cutting_board")
    assert board == ra.load("cutting_board")
    p, f, normals, uv, (color, _, _) = surface(board.parts[1])
    p = p + board.parts[1].center
    np.testing.assert_allclose([p.min(axis=0), p.max(axis=0)], board.bounds, atol=1e-8)
    np.testing.assert_allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-6)
    assert 0 < uv.min() < uv.max() < 1
    assert len(uv) == len(p) == f.size
    # Face and end grain must both be visible, with no uninitialised black pixels.
    average = normals[f].sum(axis=1)
    axis = abs(average).argmax(axis=1)
    maps = 2 * axis + (average[np.arange(len(axis)), axis] > 0)
    assert set(maps) == set(range(6))
    assert color.min() > 0 and color.dtype == np.uint8
    for face in range(6):
        coords = uv[f[maps == face]].reshape(-1, 2)
        x, y = (coords * color.shape[1::-1]).astype(int).T
        assert color[-1 - y, x, 1].std() > 2
    custom = ra.item("cutting_board", finish=ra.Finish((104, 146, 153)))
    assert surface_key(custom, custom.parts[1]) is None
    assert custom.parts[1].finish.rgb == (104, 146, 153)


def test_tomato_rests_on_top():
    pytest.importorskip("robophysics")
    from roboassets.solids import body_frame

    table = ra.Asset(
        "table", [ra.Part("top", (0, 0, -0.01), (1, 1, 0.02), ra.Finish((98, 90, 81)))]
    )
    board = ra.load("cutting_board", fidelity="L1")
    transform, shape = body_frame(board)
    assert len(shape.parts) == 3 and np.all(shape.inertia > 0)
    assert transform[2, 3] == pytest.approx(0.0095)
    food = ra.specimen_info("vine").build()
    pose, _ = body_frame(food)
    world = ra.make_world(
        [
            ra.Place("table", table),
            ra.Place("board", board),
            ra.Place("tomato", food, (0.068, 0.017, 0.019)),
        ],
        dt=0.002,
    )
    sample = world.step(steps=150)
    assert sample[world.key("board.body", "position")] == pytest.approx(transform[:3, 3], abs=1e-4)
    assert sample[world.key("tomato.body", "position")] == pytest.approx(
        pose[:3, 3] + [0.068, 0.017, 0.019], abs=1e-4
    )
