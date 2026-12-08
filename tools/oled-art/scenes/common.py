"""Shared drawing helpers, the wind model and the figure used by the scenes.

Canvas: portrait 32x128, 1-bit. Layer values: 0 untouched, 1 lit, 2 forced dark.
"""
import math
import numpy as np

W, H = 32, 128
FRAMES = 48            # 12 s loop at 4 fps
TAU = 2 * math.pi
GROUND_Y = 118         # everything below GROUND_Y + 1 is reserved for the battery gauge
GAUGE_Y = 122

def put(img, x, y, v=1):
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = v

def line(img, x0, y0, x1, y1, v=1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        put(img, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), v)

def hsh(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) % 1000 / 1000.0

def stamp(img, rows, x0, y0):
    """'#' lit, 'o' forced dark, anything else untouched."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == '#': put(img, x0 + dx, y0 + dy, 1)
            elif ch == 'o': put(img, x0 + dx, y0 + dy, 2)

# ---- wind ------------------------------------------------------------------
def wind(f):
    """Wind over the loop, -1 (hard left) .. +1 (hard right), zero mean and periodic.

    A long calm, a gust to the left, a lull, then a shorter puff back to the right:
    everything in a scene reads this one signal (with its own lag), so hair, skirt,
    branches and petals move together instead of each doing its own thing.
    """
    t = TAU * (f % FRAMES) / FRAMES
    return max(-1.0, min(1.0, -(0.62 * math.sin(t) + 0.42 * math.sin(2 * t + 1.0) + 0.16 * math.sin(3 * t + 2.2))))

_cum = np.cumsum([wind(f) for f in range(FRAMES)])
_cum = _cum - _cum.mean()
_cum = _cum / np.abs(_cum).max()
def drift(f):
    """Where the wind has carried a light particle so far (-1..1, periodic)."""
    f = f % FRAMES
    i = int(math.floor(f)); a = f - i
    return float(_cum[i] * (1 - a) + _cum[(i + 1) % FRAMES] * a)

# ---- figure: girl seen from behind -------------------------------------------
# She is built from parts, back to front. A part laid over another gets a one-pixel
# dark edge where it crosses it, except at its joint, so arms stay attached at the
# shoulder and the hair at the neck. Only the snow scene draws her now.

def calm(w, dead=0.25):
    """Wind as cloth feels it: a light breeze does nothing, a gust does everything."""
    a = max(0.0, abs(w) - dead) / (1.0 - dead)
    return math.copysign(a, w)

HEAD = [
    "..###..",
    ".#####.",
    "#######",
    "#######",
    "#######",
    "#######",
    ".#####.",
]
NECK = 1                       # rows between head and shoulder line
UPPER, FORE = 6, 5             # arm segment lengths
TORSO_HW = [4, 5, 5, 5, 4, 4, 4, 3, 3, 3, 3]          # half widths, shoulder line to waist
SKIRT_ROWS = 9
HAIR_LEN = [5, 6, 7, 8, 7, 6, 5]                      # strand lengths below the shoulder line, left to right

# The snow scene's pose: hands tucked in front against the cold.
WINTER = dict(ru=14, rf=-70, lu=14, lf=-70, hx=0, hy=0, stance="L")

def _mask():
    return np.zeros((H, W), bool)

def _mput(m, x, y):
    if 0 <= x < W and 0 <= y < H:
        m[y, x] = True

def _thick(m, x0, y0, x1, y1, width=2):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    vertical = abs(y1 - y0) >= abs(x1 - x0)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n); y = round(y0 + (y1 - y0) * i / n)
        _mput(m, x, y)
        if width > 1:
            _mput(m, x + 1, y) if vertical else _mput(m, x, y + 1)

def _over(layer, part, keep=()):
    """Lay part over layer with a dark edge on whatever lit pixels it borders, except near joints."""
    edge = np.zeros_like(part)
    edge[1:] |= part[:-1]; edge[:-1] |= part[1:]
    edge[:, 1:] |= part[:, :-1]; edge[:, :-1] |= part[:, 1:]
    edge &= ~part & (layer == 1)
    yy, xx = np.mgrid[:H, :W]
    for x, y, r in keep:
        edge &= (xx - x) ** 2 + (yy - y) ** 2 > r * r
    layer[edge] = 2
    layer[part] = 1

def _arm(side, sx, sy, upper, fore):
    """Shoulder (sx, sy), angles in degrees. Returns (upper+hand mask, hidden forearm mask, hand xy)."""
    def at(x, y, a, length):
        r = math.radians(a)
        return x + side * length * math.sin(r), y + length * math.cos(r)
    ex, ey = at(sx, sy, upper, UPPER)
    hx, hy = at(ex, ey, fore, FORE)
    seen, hidden = _mask(), _mask()
    _thick(seen, sx, sy, round(ex), round(ey))
    if fore < -35:                                      # forearm folds in front of her: only the elbow shows
        _thick(hidden, round(ex), round(ey), round(hx), round(hy), 1)
    else:
        _thick(seen, round(ex), round(ey), round(hx), round(hy), 1)
        for dx in (0, side):                            # small hand
            for dy in (0, 1):
                _mput(seen, round(hx) + dx, round(hy) + dy - (1 if fore > 100 else 0))
    return seen, hidden, (round(hx), round(hy))

def _legs(cx, y0, feet_y, stance):
    m = _mask()
    if stance == "B":
        cols = [(cx - 4, 0), (cx + 2, 0)]
    else:
        weight, free = (cx - 3, cx + 1) if stance == "L" else (cx + 1, cx - 3)
        cols = [(weight, 0), (free, 1)]
    for x, relaxed in cols:
        knee = (y0 + feet_y) // 2
        for y in range(y0, feet_y + 1 - relaxed):
            # the relaxed leg bends: its knee drops in toward the other leg, its heel lifts
            dx = (1 if x > cx else -1) * 0 + ((-1 if x > cx else 1) if relaxed and y > knee else 0)
            _mput(m, x + dx, y); _mput(m, x + dx + 1, y)
        foot_y = feet_y - relaxed
        if not relaxed:
            _mput(m, x - 1 if x < cx else x + 2, foot_y)          # heel spreads a little on the weight foot
    return m

def _build(f, cx, feet_y, winter):
    p = dict(WINTER)
    w_hair, w_skirt = calm(wind(f - 2), 0.2), calm(wind(f - 1))
    breath = 1 if (f % 12) in (5, 6, 7) else 0

    hip = {"L": -1, "R": 1, "B": 0}[p["stance"]]
    hem_y = feet_y - 12
    waist = hem_y - SKIRT_ROWS
    sy = waist - (len(TORSO_HW) - 1) - breath          # shoulder line
    top = sy - NECK - len(HEAD) + p["hy"]
    hcx = cx + p["hx"]

    layer = np.zeros((H, W), np.uint8)

    # legs and skirt
    layer[_legs(cx + hip, hem_y + 1, feet_y, p["stance"])] = 1
    for k in range(SKIRT_ROWS):
        y = waist + 1 + k
        u = k / (SKIRT_ROWS - 1)
        hw = 3.5 + 3.0 * u ** 0.85
        c = cx + hip * u + w_skirt * 2.4 * u * u
        x0, x1 = round(c - hw), round(c + hw)
        flutter = k == SKIRT_ROWS - 1 and abs(w_skirt) > 0.3 and f % 2
        for x in range(x0, x1 + 1):
            pleat = k >= 2 and any(x == round(c + s * hw) for s in ((-0.45, 0.45) if k < 6 else (-0.5, 0.0, 0.5)))
            if flutter and (x - x0) % 3 == 1:
                continue
            put(layer, x, y, 2 if pleat else 1)

    # forearms folded in front go behind everything
    arms = [_arm(+1, cx + 5, sy + 1, p["ru"], p["rf"]), _arm(-1, cx - 5, sy + 1, p["lu"], p["lf"])]
    for _, hidden, _ in arms:
        layer[hidden] = 1

    # torso (the back of her dress), joined to the skirt; a sash line at the sides of the waist
    torso = _mask()
    for i, hw in enumerate(TORSO_HW):
        for x in range(cx - hw, cx + hw + 1):
            _mput(torso, x, sy + i)
    for y in range(sy + len(TORSO_HW), waist + 1):
        for x in range(cx - TORSO_HW[-1], cx + TORSO_HW[-1] + 1):
            _mput(torso, x, y)
    _over(layer, torso, keep=[(cx + hip * 0.5, waist + 1, 2.5)])

    # hair: a fan of strands hanging from the head, each a chain that answers the wind late
    hair = _mask()
    base_y = top + 3
    tips = []
    for i, length in enumerate(HAIR_LEN):
        bx = hcx - 3 + i
        total = (sy - base_y) + length
        prev = (bx, base_y)
        for s in range(1, total + 1):
            t = s / total
            wl = calm(wind(f - 2 - 2.5 * t), 0.2)
            fan = (i - 3) / 3.0 * abs(wl) * 1.5 * t * t
            x = bx + wl * 4.0 * t ** 1.6 + fan
            y = base_y + s - 2.0 * abs(wl) * t * t
            cur = (round(x), round(y))
            _thick(hair, prev[0], prev[1], cur[0], cur[1], 1)
            prev = cur
        tips.append(prev)
    _over(layer, hair, keep=[(hcx, sy, 5)])         # hair meets the shoulders at the neck
    # head, one mass with the hair
    stamp(layer, HEAD, hcx - 3, top)

    # visible arms, over hair and dress, attached at the shoulder
    for side, (seen, _, _) in zip((1, -1), arms):
        _over(layer, seen, keep=[(cx + side * 5, sy + 1, 2.2)])

    return layer, arms[0][2], (cx, sy, top)

def _winter(layer, cx, sy, top, f):
    """Winter scene: a bobble hat, and a scarf end that hangs at her side and swings out with the wind."""
    stamp(layer, [".###.", "#####", ".#####.", "#######"], cx - 2, top - 2)   # bobble and a round crown
    stamp(layer, [".#####.", "#######"], cx - 3, top)
    for x in range(cx - 4, cx + 5):                                # folded brim, a pixel proud of the head
        put(layer, x, top + 3, 1)
        if abs(x - cx) > 1: put(layer, x, top + 4, 2)
    for x in range(cx - 4, cx + 5):                                # scarf bunched round the neck
        put(layer, x, sy - 1, 1)
    put(layer, cx - 5, sy - 1, 2); put(layer, cx + 5, sy - 1, 2)
    w = wind(f - 1)
    ang = max(-1.2, min(1.2, w * 1.3))                             # 0 = hanging straight down
    ax, ay = cx + 4, sy
    pts = []
    for s in range(10):
        ripple = 0.8 * math.sin(s * 0.9 - f * 1.4) * (s / 9.0) * min(1.0, abs(w) * 2)
        x = round(ax + math.sin(ang) * s + math.cos(ang) * ripple)
        y = round(ay + math.cos(ang) * s - math.sin(ang) * ripple)
        pts.append((x, y))
    for x, y in pts:                                               # outline first, so it never cuts the scarf
        for dx in (-1, 2): put(layer, x + dx, y, 2)
    for x, y in pts:
        put(layer, x, y, 1); put(layer, x + 1, y, 1)
    put(layer, x, y + 1, 1)                                        # fringe

def _groups(mask):
    """8-connected groups of True pixels, largest first."""
    seen = np.zeros_like(mask)
    out = []
    for y, x in zip(*np.nonzero(mask)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        stack, group = [(y, x)], []
        while stack:
            cy, cx = stack.pop(); group.append((cy, cx))
            for ny in (cy - 1, cy, cy + 1):
                for nx in (cx - 1, cx, cx + 1):
                    if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; stack.append((ny, nx))
        out.append(group)
    return sorted(out, key=len, reverse=True)

def _clean(layer, speck=3):
    """Cleanup pass: lit crumbs of up to `speck` pixels that the dark edges cut off go dark."""
    for group in _groups(layer == 1)[1:]:
        if len(group) <= speck:
            for y, x in group:
                layer[y, x] = 2

def draw_figure(img, f, cx=11, feet_y=GROUND_Y - 1, winter=False):
    """Composite the figure onto img with a one-pixel dark halo so nothing merges into her."""
    layer, _, (bx, sy, top) = _build(f, cx, feet_y, winter)
    if winter:
        _winter(layer, bx, sy, top, f)
    _clean(layer)
    solid = layer > 0
    halo = solid.copy()
    for dy, dx in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        halo |= np.roll(np.roll(solid, dy, 0), dx, 1)
    img[halo] = 0
    img[layer == 1] = 1

def trunk_layer(top=22, lean=1.0):
    """Tree trunk hugging the right edge: lit edge, half-tone bark."""
    img = np.zeros((H, W), np.uint8)
    for y in range(top, GROUND_Y + 1):
        left = int(round(28.0 + lean * math.sin((y - 22) / 26.0) - max(0, y - 112) * 0.4))
        for x in range(left, W):
            if x == left or ((x + y) % 2 == 0 and hsh(x, y // 3, 5) > 0.18):
                put(img, x, y)
    return img

def finish(img):
    img[GROUND_Y + 2:] = 0        # keep the gauge strip clean; the firmware draws there
    return img
