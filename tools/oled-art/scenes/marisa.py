"""Marisa sitting side-saddle on her broom, back to the viewer, watching the petals.

Hand-drawn in the Undertale manner: big readable shapes, little detail. What
says "Marisa" at this size: the big hat with its bow, a wide mass of blonde hair
ending in locks, the braid on her left, the apron bow, a long broom with a tied
bristle bundle. Light things are solid; her black dress is a lit edge around a
dark fill. She holds still; only her hair and braid answer the wind.
'#' lit, 'o' forced dark, '.' transparent.
"""
import numpy as np
from .common import H, W, calm, stamp, wind

SPRITE = [
    "..................##.......",
    ".................###.......",
    "................####.......",
    "...............#####.......",
    "..............######.......",
    ".............#######.......",
    "............########.......",
    "...........#########.##....",
    "..........#########.####...",
    ".........#######o###o###.##",
    "........ooooooooo#######o##",
    "........##########ooo######",
    "...#################o###o##",
    ".######################..##",
    "..#####################....",
    ".....#################.....",
    "....###################....",
    "....###################....",
    "..o##o##################...",
    "..o#oo##################...",
    "..o##o##################...",
    "..oo#o##################...",
    "..o##o##################...",
    "..o#oo#o#####o####o#####...",
    "..o##oo..###o.###o..####...",
    "..oo#oo...##o..##o...##....",
    "..o##oo....#o...#o....#....",
    "...#.#ooooo##o##oooooo#....",
    "...###ooooo#####ooooooo#...",
    "#.####ooooo##o##oooooooo#..",
    "###oooooooo#o.o#oooooooo#..",
    "####ooooooooooooooooooo#...",
    "####o######################",
    "####o######################",
    "###...#ooooooooooooooo#....",
    "##.#...###############.....",
    "#.#........................",
]
X, Y = 0, 70          # top-left on the 32x128 canvas

# Hair below the shoulders and the braid sway with the scene's wind, the tips
# furthest and latest; a light breeze leaves them hanging. Everything else holds still.
HAIR_ROWS, HAIR_COLS, HAIR_PIVOT, HAIR_SWAY = range(19, 27), (6, 24), 18, 3.0
BRAID_ROWS, BRAID_COLS, BRAID_PIVOT, BRAID_SWAY = range(18, 29), (2, 5), 18, 1.8

def _sway(i, pivot, last, sway, lag, f):
    t = (i - pivot) / (last - pivot)
    return round(sway * calm(wind(f - 1 - lag * t), 0.15) * t ** 1.5)

def layer(f=0):
    out = np.zeros((H, W), np.uint8)
    base = [list(r) for r in SPRITE]
    for rows, cols in ((HAIR_ROWS, HAIR_COLS), (BRAID_ROWS, BRAID_COLS)):
        for i in rows:
            for x in range(*cols):
                base[i][x] = "."
    stamp(out, ["".join(r) for r in base], X, Y)
    for i in HAIR_ROWS:
        dx = _sway(i, HAIR_PIVOT, HAIR_ROWS[-1], HAIR_SWAY, 2.0, f)
        w = wind(f - 2)
        if i >= HAIR_ROWS[-1] - 1 and abs(w) > 0.5 and f % 2:   # the tips flick in a strong gust
            dx += 1 if w > 0 else -1
        stamp(out, [SPRITE[i][HAIR_COLS[0]:HAIR_COLS[1]]], X + HAIR_COLS[0] + dx, Y + i)
    for i in BRAID_ROWS:
        dx = _sway(i, BRAID_PIVOT, BRAID_ROWS[-1], BRAID_SWAY, 3.0, f)
        stamp(out, [SPRITE[i][BRAID_COLS[0]:BRAID_COLS[1]]], X + BRAID_COLS[0] + dx, Y + i)
    return out

def mask(f=0):
    """Her pixels plus the one-pixel dark ring around them: the part of the screen she owns."""
    solid = layer(f) > 0
    ring = solid.copy()
    ring[1:] |= solid[:-1]; ring[:-1] |= solid[1:]
    ring[:, 1:] |= solid[:, :-1]; ring[:, :-1] |= solid[:, 1:]
    return ring

def draw(img, f=0):
    lay = layer(f)
    img[mask(f)] = 0
    img[lay == 1] = 1
