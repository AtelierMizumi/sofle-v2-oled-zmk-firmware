"""Checks on the girl the snow scene draws with scenes.common.draw_figure.

    cd tools/oled-art && uv run --no-project --with pillow --with numpy --with pytest pytest -q
"""
import numpy as np
import pytest

from scenes.common import FRAMES, GROUND_Y, W, draw_figure


def figure(f, **kw):
    img = np.zeros((128, W), np.uint8)
    draw_figure(img, f, **kw)
    return img == 1


def components(mask):
    """Number of 8-connected groups of lit pixels."""
    seen = np.zeros_like(mask)
    count = 0
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        count += 1
        stack = [(y, x)]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
    return count


@pytest.mark.parametrize("winter", [True])
def test_figure_is_one_piece_in_every_frame(winter):
    """Arms, hair strands and the hand stay attached: nothing floats next to her."""
    bad = [f for f in range(FRAMES) if components(figure(f, winter=winter)) != 1]
    assert bad == []


@pytest.mark.parametrize("winter", [True])
def test_figure_stays_clear_of_trunk_and_gauge(winter):
    for f in range(FRAMES):
        ys, xs = np.nonzero(figure(f, winter=winter))
        assert xs.min() >= 1 and xs.max() <= 27, f
        assert ys.max() <= GROUND_Y, f

