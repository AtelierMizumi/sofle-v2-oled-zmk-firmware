"""Checks on the sakura wallpaper's Marisa sprite.

    cd tools/oled-art && uv run --no-project --with pillow --with numpy --with pytest pytest -q
"""
import numpy as np

from scenes import sakura
from scenes.common import FRAMES, GROUND_Y, wind
from scenes.marisa import SPRITE, X, Y, layer, mask


def test_sprite_is_well_formed():
    assert len({len(r) for r in SPRITE}) == 1
    assert set("".join(SPRITE)) <= set("#o.")


def test_she_fits_between_edge_and_trunk_above_ground_in_every_frame():
    for f in range(FRAMES):
        ys, xs = np.nonzero(mask(f))
        assert xs.min() >= 0 and xs.max() <= 27, f
        assert ys.max() < GROUND_Y, f


def test_hat_skirt_and_broom_hold_still():
    """Only her hair answers the wind: hat, skirt and broom never move."""
    still = np.zeros_like(mask(0))
    still[Y:Y + 15] = True                         # hat
    still[Y + 30:Y + len(SPRITE), X + 5:] = True   # skirt hem and broom, right of the braid
    first = layer(0)[still]
    for f in range(1, FRAMES):
        assert np.array_equal(layer(f)[still], first), f


def _hair_x(f):
    lit = layer(f)[Y + 23:Y + 27] == 1             # the hair tips
    return np.nonzero(lit)[1].mean()


def test_hair_follows_the_wind():
    left = min(range(FRAMES), key=wind)            # strongest gust to the left
    right = max(range(FRAMES), key=wind)           # and to the right
    assert _hair_x(right + 2) > _hair_x(left + 2) + 1.0


def test_no_loose_crumbs():
    """Swaying hair may part from the skirt by a dark line, but nothing small floats free."""
    from scenes.common import _groups
    for f in range(FRAMES):
        sizes = [len(g) for g in _groups(layer(f) == 1)]
        assert min(sizes) >= 20, (f, sizes)


def test_scene_draws_her_exactly_and_petals_never_cross_her():
    for f in range(FRAMES):
        m = mask(f)
        assert np.array_equal(sakura.render(f)[m], (layer(f) == 1)[m]), f


def test_scene_still_moves():
    assert any(not np.array_equal(sakura.render(0), sakura.render(f)) for f in range(1, FRAMES))
